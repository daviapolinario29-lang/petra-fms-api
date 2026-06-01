import requests

TOKEN = "8899033416:AAGI9SlCihqnF95x-hRDhsHQ6YKrFYNRpBo"

print("📡 A ligar o Radar do Telegram...\n")
url = f"https://api.telegram.org/bot{TOKEN}/getUpdates"

try:
    resposta = requests.get(url).json()
    resultados = resposta.get("result", [])
    
    if not resultados:
        print("❌ O robô não ouviu nada.")
        print("Vá ao grupo, escreva '@lavrapetra_bot radar' e corra este script novamente.")
    else:
        print("✅ SINAIS DETETADOS:\n")
        ids_encontrados = set()
        
        for item in resultados:
            if "message" in item:
                chat = item["message"]["chat"]
                chat_id = chat.get("id")
                
                # Para não repetir o mesmo ID várias vezes
                if chat_id not in ids_encontrados:
                    tipo = chat.get("type", "desconhecido")
                    nome = chat.get("title", chat.get("first_name", "Sem Nome"))
                    
                    print(f"📍 Sala Encontrada: {nome} (Tipo: {tipo})")
                    print(f"🔑 O SEU ID EXATO É: {chat_id}")
                    print("-" * 40)
                    ids_encontrados.add(chat_id)
                    
except Exception as e:
    print(f"Erro ao ligar radar: {e}")