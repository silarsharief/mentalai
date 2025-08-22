#!/bin/bash

# Setup script for wppconnect-server
# This script ensures the correct Node.js version is used

echo "Setting up wppconnect-server..."

# Load nvm
export NVM_DIR="$HOME/.nvm"
[ -s "$NVM_DIR/nvm.sh" ] && \. "$NVM_DIR/nvm.sh"

# Check if .nvmrc exists and use the specified version
if [ -f ".nvmrc" ]; then
    echo "Found .nvmrc file, using Node.js version: $(cat .nvmrc)"
    nvm use
else
    echo "No .nvmrc file found, using default Node.js version"
    nvm use 22.18.0
fi

# Verify Node.js version
echo "Current Node.js version: $(node --version)"
echo "Current npm version: $(npm --version)"

# Install dependencies if node_modules doesn't exist
if [ ! -d "node_modules" ]; then
    echo "Installing dependencies..."
    npm install
else
    echo "Dependencies already installed"
fi

echo "Setup complete!"
echo ""
echo "To start development: npm run dev"
echo "To build the project: npm run build"
echo "To start production: npm start"
