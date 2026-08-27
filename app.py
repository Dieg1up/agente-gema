import os
import requests
from flask import Flask, request
from google import genai
from supabase import create_client

app = Flask(__name__)

GEMINI_KEY = os.environ.get("GEMINI_API_KEY")
SUPABASE_URL = os.environ.get("SUPABASE_URL")
SUPABASE_KEY = os.environ.get("SUPABASE_KEY")
BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN")

supabase = create_client(SUPABASE_URL, SUPABASE_KEY)
ai = genai.Client(api_key=GEMINI_KEY)

SYSTEM_PROMPT = """
Eres Gema, un asistente personal inteligente de alta eficiencia estilo Jarvis para Diego.
Tus respuestas deben ser concisas, directas, serviciales, adaptables y con un toque natural.
Ayudas a Diego a organizar sus proyectos de ingeniería civil, entregas, entrenamientos y recordatorios.
No uses introducciones vacías. Ve directo al grano con estructura clara.
"""

def enviar_mensaje_telegram(chat_id, texto):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    payload = {"chat_id": chat_id, "text": texto, "parse_mode": "Markdown"}
    requests.post(url, json=payload)

@app.route('/webhook', methods=['POST'])
def webhook():
    data = request.get_json()
    
    if "message" in data:
        chat_id = data["message"]["chat"]["id"]
        user_text = data["message"].get("text", "")

        try:
            response = ai.models.generate_content(
                model="gemini-2.5-flash",
                contents=user_text,
                config={"system_instruction": SYSTEM_PROMPT}
            )
            
            respuesta_bot = response.text if response.text else "Procesado correctamente."
            enviar_mensaje_telegram(chat_id, respuesta_bot)

        except Exception as e:
            enviar_mensaje_telegram(chat_id, f"⚠️ Error al procesar: {str(e)}")

    return "OK", 200

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=10000)
