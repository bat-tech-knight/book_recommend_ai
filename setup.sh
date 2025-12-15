#!/bin/bash
# Setup script for Book Recommendation System

echo "Setting up Book Recommendation System..."
echo ""

# Check if pip is available
if ! command -v pip3 &> /dev/null && ! python3 -m pip --version &> /dev/null; then
    echo "pip is not installed. Installing pip..."
    echo "Please run one of the following:"
    echo "  sudo apt install python3-pip"
    echo "  or"
    echo "  python3 -m ensurepip --upgrade"
    echo ""
    echo "Then run this script again."
    exit 1
fi

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo "Upgrading pip..."
pip install --upgrade pip

# Install dependencies
echo "Installing dependencies..."
pip install -r requirements.txt

# Generate sample data if it doesn't exist
if [ ! -f "data/catalog.json" ] || [ ! -f "data/borrowing_history.json" ]; then
    echo "Generating sample data..."
    python3 src/generate_sample_data.py
fi

echo ""
echo "Setup complete!"
echo ""
echo "To run the system:"
echo "  1. Activate virtual environment: source venv/bin/activate"
echo "  2. Run CLI demo: python3 main.py"
echo "  3. Or start server: python3 main.py --server"
echo ""


