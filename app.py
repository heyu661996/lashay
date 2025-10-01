import os
from flask import Flask, render_template, request, jsonify, redirect, url_for, session
from dotenv import load_dotenv
from supabase import create_client, Client
from datetime import datetime, timedelta
import secrets

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv('FLASK_SECRET_KEY', secrets.token_hex(32))

# Supabase client
SUPABASE_URL = os.getenv('VITE_SUPABASE_URL')
SUPABASE_KEY = os.getenv('VITE_SUPABASE_ANON_KEY')
supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)


# Auth middleware
def require_auth(f):
    from functools import wraps
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'access_token' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function


# Routes
@app.route('/')
def index():
    if 'access_token' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        data = request.get_json()
        email = data.get('email')
        password = data.get('password')

        try:
            response = supabase.auth.sign_in_with_password({
                "email": email,
                "password": password
            })

            session['access_token'] = response.session.access_token
            session['user_id'] = response.user.id
            session['user_email'] = response.user.email

            return jsonify({'success': True, 'redirect': url_for('dashboard')})
        except Exception as e:
            return jsonify({'success': False, 'error': str(e)}), 400

    return render_template('login.html')


@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        data = request.get_json()
        email = data.get('email')
        password = data.get('password')

        try:
            response = supabase.auth.sign_up({
                "email": email,
                "password": password
            })

            return jsonify({'success': True, 'message': 'Registration successful. Please log in.'})
        except Exception as e:
            return jsonify({'success': False, 'error': str(e)}), 400

    return render_template('register.html')


@app.route('/logout')
def logout():
    session.clear()
    supabase.auth.sign_out()
    return redirect(url_for('login'))


@app.route('/dashboard')
@require_auth
def dashboard():
    return render_template('dashboard.html', user_email=session.get('user_email'))


@app.route('/invoices')
@require_auth
def invoices():
    return render_template('invoices.html', user_email=session.get('user_email'))


@app.route('/payments')
@require_auth
def payments():
    return render_template('payments.html', user_email=session.get('user_email'))


@app.route('/pos')
@require_auth
def pos():
    return render_template('pos.html', user_email=session.get('user_email'))


@app.route('/channels')
@require_auth
def channels():
    return render_template('channels.html', user_email=session.get('user_email'))


@app.route('/network')
@require_auth
def network():
    return render_template('network.html', user_email=session.get('user_email'))


@app.route('/tips')
@require_auth
def tips():
    return render_template('tips.html', user_email=session.get('user_email'))


# API Routes
@app.route('/api/dashboard/stats')
@require_auth
def get_dashboard_stats():
    try:
        user_id = session.get('user_id')

        # Get invoices
        invoices = supabase.table('invoices')\
            .select('*')\
            .eq('user_id', user_id)\
            .order('created_at', desc=True)\
            .limit(10)\
            .execute()

        # Get payments
        payments = supabase.table('payments')\
            .select('*')\
            .eq('user_id', user_id)\
            .order('created_at', desc=True)\
            .limit(10)\
            .execute()

        # Get channels
        channels = supabase.table('channels')\
            .select('*')\
            .eq('user_id', user_id)\
            .eq('is_active', True)\
            .execute()

        return jsonify({
            'invoices': invoices.data,
            'payments': payments.data,
            'channels': channels.data
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/invoices/create', methods=['POST'])
@require_auth
def create_invoice():
    try:
        data = request.get_json()
        user_id = session.get('user_id')

        # Generate mock invoice data
        payment_hash = secrets.token_hex(32)
        amount_msats = int(data.get('amount', 0)) * 1000
        description = data.get('description', '')
        expires_at = datetime.now() + timedelta(hours=24)

        # Mock BOLT11 payment request
        payment_request = f"lnbc{amount_msats}n1p{payment_hash[:10]}"

        invoice = supabase.table('invoices').insert({
            'user_id': user_id,
            'payment_request': payment_request,
            'payment_hash': payment_hash,
            'amount_msats': amount_msats,
            'description': description,
            'status': 'pending',
            'expires_at': expires_at.isoformat()
        }).execute()

        return jsonify({'success': True, 'invoice': invoice.data[0]})
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/payments/send', methods=['POST'])
@require_auth
def send_payment():
    try:
        data = request.get_json()
        user_id = session.get('user_id')

        payment_request = data.get('payment_request', '')
        amount_msats = int(data.get('amount', 0)) * 1000

        # Mock payment hash
        payment_hash = secrets.token_hex(32)

        payment = supabase.table('payments').insert({
            'user_id': user_id,
            'payment_hash': payment_hash,
            'payment_request': payment_request,
            'amount_msats': amount_msats,
            'fee_msats': 100,
            'destination': 'mock_destination',
            'status': 'succeeded',
            'paid_at': datetime.now().isoformat()
        }).execute()

        return jsonify({'success': True, 'payment': payment.data[0]})
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/channels/list')
@require_auth
def list_channels():
    try:
        user_id = session.get('user_id')

        channels = supabase.table('channels')\
            .select('*')\
            .eq('user_id', user_id)\
            .execute()

        return jsonify({'channels': channels.data})
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/network/stats')
@require_auth
def network_stats():
    try:
        stats = supabase.table('network_stats')\
            .select('*')\
            .order('snapshot_date', desc=True)\
            .limit(1)\
            .execute()

        nodes = supabase.table('lightning_nodes')\
            .select('*')\
            .limit(50)\
            .execute()

        return jsonify({
            'stats': stats.data[0] if stats.data else None,
            'nodes': nodes.data
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
