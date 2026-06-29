import customtkinter as ctk

from model.configuracao_agente import ConfiguracaoAgente


MODELOS_DISPONIVEIS = [
    "gemini-flash-latest",
    "gemini-2.5-pro",
    "gemini-2.5-flash",
    "gemini-2.0-flash",
]


class JanelaConfiguracao(ctk.CTk):
    # essa janela aparece primeiro, antes de qualquer conversa comecar
    # aqui o usuario cola a chave da api e ajusta como o agente vai se comportar

    def __init__(self, ao_confirmar):
        super().__init__()

        # callback chamado quando o usuario clica em "iniciar conversa"
        self._ao_confirmar = ao_confirmar

        self.title("Configurar agente")
        self.geometry("560x680")
        self.resizable(False, False)

        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        self._montar_layout()

    def _montar_layout(self):
        container = ctk.CTkFrame(self, corner_radius=18, fg_color="#1a1a2e")
        container.pack(fill="both", expand=True, padx=24, pady=24)

        titulo = ctk.CTkLabel(
            container,
            text="Monte seu agente",
            font=ctk.CTkFont(size=26, weight="bold"),
        )
        titulo.pack(pady=(28, 4))

        subtitulo = ctk.CTkLabel(
            container,
            text="Configure a personalidade e as credenciais antes de começar a conversar",
            font=ctk.CTkFont(size=13),
            text_color="#9b9bb5",
        )
        subtitulo.pack(pady=(0, 24))

        self._campo_chave = self._criar_campo(
            container, "Chave da API do Gemini", senha=True,
            placeholder="cole sua chave aqui",
        )

        self._campo_nome = self._criar_campo(
            container, "Nome do agente",
            placeholder="ex: Jarvis, Aria, Assistente...",
        )
        self._campo_nome.insert(0, "Assistente")

        self._criar_label_secao(container, "Modelo")
        self._seletor_modelo = ctk.CTkSegmentedButton(
            container,
            values=MODELOS_DISPONIVEIS,
        )
        self._seletor_modelo.set(MODELOS_DISPONIVEIS[0])
        self._seletor_modelo.pack(fill="x", padx=32, pady=(0, 20))

        self._criar_label_secao(container, "Personalidade / instruções do agente")
        self._campo_personalidade = ctk.CTkTextbox(
            container, height=110, corner_radius=12, fg_color="#25253d",
        )
        self._campo_personalidade.pack(fill="x", padx=32, pady=(0, 20))
        self._campo_personalidade.insert(
            "1.0",
            "Você é um assistente útil, direto e simpático. Responda em português do Brasil.",
        )

        self._criar_label_secao(container, "Criatividade (temperatura)")
        self._slider_temperatura = ctk.CTkSlider(
            container, from_=0, to=1, number_of_steps=10,
        )
        self._slider_temperatura.set(0.7)
        self._slider_temperatura.pack(fill="x", padx=32, pady=(0, 4))

        self._label_temperatura = ctk.CTkLabel(
            container, text="0.7  (mais baixo = mais previsível, mais alto = mais criativo)",
            font=ctk.CTkFont(size=11), text_color="#9b9bb5",
        )
        self._label_temperatura.pack(pady=(0, 16))
        self._slider_temperatura.configure(command=self._atualizar_label_temperatura)

        self._label_erro = ctk.CTkLabel(
            container, text="", text_color="#ff6b6b", font=ctk.CTkFont(size=12),
        )
        self._label_erro.pack(pady=(0, 4))

        botao_iniciar = ctk.CTkButton(
            container,
            text="Iniciar conversa",
            height=46,
            corner_radius=12,
            font=ctk.CTkFont(size=15, weight="bold"),
            fg_color="#6c5ce7",
            hover_color="#5a4bd1",
            command=self._tratar_confirmacao,
        )
        botao_iniciar.pack(fill="x", padx=32, pady=(8, 28))

    def _criar_campo(self, pai, rotulo, placeholder="", senha=False):
        self._criar_label_secao(pai, rotulo)
        campo = ctk.CTkEntry(
            pai,
            placeholder_text=placeholder,
            height=40,
            corner_radius=10,
            fg_color="#25253d",
            show="*" if senha else "",
        )
        campo.pack(fill="x", padx=32, pady=(0, 18))
        return campo

    def _criar_label_secao(self, pai, texto):
        label = ctk.CTkLabel(
            pai, text=texto, font=ctk.CTkFont(size=13, weight="bold"),
            anchor="w",
        )
        label.pack(fill="x", padx=32, pady=(0, 6))

    def _atualizar_label_temperatura(self, valor):
        valor_formatado = round(float(valor), 1)
        self._label_temperatura.configure(
            text=f"{valor_formatado}  (mais baixo = mais previsível, mais alto = mais criativo)"
        )

    def _tratar_confirmacao(self):
        chave = self._campo_chave.get().strip()

        if not chave:
            self._label_erro.configure(text="Cole sua chave da API antes de continuar")
            return

        configuracao = ConfiguracaoAgente(
            chave_api=chave,
            modelo=self._seletor_modelo.get(),
            nome_agente=self._campo_nome.get().strip() or "Assistente",
            personalidade=self._campo_personalidade.get("1.0", "end").strip(),
            temperatura=round(float(self._slider_temperatura.get()), 1),
        )

        self.destroy()
        self._ao_confirmar(configuracao)
