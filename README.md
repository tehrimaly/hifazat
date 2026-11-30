# Hifazat (حفاظت)

An AI safety assistant for women facing online harassment in Pakistan. Paste a message in English, Urdu or Roman Urdu and Hifazat classifies it (harassment, threat, blackmail or sextortion, stalking, scam, safe), rates severity, gives clear next steps, and generates a downloadable evidence summary with local helpline contacts.

Built solo for the National Hackathon 2026, Track 3 (Health, Education and Social Impact). Hifazat is the support and awareness side of a larger project; image protection against AI misuse is planned future work.

## Run locally

1. pip install -r requirements.txt
2. Set your key. PowerShell: $env:GROQ_API_KEY="your_key"  (Mac/Linux: export GROQ_API_KEY=your_key)
3. streamlit run app.py

## Deploy on Streamlit Community Cloud

Create the app from this repo with main file app.py, then add GROQ_API_KEY under Advanced settings, Secrets. Never commit your key.

## Architecture

Streamlit UI, one model function (_call_model in app.py) that returns structured JSON, and a text report builder. The model layer is isolated so it can be swapped for AWS Bedrock or Comprehend, with S3 for encrypted evidence storage.

## Privacy

No accounts and no database. Messages are sent for analysis and shown only in the session.

## Limits

Prototype. Not legal advice. Not yet tested with real users. Verify helpline numbers before relying on them.

## Roadmap

Screenshot OCR, voice notes, WhatsApp bot, Urdu interface, AWS integration, pilot with women students.
