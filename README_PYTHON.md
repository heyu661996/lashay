# Lightning Network Wallet - Python Web Application

A full-featured Lightning Network wallet application built with Python Flask, Supabase, and modern web technologies.

## Features

- User authentication with Supabase
- Lightning invoice generation
- Payment sending and tracking
- Channel management
- Network explorer
- POS terminal
- Tipping interface
- Real-time dashboard with wallet statistics

## Tech Stack

- **Backend**: Python Flask
- **Database**: Supabase (PostgreSQL)
- **Frontend**: HTML5, CSS3, JavaScript
- **Lightning Network**: BOLT11 invoice support

## Setup Instructions

### Prerequisites

- Python 3.8 or higher
- Supabase account (already configured)

### Installation

1. Install Python dependencies:
```bash
pip install -r requirements.txt
```

2. Environment variables are already configured in `.env`

3. Run the application:
```bash
python app.py
```

4. Open your browser to `http://localhost:5000`

## Application Structure

```
.
├── app.py                  # Main Flask application
├── requirements.txt        # Python dependencies
├── templates/              # Jinja2 HTML templates
│   ├── base.html
│   ├── login.html
│   ├── register.html
│   ├── dashboard.html
│   └── ...
├── static/
│   ├── css/
│   │   └── styles.css     # Application styles
│   └── js/
│       ├── app.js         # Core JavaScript utilities
│       └── dashboard.js   # Dashboard functionality
└── supabase/
    └── migrations/        # Database schema
```

## API Endpoints

### Authentication
- `GET/POST /login` - User login
- `GET/POST /register` - User registration
- `GET /logout` - User logout

### Dashboard
- `GET /dashboard` - Main dashboard view
- `GET /api/dashboard/stats` - Get wallet statistics

### Invoices
- `GET /invoices` - Invoice management page
- `POST /api/invoices/create` - Create new invoice

### Payments
- `GET /payments` - Payment sending page
- `POST /api/payments/send` - Send payment

### Channels
- `GET /channels` - Channel management page
- `GET /api/channels/list` - List user channels

### Network
- `GET /network` - Network explorer page
- `GET /api/network/stats` - Get network statistics

## Database Schema

The application uses the following tables in Supabase:

- `invoices` - Lightning invoices
- `payments` - Payment records
- `channels` - Lightning channels
- `lightning_nodes` - Network nodes
- `network_stats` - Network statistics

All tables have Row Level Security (RLS) enabled for data protection.

## Development

### Running in Development Mode

```bash
python app.py
```

The application will run on `http://localhost:5000` with debug mode enabled.

### Adding Lightning Network Integration

To connect to a real Lightning Network node:

1. Install additional dependencies:
```bash
pip install lnd-grpc
# or
pip install pyln-client  # for Core Lightning
```

2. Update the Lightning integration in `app.py` with your node credentials

3. Replace mock invoice generation with real BOLT11 invoice creation

## Security Notes

- Always use HTTPS in production
- Keep your Supabase keys secure
- Never commit `.env` file to version control
- Use strong passwords for user accounts
- Implement rate limiting for API endpoints

## Future Enhancements

- WebLN browser extension integration
- Real-time payment notifications via WebSocket
- Multi-signature wallet support
- Lightning Address support
- Mobile-responsive design improvements
- QR code generation for invoices
- Payment request parsing and validation

## License

MIT License
