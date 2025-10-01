# Lightning Network Wallet & Bitcoin Mining Pool

A comprehensive web application combining Lightning Network wallet functionality with a fully operational Bitcoin mining pool. Built with Python Flask, Supabase, and TCP/Stratum protocol support.

## Features

### Lightning Network Wallet
- User authentication with Supabase
- Lightning invoice generation and management
- Payment sending and tracking
- Channel management
- Network explorer
- POS terminal for accepting payments
- Tipping interface

### Bitcoin Mining Pool
- **TCP/Stratum Server** for miner connections on port 3333
- Real-time miner monitoring and management
- Active connection tracking with IP addresses
- Hashrate calculation and reporting
- Share submission and validation
- Block discovery and confirmation
- Proof of Work (PoW) template generation
- Automatic payout calculation
- Live dashboard with 5-second refresh

## Tech Stack

- **Backend**: Python Flask (Web Server)
- **Mining Server**: Python AsyncIO (TCP/Stratum)
- **Database**: Supabase PostgreSQL
- **Frontend**: HTML5, CSS3, Vanilla JavaScript
- **Protocol**: Stratum Mining Protocol (TCP)

## Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Push Database Schema

```bash
python push_db_schema.py
```

This will push all tables to your Supabase database:
- Lightning wallet tables (invoices, payments, channels)
- Mining pool tables (pools, miners, shares, blocks, payouts)
- PoW template tables

### 3. Start the Web Application

```bash
python app.py
```

The web app will be available at: `http://localhost:5000`

### 4. Start the Mining Server

In a separate terminal:

```bash
python mining_server.py
```

The Stratum server will listen on: `0.0.0.0:3333`

## Mining Pool Usage

### Connect a Miner

Point your Bitcoin miner to:
```
Host: localhost (or your server IP)
Port: 3333
Protocol: Stratum (TCP)
Worker: any_worker_name
Password: x
```

### Example with cpuminer:

```bash
cpuminer -a sha256d -o stratum+tcp://localhost:3333 -u worker1 -p x
```

### Monitor Miners

1. Log in to the web application
2. Navigate to "Mining Pool" in the sidebar
3. View real-time statistics:
   - Total hashrate across all miners
   - Active miner connections
   - IP addresses and ports
   - Individual miner hashrates
   - Shares submitted/accepted
   - Blocks found
   - Earnings per miner

## Database Schema

### Lightning Network Tables

**invoices**
- Payment requests (BOLT11)
- Amount in millisatoshis
- Status tracking (pending, paid, expired)

**payments**
- Outgoing payments
- Destination tracking
- Fee calculation

**channels**
- Channel capacity and balance
- Remote peer information
- Status monitoring

**lightning_nodes**
- Network node directory
- Node aliases and public keys

**network_stats**
- Network-wide statistics
- Historical data tracking

### Mining Pool Tables

**mining_pools**
- Pool configuration
- Stratum host/port settings
- Total hashrate and blocks found
- Fee percentage
- Payout tracking

**miners**
- Active and historical miners
- IP address and port
- Real-time hashrate
- Share statistics (submitted, accepted, rejected)
- Connection status and timestamps
- Earnings in satoshis

**mining_shares**
- Share submissions
- Difficulty and validation
- Block discovery flags
- Timestamps

**mining_blocks**
- Blocks found by the pool
- Block height and hash
- Reward amount
- Confirmation status

**mining_payouts**
- Payout history
- Bitcoin transaction IDs
- Status tracking

**pow_templates**
- Block templates for mining
- Merkle roots and coinbase transactions
- Difficulty targets
- Active template management

## PoW Template Generation

Generate a mining template:

```bash
python pow_generator.py <pool_id> [block_height]
```

This creates a valid Bitcoin block template with:
- Block version
- Previous block hash
- Merkle root calculation
- Timestamp
- Difficulty bits
- Coinbase transaction

## API Endpoints

### Authentication
- `POST /login` - User login
- `POST /register` - User registration
- `GET /logout` - User logout

### Lightning Wallet
- `GET /api/dashboard/stats` - Wallet statistics
- `POST /api/invoices/create` - Create invoice
- `POST /api/payments/send` - Send payment
- `GET /api/channels/list` - List channels
- `GET /api/network/stats` - Network statistics

### Mining Pool
- `GET /api/mining/pools` - List all pools
- `GET /api/mining/miners` - List connected miners
- `GET /api/mining/stats` - Mining statistics
- `POST /api/mining/pool/create` - Create new pool

## Stratum Protocol Implementation

The mining server implements the Stratum protocol with the following methods:

- `mining.subscribe` - Miner subscription
- `mining.authorize` - Worker authorization
- `mining.submit` - Share submission
- `mining.notify` - New work notification (broadcast)

## Security Features

- Row Level Security (RLS) on all database tables
- Authenticated API endpoints
- Secure session management
- Input validation and sanitization
- SQL injection protection via Supabase ORM

## Monitoring

The mining dashboard refreshes every 5 seconds showing:
- Live miner connections
- Real-time hashrate per miner
- Share acceptance rate
- Block discovery notifications
- Earnings calculations
- Connection status indicators

## Production Deployment

### Requirements
- Public IP address for Stratum server
- Open port 3333 (TCP) for miner connections
- SSL/TLS recommended for web interface
- Reverse proxy (nginx) for Flask app
- Process manager (systemd, supervisor) for services

### Scaling Considerations
- Database connection pooling
- Redis for caching and session storage
- Load balancing for multiple web servers
- Separate mining server instances per pool

## Troubleshooting

### Miners Not Connecting
1. Check firewall rules for port 3333
2. Verify mining_server.py is running
3. Check database connection in server logs
4. Ensure pool exists in database

### Dashboard Not Updating
1. Check browser console for errors
2. Verify API endpoints are responding
3. Check user authentication status
4. Review Flask app logs

### Database Errors
1. Run push_db_schema.py to ensure tables exist
2. Verify Supabase connection in .env
3. Check RLS policies for user access
4. Review migration logs

## Development

### Project Structure
```
.
├── app.py                    # Flask web application
├── mining_server.py          # Stratum mining server
├── pow_generator.py          # PoW template generator
├── push_db_schema.py         # Database migration tool
├── requirements.txt          # Python dependencies
├── templates/                # HTML templates
│   ├── base.html
│   ├── login.html
│   ├── dashboard.html
│   ├── mining.html
│   └── ...
├── static/
│   ├── css/styles.css
│   └── js/
│       ├── app.js
│       └── dashboard.js
└── supabase/migrations/      # Database schemas
```

## Future Enhancements

- [ ] WebSocket for real-time miner updates
- [ ] Mining pool statistics graphs
- [ ] Automatic payout processing
- [ ] Multiple pool support per user
- [ ] Mining profitability calculator
- [ ] Email notifications for blocks found
- [ ] Mobile app for monitoring
- [ ] Advanced share validation algorithms
- [ ] Pool hopping prevention
- [ ] PPLNS/PPS payout schemes

## License

MIT License

## Support

For issues and questions, please check the logs:
- Flask app: console output
- Mining server: console output with [+], [-], [!] prefixes
- Database: Supabase dashboard logs
