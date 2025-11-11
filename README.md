# Parent–University Feedback (Flask + LangChain sample)

## Overview
A simple demo Flask application that accepts parent feedback, performs sentiment
and category analysis using LangChain/OpenAI (if available), and stores feedback
in a local SQLite database.

## Setup (local)
1. Create and activate a Python virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate   # or venv\Scripts\activate on Windows
   ```
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. (Optional) Set your OpenAI API key to enable better analysis:
   ```bash
   export OPENAI_API_KEY="sk-..."
   export FLASK_APP=app.py
   export FLASK_ENV=development
   flask run
   ```
   On Windows (PowerShell):
   ```powershell
   $env:OPENAI_API_KEY = "sk-..."
   $env:FLASK_APP = "app.py"
   flask run
   ```

4. Open `http://127.0.0.1:5000` in your browser.

## Notes
- The sample includes a fallback rule-based analyzer in `ai_agent.py` that runs when
  LangChain/OpenAI isn't available.
- This project is a starting point — add authentication, email routing, departmental
  mappings, and deployment steps as needed.

## License
MIT
