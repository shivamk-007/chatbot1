# Data Analysis Chatbot (Streamlit + Gemini)

## Run locally
1. pip install -r requirements.txt
2. Copy .streamlit/secrets.toml.example to .streamlit/secrets.toml and add your Gemini API key
   (or set the GEMINI_API_KEY environment variable).
3. streamlit run app.py

## Files
- app.py            Streamlit chat app
- knowledge_base.txt  The knowledge base text sent to the model (edit freely)
- SYSTEM_PROMPT in app.py controls the bot's behaviour

## Deploy on Streamlit Community Cloud
Push to GitHub, create the app, and paste GEMINI_API_KEY into the app's Secrets settings.
