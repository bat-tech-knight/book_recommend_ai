# Installation Instructions

## Prerequisites

This system requires Python 3.10+ and pip. 

## Quick Installation

### Step 1: Install pip (if not already installed)

On Ubuntu/Debian:
```bash
sudo apt install python3-pip
```

On other systems, follow the appropriate method for your OS.

### Step 2: Install Dependencies

**Option A: Using the setup script (recommended)**
```bash
./setup.sh
```

**Option B: Manual installation**
```bash
# Create virtual environment (recommended)
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Generate sample data
python3 src/generate_sample_data.py
```

### Step 3: Run the System

**CLI Demo:**
```bash
python3 main.py
```

**API Server:**
```bash
python3 main.py --server
```

Then visit:
- API Docs: http://127.0.0.1:8000/docs
- Demo Page: http://127.0.0.1:8000/demo

## Troubleshooting

### pip not found
If you get "pip not found", install it:
```bash
sudo apt install python3-pip
```

### Permission errors
Use a virtual environment (recommended) or install with `--user`:
```bash
pip install --user -r requirements.txt
```

### Missing dependencies
Make sure all packages in `requirements.txt` are installed. If you encounter issues with specific packages, you can install them individually.

## Optional: OpenAI API Key

For enhanced LLM explanations, create a `.env` file:
```
OPENAI_API_KEY=your_api_key_here
```

The system works without it, but explanations will be more generic.


