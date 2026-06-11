# EduFlow Setup Guide

## Prerequisites
- Python 3.11+
- Node.js 18+
- LM Studio running locally (default: http://localhost:1234)

---

## Backend Setup

`ash
# Create and activate virtual environment
python -m venv venv
venv\Scripts\activate   # Windows
source venv/bin/activate # Linux/Mac

# Install dependencies
pip install -r requirements.txt

# Copy and configure env
copy .env.example .env

# Run the backend
python -m backend.app
`

Backend runs on: http://localhost:5000

---

## Frontend Setup

`ash
cd frontend
npm install
copy .env.example .env
npm start
`

Frontend runs on: http://localhost:3000

---

## LM Studio
1. Download LM Studio from https://lmstudio.ai
2. Load a model (e.g., Mistral 7B)
3. Start the local server on port 1234
