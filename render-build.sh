#!/bin/bash
# render-build.sh - For Render Linux environment

set -e  # Exit on error

echo "Installing Rust..."
curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh -s -- -y
source "C:\Users\vaibhav/.cargo/env"

echo "Installing Python dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

echo "Build complete!"
