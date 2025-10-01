#!/bin/bash

echo "Starting Lightning Network Wallet - Python Web Application"
echo "==========================================================="
echo ""
echo "Installing Python dependencies..."
pip install -r requirements.txt

echo ""
echo "Starting Flask server..."
python app.py
