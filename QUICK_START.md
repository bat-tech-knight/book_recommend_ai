# Quick Start Guide

## System Requirements

Your system needs the following Python packages installed. Run these commands:

```bash
sudo apt install python3-pip python3-venv
```

## Installation Steps

Once the packages are installed, run:

```bash
# 1. Create virtual environment
python3 -m venv venv

# 2. Activate virtual environment
source venv/bin/activate

# 3. Upgrade pip
pip install --upgrade pip

# 4. Install project dependencies
pip install -r requirements.txt

# 5. Generate sample data (if not already generated)
python3 src/generate_sample_data.py
```

## Running the Project

### Option 1: CLI Demo
```bash
source venv/bin/activate  # If not already activated
python3 main.py
```

### Option 2: API Server
```bash
source venv/bin/activate  # If not already activated
python3 main.py --server
```

Then open your browser to:
- **Demo Interface**: http://127.0.0.1:8000/demo
- **API Documentation**: http://127.0.0.1:8000/docs
- **Health Check**: http://127.0.0.1:8000/health

## One-Command Setup (After Installing python3-pip and python3-venv)

```bash
python3 -m venv venv && source venv/bin/activate && pip install --upgrade pip && pip install -r requirements.txt && python3 src/generate_sample_data.py && echo "Setup complete! Run: python3 main.py --server"
```

## Troubleshooting

**If you see "pip not found":**
```bash
sudo apt install python3-pip
```

**If you see "venv not available":**
```bash
sudo apt install python3-venv
```

**If you see permission errors:**
Make sure you're using a virtual environment (recommended) or use `--user` flag:
```bash
pip install --user -r requirements.txt
```


