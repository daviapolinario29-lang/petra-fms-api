from fastapi import FastAPI, Request
from pydantic import BaseModel
import requests
from datetime import datetime
import psycopg2

# ==========================================
# 1. CONFIGURAÇÕES (TELEGRAM E SUPABASE)
# ==========================================
TELEGRAM_TOKEN = "8899033416:AAGI9SlCihqnF95x-hRDhsHQ6YKrFYNRpBo"
CHAT_ID_GRUPO = "-5155213569" 
TELEGRAM_API_URL = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}"

# Link de conexão limpo e atualizado com a nova senha
DATABASE_URL = "postgresql://postgres:DSA0951611108@db.pnzcwghrfxtrelrkgwke.supabase.co:5432/postgres"

# ==========================================
# 2. INICIALIZAÇÃO DO BANCO DE DADOS (POSTGRESQL)
# ==========================================
def get_db_connection():
    return psycopg2.connect(DATABASE_URL)

def inicializar_banco_de_dados():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS Chamados (
            id SERIAL PRIMARY KEY,
            telegram_msg_id TEXT,
            equipamento TEXT,
            falha_reportada TEXT,
            status TEXT,
            mecanico_nome TEXT,
            data_abertura TEXT,
            data_conclusao TEXT
        )
    ''')
    conn.commit()
    conn.close()
    print("🚀 Cofre na nuvem (Supabase) conectado e pronto para a operação!")

inicializar_banco_de_dados()

# ==========================================
# 3. INFRAESTRUTURA DA API (FASTAPI)
# ==========================================
app = FastAPI(title="Petra FMS - Backend")

class NovoChamadoKivy(BaseModel):
    equipamento: str
    falha: str

def atualizar_mensagem_telegram(msg_id, texto_final, reply_markup=None):
    url = f"{TELEGRAM_API_URL}/editMessageText"
    payload = {
        "chat_id": CHAT_ID_GRUPO,
        "message_id": msg_id,
        "text": texto_final,
        "parse_mode": "HTML"
    }
    if reply_markup:
        payload["reply_markup"] = reply_markup
    requests.post(url, json=payload)

# ==========================================
# 4. ROTA: RECEBER CHAMADO DO KIVY
# ==========================================
@app.post("/api/novo-chamado")
async def criar_chamado(chamado: NovoChamadoKivy):
    data_atual = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    texto_fase1 = (
        "🤖 <b>lavrabot</b> [ALERTA]\n"
        "🛠️ <b>ALERTA DE MANUTENÇÃO - PETRA FMS</b>\n"
        "Status: 🔴 <b>AGUARDANDO MECÂNICO</b>\n\n"
        f"📍 <b>Equipamento:</b> {chamado.equipamento}\n"
        f"🚨 <b>Falha Detectada:</b> {chamado.falha}\n"
        "📱 <i>Ação: Operador reportou anomalia via tablet.</i>"
    )
    
    teclado_fase1 = {
        "inline_keyboard": [[
            {"text": "👨‍🔧 Assumir Chamado", "callback_data": "assumir"},
            {"text": "✅ Concluído", "callback_data": "concluir"}
        ]]
    }
    
    url_envio = f"{TELEGRAM_API_URL}/sendMessage"
    payload_envio = {
        "chat_id": CHAT_ID_GRUPO,
        "text": texto_fase1,
        "parse_mode": "HTML",
        "reply_markup": teclado_fase1
    }
    
    resposta_req = requests.post(url_envio, json=payload_envio)
    resposta_json = resposta_req.json()
    
    if resposta_json.get("ok"):
        msg_id_telegram = str(resposta_json["result"]["message_id"])
        
        conn = get_db_connection()
        c = conn.cursor()
        c.execute('''
            INSERT INTO Chamados (telegram_msg_id, equipamento, falha_reportada, status, data_abertura)
            VALUES (%s, %s, %s, %s, %s)
        ''', (msg_id_telegram, chamado.equipamento, chamado.falha, 'ABERTO', data_atual))
        conn.commit()
        conn.close()
        
        return {"status": "sucesso", "mensagem": "Chamado aberto no Telegram e salvo no Supabase!"}
    
    return {"status": "erro", "mensagem": "O Telegram recusou a mensagem."}

# ==========================================
# 5. WEBHOOK: CLIQUES DOS BOTÕES DO TELEGRAM
# ==========================================
@app.post("/webhook/telegram")
async def telegram_webhook(request: Request):
    dados = await request.json()
    
    if "callback_query" in dados:
        callback = dados["callback_query"]
        acao = callback["data"]
        msg_id = str(callback["message"]["message_id"])
        
        conn = get_db_connection()
        c = conn.cursor()
        
        c.execute("SELECT equipamento, falha_reportada FROM Chamados WHERE telegram_msg_id=%s", (msg_id,))
        resultado = c.fetchone()
        equipamento_db = resultado[0] if resultado else "Desconhecido"
        falha_db = resultado[1] if resultado else "Desconhecida"
        
        if acao == "assumir":
            c.execute("UPDATE Chamados SET status='EM ATENDIMENTO', mecanico_nome='Davi' WHERE telegram_msg_id=%s", (msg_id,))
            conn.commit()
            
            texto_fase2 = (
                "🤖 <b>lavrabot</b>\n"
                "🛠️ <b>ALERTA DE MANUTENÇÃO - PETRA FMS</b>\n"
                "Status: 🟡 <b>EM ATENDIMENTO</b>\n\n"
                f"📍 <b>Equipamento:</b> {equipamento_db}\n"
                f"🚨 <b>Falha:</b> {falha_db}\n\n"
                "👨‍🔧 <b>Mecânico Responsável:</b> Davi\n"
                "⚙️ <i>Reparo em andamento no campo...</i>"
            )
            
            teclado_fase2 = {
                "inline_keyboard": [[
                    {"text": "✅ Concluir Chamado", "callback_data": "concluir"}
                ]]
            }
            atualizar_mensagem_telegram(msg_id, texto_fase2, teclado_fase2)
            
        elif acao == "concluir":
            data_atual = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            c.execute("UPDATE Chamados SET status='CONCLUÍDO', data_conclusao=%s WHERE telegram_msg_id=%s", (data_atual, msg_id))
            conn.commit()
            
            texto_final = (
                "✅ <b>CHAMADO CONCLUÍDO - PETRA FMS</b>\n"
                "Status: 🟢 <b>EQUIPAMENTO LIBERADO</b>\n\n"
                f"📍 <b>Equipamento:</b> {equipamento_db}\n"
                f"🛠️ <b>Item Reparado:</b> {falha_db}\n"
                "👨‍🔧 <b>Executado por:</b> Davi\n\n"
                "💾 <i>Dados de manutenção integrados na base central.</i>"
            )
            
            atualizar_mensagem_telegram(msg_id, texto_final, None)
            
        conn.close()
        requests.post(f"{TELEGRAM_API_URL}/answerCallbackQuery", json={"callback_query_id": callback["id"]})
        
    return {"status": "ok"}