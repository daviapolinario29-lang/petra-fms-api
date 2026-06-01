import requests
import json

# ==========================================
# 1. CREDENCIAIS E ENDEREÇO
# ==========================================
TELEGRAM_TOKEN = "8899033416:AAGI9SlCihqnF95x-hRDhsHQ6YKrFYNRpBo"

# Atenção: Se o seu Ngrok fechou e abriu de novo, o link abaixo pode ter mudado.
# Se for o caso, atualize apenas esta linha com o novo link "https://" do Ngrok.
URL_DO_NGROK = "https://evolution-embroider-unimpeded.ngrok-free.dev"

# ==========================================
# 2. CONFIGURAÇÃO DA ROTA DO WEBHOOK
# ==========================================
url_completa_webhook = f"{URL_DO_NGROK}/webhook/telegram"
print(f"🔄 Amarrando o Telegram ao endereço real:\n{url_completa_webhook}\n")

# ==========================================
# 3. DISPARO PARA OS SERVIDORES DO TELEGRAM
# ==========================================
url_api = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/setWebhook"

try:
    resposta = requests.post(url_api, data={"url": url_completa_webhook})
    dados_resposta = resposta.json()
    
    if resposta.status_code == 200 and dados_resposta.get("ok"):
        print("✅ SUCESSO ABSOLUTO! O túnel foi restabelecido com o link correto.")
        print("Vá no Telegram e clique em 'Assumir Chamado'!")
    else:
        print("❌ ERRO NA CONFIGURAÇÃO:")
        print(json.dumps(dados_resposta, indent=4, ensure_ascii=False))
        
except requests.exceptions.RequestException as e:
    print(f"❌ ERRO DE CONEXÃO: {e}")