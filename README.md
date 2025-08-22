# ChatGPT Clone (Streamlit)

## Description
A simple ChatGPT-like web app using Streamlit. Uses OpenAI Chat API when `OPENAI_API_KEY` is set; otherwise falls back to a local transformers model (`gpt2`) for demo use.

## Setup

1. Create virtual environment and install dependencies:
```bash
python -m venv .venv
# Linux / mac
source .venv/bin/activate
# Windows (PowerShell)
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
