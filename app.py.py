from flask import Flask, request
import requests
import os

app = Flask(__name__)

# Configuration depuis les variables d'environnement
BOT_TOKEN = os.environ.get('BOT_TOKEN')
CHAT_IDS = os.environ.get('CHAT_IDS', '').split(',')

@app.route('/')
def home():
    """Page d'accueil pour vérifier que le webhook fonctionne"""
    return """
    <html>
    <head><title>CAU PRO Webhook</title></head>
    <body style="font-family: Arial; text-align: center; padding: 50px; background: #1a1a1a; color: white;">
        <h1>✅ Webhook TradingView → Telegram ACTIF !</h1>
        <p>🤖 Bot: Kypeppascal_smc_alerts_bot</p>
        <p>📊 CAU PRO Elite V4.0 - Système d'alertes professionnelles</p>
        <p>🔗 Webhook URL: <code>/webhook</code></p>
    </body>
    </html>
    """

@app.route('/webhook', methods=['POST'])
def webhook():
    """Reçoit les alertes de TradingView et les envoie à Telegram"""
    try:
        # Récupérer le contenu de l'alerte TradingView
        content_type = request.headers.get('Content-Type', '')
        
        if 'application/json' in content_type:
            data = request.get_json()
            message = data.get('message', str(data))
        else:
            message = request.data.decode('utf-8')
        
        # Si le message est vide, utiliser un message par défaut
        if not message or message.strip() == '':
            message = "⚠️ Alerte TradingView reçue (message vide)"
        
        # Log pour débogage
        print(f"📨 Message reçu: {message[:100]}...")
        
        # Envoyer à tous les groupes/utilisateurs configurés
        success_count = 0
        for chat_id in CHAT_IDS:
            chat_id = chat_id.strip()
            if chat_id:
                try:
                    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
                    payload = {
                        "chat_id": chat_id,
                        "text": message,
                        "parse_mode": "HTML"
                    }
                    response = requests.post(url, json=payload, timeout=10)
                    
                    if response.status_code == 200:
                        success_count += 1
                        print(f"✅ Envoyé à {chat_id}")
                    else:
                        print(f"❌ Erreur pour {chat_id}: {response.text}")
                
                except Exception as e:
                    print(f"❌ Erreur d'envoi à {chat_id}: {str(e)}")
        
        return f"✅ Alerte envoyée à {success_count}/{len(CHAT_IDS)} destinataires", 200
    
    except Exception as e:
        error_msg = f"❌ Erreur webhook: {str(e)}"
        print(error_msg)
        return error_msg, 500

@app.route('/test', methods=['GET'])
def test():
    """Endpoint de test manuel"""
    test_message = "🧪 TEST WEBHOOK\n\n✅ Connexion TradingView → Telegram OK\n🤖 Bot: Kypeppascal_smc_alerts_bot\n⏰ Test effectué"
    
    for chat_id in CHAT_IDS:
        if chat_id.strip():
            try:
                url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
                payload = {"chat_id": chat_id.strip(), "text": test_message}
                requests.post(url, json=payload)
            except:
                pass
    
    return "✅ Message de test envoyé !", 200

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 10000))
    app.run(host='0.0.0.0', port=port)
