#!/usr/bin/env python3
"""
Bitcoin Mining Pool - Stratum Server
Handles TCP connections from Bitcoin miners
"""

import asyncio
import json
import hashlib
import time
import os
from datetime import datetime
from dotenv import load_dotenv
from supabase import create_client, Client

load_dotenv()

SUPABASE_URL = os.getenv('VITE_SUPABASE_URL')
SUPABASE_KEY = os.getenv('VITE_SUPABASE_ANON_KEY')
supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)


class StratumServer:
    def __init__(self, host='0.0.0.0', port=3333):
        self.host = host
        self.port = port
        self.miners = {}
        self.pool_id = None
        self.current_difficulty = 1.0

    async def handle_client(self, reader, writer):
        addr = writer.get_extra_info('peername')
        client_ip = addr[0]
        client_port = addr[1]

        print(f"[+] New connection from {client_ip}:{client_port}")

        miner_id = None
        worker_name = "unknown"

        try:
            while True:
                data = await reader.readline()
                if not data:
                    break

                message = data.decode('utf-8').strip()
                print(f"[<] {client_ip}: {message}")

                try:
                    request = json.loads(message)
                    response = await self.handle_stratum_message(
                        request, client_ip, client_port
                    )

                    if request.get('method') == 'mining.authorize':
                        worker_name = request.get('params', ['unknown'])[0]
                        miner_id = await self.register_miner(
                            client_ip, client_port, worker_name
                        )

                    if response:
                        response_str = json.dumps(response) + '\n'
                        writer.write(response_str.encode('utf-8'))
                        await writer.drain()
                        print(f"[>] {client_ip}: {response_str.strip()}")

                except json.JSONDecodeError:
                    print(f"[!] Invalid JSON from {client_ip}")
                    continue

        except Exception as e:
            print(f"[!] Error handling client {client_ip}: {e}")

        finally:
            print(f"[-] Connection closed: {client_ip}:{client_port}")
            if miner_id:
                await self.disconnect_miner(miner_id)
            writer.close()
            await writer.wait_closed()

    async def handle_stratum_message(self, request, client_ip, client_port):
        method = request.get('method')
        params = request.get('params', [])
        msg_id = request.get('id')

        if method == 'mining.subscribe':
            return {
                'id': msg_id,
                'result': [
                    [["mining.notify", "ae6812eb4cd7735a302a8a9dd95cf71f"]],
                    "08000002",
                    4
                ],
                'error': None
            }

        elif method == 'mining.authorize':
            worker_name = params[0] if params else 'anonymous'
            return {
                'id': msg_id,
                'result': True,
                'error': None
            }

        elif method == 'mining.submit':
            worker_name = params[0] if len(params) > 0 else 'unknown'
            job_id = params[1] if len(params) > 1 else ''
            nonce = params[2] if len(params) > 2 else ''

            await self.process_share(client_ip, worker_name, job_id, nonce)

            return {
                'id': msg_id,
                'result': True,
                'error': None
            }

        elif method == 'mining.extranonce.subscribe':
            return {
                'id': msg_id,
                'result': True,
                'error': None
            }

        return None

    async def register_miner(self, ip_address, port, worker_name):
        try:
            pool_id = await self.get_or_create_default_pool()

            result = supabase.table('miners').insert({
                'pool_id': pool_id,
                'worker_name': worker_name,
                'ip_address': ip_address,
                'port': port,
                'connection_status': 'connected',
                'connected_at': datetime.now().isoformat()
            }).execute()

            miner_id = result.data[0]['id']
            self.miners[f"{ip_address}:{port}"] = miner_id

            print(f"[+] Registered miner: {worker_name} ({miner_id})")
            return miner_id

        except Exception as e:
            print(f"[!] Error registering miner: {e}")
            return None

    async def disconnect_miner(self, miner_id):
        try:
            supabase.table('miners').update({
                'connection_status': 'disconnected',
                'disconnected_at': datetime.now().isoformat()
            }).eq('id', miner_id).execute()

            print(f"[-] Disconnected miner: {miner_id}")

        except Exception as e:
            print(f"[!] Error disconnecting miner: {e}")

    async def process_share(self, ip_address, worker_name, job_id, nonce):
        try:
            miner_key = None
            for key in self.miners:
                if key.startswith(ip_address):
                    miner_key = key
                    break

            if not miner_key:
                print(f"[!] Miner not found for IP: {ip_address}")
                return

            miner_id = self.miners[miner_key]

            share_hash = hashlib.sha256(
                f"{job_id}{nonce}{time.time()}".encode()
            ).hexdigest()

            is_valid = True
            is_block = self.check_if_block(share_hash)

            pool_id = await self.get_or_create_default_pool()

            supabase.table('mining_shares').insert({
                'pool_id': pool_id,
                'miner_id': miner_id,
                'share_difficulty': self.current_difficulty,
                'share_hash': share_hash,
                'is_valid': is_valid,
                'is_block': is_block,
                'submitted_at': datetime.now().isoformat()
            }).execute()

            miner_result = supabase.table('miners').select('*').eq('id', miner_id).execute()
            if miner_result.data:
                miner = miner_result.data[0]
                new_shares = miner['shares_submitted'] + 1
                new_accepted = miner['shares_accepted'] + (1 if is_valid else 0)
                new_hashrate = int((new_accepted * self.current_difficulty * 2**32) / 600)

                supabase.table('miners').update({
                    'shares_submitted': new_shares,
                    'shares_accepted': new_accepted,
                    'hashrate': new_hashrate,
                    'last_share_time': datetime.now().isoformat(),
                    'updated_at': datetime.now().isoformat()
                }).eq('id', miner_id).execute()

            if is_block:
                await self.process_block(pool_id, miner_id, share_hash)

            print(f"[+] Share processed: {worker_name} - {share_hash[:16]}...")

        except Exception as e:
            print(f"[!] Error processing share: {e}")

    def check_if_block(self, share_hash):
        return share_hash.startswith('00000')

    async def process_block(self, pool_id, miner_id, block_hash):
        try:
            blocks_result = supabase.table('mining_blocks').select('block_height').order('block_height', desc=True).limit(1).execute()

            if blocks_result.data:
                block_height = blocks_result.data[0]['block_height'] + 1
            else:
                block_height = 1

            reward_sats = 625000000

            supabase.table('mining_blocks').insert({
                'pool_id': pool_id,
                'miner_id': miner_id,
                'block_height': block_height,
                'block_hash': block_hash,
                'difficulty': self.current_difficulty,
                'reward_sats': reward_sats,
                'status': 'pending',
                'found_at': datetime.now().isoformat()
            }).execute()

            supabase.table('mining_pools').update({
                'blocks_found': supabase.table('mining_pools').select('blocks_found').eq('id', pool_id).execute().data[0]['blocks_found'] + 1
            }).eq('id', pool_id).execute()

            print(f"[*] BLOCK FOUND! Height: {block_height}, Hash: {block_hash[:16]}...")

        except Exception as e:
            print(f"[!] Error processing block: {e}")

    async def get_or_create_default_pool(self):
        if self.pool_id:
            return self.pool_id

        try:
            result = supabase.table('mining_pools').select('*').eq('pool_name', 'Default Pool').execute()

            if result.data:
                self.pool_id = result.data[0]['id']
            else:
                users_result = supabase.auth.admin.list_users()
                if users_result:
                    user_id = users_result[0].id
                else:
                    raise Exception("No users found. Please create a user first.")

                create_result = supabase.table('mining_pools').insert({
                    'user_id': user_id,
                    'pool_name': 'Default Pool',
                    'pool_address': '1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa',
                    'stratum_host': self.host,
                    'stratum_port': self.port,
                    'difficulty': self.current_difficulty,
                    'status': 'active'
                }).execute()

                self.pool_id = create_result.data[0]['id']

            return self.pool_id

        except Exception as e:
            print(f"[!] Error getting/creating pool: {e}")
            return None

    async def start(self):
        server = await asyncio.start_server(
            self.handle_client,
            self.host,
            self.port
        )

        addr = server.sockets[0].getsockname()
        print(f"\n{'='*60}")
        print(f"Bitcoin Mining Pool - Stratum Server")
        print(f"{'='*60}")
        print(f"Listening on: {addr[0]}:{addr[1]}")
        print(f"Protocol: Stratum (TCP)")
        print(f"Difficulty: {self.current_difficulty}")
        print(f"{'='*60}\n")

        async with server:
            await server.serve_forever()


if __name__ == '__main__':
    server = StratumServer(host='0.0.0.0', port=3333)

    try:
        asyncio.run(server.start())
    except KeyboardInterrupt:
        print("\n[!] Server stopped by user")
