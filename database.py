import sqlite3
from datetime import datetime

def inicializar_banco_de_dados():
    # Cria (ou conecta) ao arquivo do banco de dados local
    conn = sqlite3.connect('petra_fms.db')
    cursor = conn.cursor()

    # Cria a tabela de Chamados de Manutenção
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS Chamados (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            telegram_msg_id TEXT,       -- ID único da mensagem no grupo do Telegram
            equipamento TEXT,           -- Ex: Fox 8-20
            falha_reportada TEXT,       -- Ex: Mangueiras Hidráulicas
            status TEXT,                -- 'ABERTO', 'EM ATENDIMENTO', 'CONCLUÍDO'
            mecanico_nome TEXT,         -- Ex: Davi (preenchido quando clica em Assumir)
            data_abertura TEXT,         -- Timestamp de quando o operador enviou do Kivy
            data_conclusao TEXT         -- Timestamp de quando ficou Verde
        )
    ''')
    
    conn.commit()
    conn.close()
    print("Banco de dados da frota inicializado e pronto para operação!")

# Rode a função sempre que iniciar o servidor para garantir que a tabela existe
inicializar_banco_de_dados()