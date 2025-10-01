#!/usr/bin/env python3
"""
Proof of Work (PoW) Template Generator
Generates Bitcoin block templates for mining
"""

import hashlib
import time
import json
import struct
from datetime import datetime


class PoWTemplate:
    def __init__(self, pool_id, height=1):
        self.pool_id = pool_id
        self.height = height
        self.version = 0x20000000
        self.previous_block_hash = "0" * 64
        self.timestamp = int(time.time())
        self.bits = "1d00ffff"
        self.template_id = self.generate_template_id()
        self.transactions = []
        self.coinbase_tx = self.create_coinbase_transaction()
        self.merkle_root = self.calculate_merkle_root()

    def generate_template_id(self):
        data = f"{self.pool_id}{self.height}{self.timestamp}"
        return hashlib.sha256(data.encode()).hexdigest()[:16]

    def create_coinbase_transaction(self):
        reward = 625000000
        coinbase = {
            "version": 1,
            "inputs": [{
                "previous_output": "0" * 64,
                "previous_index": 0xFFFFFFFF,
                "script_sig": f"Block #{self.height} - Mining Pool",
                "sequence": 0xFFFFFFFF
            }],
            "outputs": [{
                "value": reward,
                "script_pubkey": "76a914" + "0" * 40 + "88ac"
            }],
            "locktime": 0
        }
        return json.dumps(coinbase)

    def calculate_merkle_root(self):
        if not self.transactions and self.coinbase_tx:
            tx_data = self.coinbase_tx.encode()
            return hashlib.sha256(hashlib.sha256(tx_data).digest()).hexdigest()

        hashes = [hashlib.sha256(hashlib.sha256(tx.encode()).digest()).digest()
                  for tx in self.transactions]

        while len(hashes) > 1:
            if len(hashes) % 2 != 0:
                hashes.append(hashes[-1])

            hashes = [hashlib.sha256(hashlib.sha256(hashes[i] + hashes[i + 1]).digest()).digest()
                      for i in range(0, len(hashes), 2)]

        return hashes[0].hex() if hashes else "0" * 64

    def get_block_header(self, nonce=0):
        header = struct.pack('<I', self.version)
        header += bytes.fromhex(self.previous_block_hash)[::-1]
        header += bytes.fromhex(self.merkle_root)[::-1]
        header += struct.pack('<I', self.timestamp)
        header += bytes.fromhex(self.bits)[::-1]
        header += struct.pack('<I', nonce)
        return header

    def hash_block_header(self, nonce=0):
        header = self.get_block_header(nonce)
        hash_result = hashlib.sha256(hashlib.sha256(header).digest()).digest()
        return hash_result[::-1].hex()

    def validate_pow(self, nonce):
        block_hash = self.hash_block_header(nonce)
        target = self.get_target_from_bits()
        return int(block_hash, 16) < int(target, 16)

    def get_target_from_bits(self):
        bits_hex = self.bits
        exponent = int(bits_hex[:2], 16)
        coefficient = int(bits_hex[2:], 16)
        target = coefficient * (2 ** (8 * (exponent - 3)))
        return format(target, '064x')

    def to_dict(self):
        return {
            'template_id': self.template_id,
            'pool_id': self.pool_id,
            'version': self.version,
            'previous_block_hash': self.previous_block_hash,
            'merkle_root': self.merkle_root,
            'timestamp': self.timestamp,
            'bits': self.bits,
            'height': self.height,
            'coinbase_tx': self.coinbase_tx,
            'transactions': json.dumps(self.transactions),
            'is_active': True,
            'created_at': datetime.now().isoformat(),
            'expires_at': datetime.fromtimestamp(self.timestamp + 600).isoformat()
        }

    def to_stratum_notify(self, job_id):
        return {
            'id': None,
            'method': 'mining.notify',
            'params': [
                job_id,
                self.previous_block_hash,
                self.coinbase_tx[:64],
                self.coinbase_tx[64:],
                [],
                self.version,
                self.bits,
                self.timestamp,
                True
            ]
        }


def generate_template(pool_id, height=1):
    template = PoWTemplate(pool_id, height)
    return template


def mine_block(template, max_nonce=1000000):
    print(f"\n{'='*60}")
    print(f"Mining Block #{template.height}")
    print(f"{'='*60}")
    print(f"Target:        {template.get_target_from_bits()}")
    print(f"Merkle Root:   {template.merkle_root}")
    print(f"Previous Hash: {template.previous_block_hash}")
    print(f"{'='*60}\n")

    start_time = time.time()

    for nonce in range(max_nonce):
        block_hash = template.hash_block_header(nonce)

        if nonce % 10000 == 0:
            elapsed = time.time() - start_time
            hashrate = nonce / elapsed if elapsed > 0 else 0
            print(f"Nonce: {nonce:8d} | Hash: {block_hash[:16]}... | Rate: {hashrate:.2f} H/s")

        if template.validate_pow(nonce):
            elapsed = time.time() - start_time
            print(f"\n{'='*60}")
            print(f"BLOCK FOUND!")
            print(f"{'='*60}")
            print(f"Nonce:     {nonce}")
            print(f"Hash:      {block_hash}")
            print(f"Time:      {elapsed:.2f}s")
            print(f"Hashrate:  {nonce/elapsed:.2f} H/s")
            print(f"{'='*60}\n")
            return nonce, block_hash

    print(f"\nNo valid block found in {max_nonce} attempts")
    return None, None


if __name__ == '__main__':
    import sys

    if len(sys.argv) < 2:
        print("Usage: python pow_generator.py <pool_id> [height]")
        sys.exit(1)

    pool_id = sys.argv[1]
    height = int(sys.argv[2]) if len(sys.argv) > 2 else 1

    template = generate_template(pool_id, height)

    print("\nGenerated PoW Template:")
    print(json.dumps(template.to_dict(), indent=2))

    print("\n\nAttempting to mine block...")
    mine_block(template, max_nonce=100000)
