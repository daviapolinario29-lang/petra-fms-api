import kivy
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.spinner import Spinner
from kivy.uix.button import Button
from kivy.uix.tabbedpanel import TabbedPanel, TabbedPanelItem
from kivy.clock import mainthread
from kivy.graphics import Color, Rectangle
import requests
import threading

# ==========================================
# CONFIGURAÇÃO DE REDE DA API (PETRA FMS)
# ==========================================
API_URL = "http://127.0.0.1:8000/api/novo-chamado"

class InterfacePrincipal(TabbedPanel):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.do_default_tab = False
        
        # ==========================================
        # ABA 1: INÍCIO (Dashboard Resumo Diário)
        # ==========================================
        self.aba1 = TabbedPanelItem(text="1. Início")
        self.setup_aba_inicio()
        self.add_widget(self.aba1)
        
        # ==========================================
        # ABA 2: PRODUÇÃO (Apontamento)
        # ==========================================
        self.aba2 = TabbedPanelItem(text="2. Produção")
        self.aba2.add_widget(Label(text="Apontamento de Carga e Britagem (Em Construção)", font_size=18))
        self.add_widget(self.aba2)
        
        # ==========================================
        # ABA 3: COMBUSTÍVEL
        # ==========================================
        self.aba3 = TabbedPanelItem(text="3. Combustível")
        self.aba3.add_widget(Label(text="Controle de Abastecimento da Frota (Em Construção)", font_size=18))
        self.add_widget(self.aba3)
        
        # ==========================================
        # ABA 4: CHECK-LIST (Integração com Telegram)
        # ==========================================
        self.aba4 = TabbedPanelItem(text="4. Check-list")
        self.setup_aba_checklist()
        self.add_widget(self.aba4)

    # ------------------------------------------
    # CONSTRUÇÃO DA ABA 1 (INÍCIO)
    # ------------------------------------------
    def setup_aba_inicio(self):
        layout_principal = BoxLayout(orientation='vertical', padding=20, spacing=20)
        
        # Título do Dashboard
        layout_principal.add_widget(Label(
            text="Resumo Operacional Diário", 
            font_size=24, bold=True, size_hint=(1, 0.15)
        ))
        
        # Grid para os cartões de indicadores
        grid_indicadores = GridLayout(cols=2, spacing=15, size_hint=(1, 0.85))
        
        # Cartão 1: Produção (Exemplo visual)
        btn_prod = Button(
            text="CARGAS HOJE\n\n24", 
            font_size=20, bold=True, halign='center',
            background_color=(0.2, 0.6, 0.8, 1)
        )
        grid_indicadores.add_widget(btn_prod)
        
        # Cartão 2: Britagem
        btn_brita = Button(
            text="BRITAGEM (t)\n\n450", 
            font_size=20, bold=True, halign='center',
            background_color=(0.3, 0.7, 0.3, 1)
        )
        grid_indicadores.add_widget(btn_brita)
        
        # Cartão 3: Status da Frota
        btn_frota = Button(
            text="MÁQUINAS PARADAS\n\n1", 
            font_size=20, bold=True, halign='center',
            background_color=(0.8, 0.2, 0.2, 1)
        )
        grid_indicadores.add_widget(btn_frota)
        
        # Cartão 4: Atualização
        btn_sync = Button(
            text="SINCRONIZAR\nBASE DE DADOS", 
            font_size=18, bold=True, halign='center',
            background_color=(0.4, 0.4, 0.4, 1)
        )
        grid_indicadores.add_widget(btn_sync)
        
        layout_principal.add_widget(grid_indicadores)
        self.aba1.add_widget(layout_principal)

    # ------------------------------------------
    # CONSTRUÇÃO DA ABA 4 (CHECK-LIST)
    # ------------------------------------------
    def setup_aba_checklist(self):
        layout = BoxLayout(orientation='vertical', padding=20, spacing=15)
        
        layout.add_widget(Label(text="Inspeção de Maquinário", font_size=20, bold=True, size_hint=(1, 0.1)))
        
        layout.add_widget(Label(text="Equipamento:", size_hint=(1, 0.1)))
        self.spinner_equipamento = Spinner(
            text='Fox 8-20',
            values=('Fox 8-20', 'Mercedes Actros 4844', 'Britador Mandíbula', 'Pá Carregadeira'),
            size_hint=(1, 0.2)
        )
        layout.add_widget(self.spinner_equipamento)
        
        layout.add_widget(Label(text="Item Inspecionado:", size_hint=(1, 0.1)))
        self.spinner_falha = Spinner(
            text='Mangueiras Hidráulicas',
            values=('Mangueiras Hidráulicas', 'Martelo de Perfuração', 'Motor / Horímetro', 'Sistema Elétrico'),
            size_hint=(1, 0.2)
        )
        layout.add_widget(self.spinner_falha)
        
        layout.add_widget(Label(text="Status da Inspeção:", size_hint=(1, 0.1)))
        self.spinner_status = Spinner(
            text='OK',
            values=('OK', 'DEFEITO', 'ISOLADO'),
            size_hint=(1, 0.2)
        )
        layout.add_widget(self.spinner_status)
        
        self.btn_enviar = Button(
            text="ENVIAR CHECK-LIST", 
            background_color=(1, 0.2, 0.2, 1),
            bold=True, size_hint=(1, 0.2)
        )
        self.btn_enviar.bind(on_release=self.iniciar_envio)
        layout.add_widget(self.btn_enviar)
        
        self.label_feedback = Label(text="", size_hint=(1, 0.1))
        layout.add_widget(self.label_feedback)
        
        self.aba4.add_widget(layout)

    # ------------------------------------------
    # LÓGICA DE PROCESSAMENTO (CHECK-LIST)
    # ------------------------------------------
    def iniciar_envio(self, instance):
        equipamento = self.spinner_equipamento.text
        falha = self.spinner_falha.text
        status = self.spinner_status.text
        
        if status != 'DEFEITO':
            self.label_feedback.text = "Tudo certo. Apenas itens com DEFEITO geram alerta."
            self.label_feedback.color = (1, 1, 1, 1)
            return
            
        self.label_feedback.text = "Processando e enviando para a central..."
        self.label_feedback.color = (1, 1, 0, 1)
        self.btn_enviar.disabled = True
        
        thread = threading.Thread(target=self._comunicar_com_servidor, args=(equipamento, falha))
        thread.start()

    def _comunicar_com_servidor(self, equipamento, falha):
        payload = {"equipamento": equipamento, "falha": falha}
        try:
            resposta = requests.post(API_URL, json=payload, timeout=10)
            if resposta.status_code == 200:
                self.sucesso_interface()
            else:
                self.erro_interface(f"Falha de Comunicação: Código {resposta.status_code}")
        except requests.exceptions.RequestException:
            self.erro_interface("Servidor offline. Verifique se o FastAPI está rodando.")

    @mainthread
    def sucesso_interface(self):
        self.label_feedback.text = "Cartão Vermelho disparado no grupo com sucesso!"
        self.label_feedback.color = (0, 1, 0, 1)
        self.btn_enviar.disabled = False
        self.spinner_status.text = 'OK'

    @mainthread
    def erro_interface(self, msg):
        self.label_feedback.text = msg
        self.label_feedback.color = (1, 0, 0, 1)
        self.btn_enviar.disabled = False

class PetraFMSApp(App):
    def build(self):
        self.title = 'Petra FMS - Terminal Mobile'
        return InterfacePrincipal()

if __name__ == '__main__':
    PetraFMSApp().run()