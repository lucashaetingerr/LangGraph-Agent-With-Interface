import customtkinter as ctk


class JanelaChat(ctk.CTk):
    # janela principal onde a conversa de fato acontece
    # ela so dispara eventos (mensagem enviada, pedido de reiniciar) e
    # quem decide o que fazer com isso e o controller

    def __init__(self, nome_agente: str, ao_enviar_mensagem, ao_reiniciar):
        super().__init__()

        self._ao_enviar_mensagem = ao_enviar_mensagem
        self._ao_reiniciar = ao_reiniciar
        self._nome_agente = nome_agente

        self.title(f"Conversa com {nome_agente}")
        self.geometry("760x720")
        self.minsize(560, 480)

        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        self._montar_layout()

    def _montar_layout(self):
        topo = ctk.CTkFrame(self, height=64, corner_radius=0, fg_color="#1a1a2e")
        topo.pack(fill="x")

        titulo = ctk.CTkLabel(
            topo, text=f"💬  {self._nome_agente}",
            font=ctk.CTkFont(size=18, weight="bold"),
        )
        titulo.pack(side="left", padx=20, pady=14)

        botao_reiniciar = ctk.CTkButton(
            topo, text="Nova conversa", width=120, height=32,
            corner_radius=10, fg_color="#393960", hover_color="#4a4a78",
            command=self._tratar_reiniciar,
        )
        botao_reiniciar.pack(side="right", padx=20, pady=14)

        self._area_mensagens = ctk.CTkScrollableFrame(
            self, fg_color="#13131f", corner_radius=0,
        )
        self._area_mensagens.pack(fill="both", expand=True, padx=0, pady=0)

        rodape = ctk.CTkFrame(self, height=72, corner_radius=0, fg_color="#1a1a2e")
        rodape.pack(fill="x", side="bottom")

        self._campo_entrada = ctk.CTkEntry(
            rodape, placeholder_text="Digite sua mensagem...",
            height=44, corner_radius=14, fg_color="#25253d",
            font=ctk.CTkFont(size=14),
        )
        self._campo_entrada.pack(side="left", fill="x", expand=True, padx=(20, 10), pady=14)
        self._campo_entrada.bind("<Return>", lambda evento: self._tratar_envio())

        botao_enviar = ctk.CTkButton(
            rodape, text="Enviar", width=90, height=44,
            corner_radius=14, fg_color="#6c5ce7", hover_color="#5a4bd1",
            font=ctk.CTkFont(size=14, weight="bold"),
            command=self._tratar_envio,
        )
        botao_enviar.pack(side="right", padx=(0, 20), pady=14)

        self.adicionar_mensagem_sistema(
            f"Conversa iniciada. Pode mandar a primeira mensagem pro {self._nome_agente}."
        )

    def _tratar_envio(self):
        texto = self._campo_entrada.get().strip()
        if not texto:
            return

        self._campo_entrada.delete(0, "end")
        self.adicionar_mensagem_usuario(texto)
        self._ao_enviar_mensagem(texto)

    def _tratar_reiniciar(self):
        self._limpar_mensagens()
        self.adicionar_mensagem_sistema("Conversa reiniciada. O histórico anterior foi apagado.")
        self._ao_reiniciar()

    def _limpar_mensagens(self):
        for filho in self._area_mensagens.winfo_children():
            filho.destroy()

    def adicionar_mensagem_usuario(self, texto: str):
        self._adicionar_balao(texto, alinhar_direita=True, cor_fundo="#6c5ce7")

    def adicionar_mensagem_agente(self, texto: str):
        self._adicionar_balao(texto, alinhar_direita=False, cor_fundo="#25253d")

    def adicionar_mensagem_sistema(self, texto: str):
        label = ctk.CTkLabel(
            self._area_mensagens, text=texto,
            font=ctk.CTkFont(size=11, slant="italic"),
            text_color="#6b6b85",
        )
        label.pack(pady=8)
        self._rolar_para_baixo()

    def _adicionar_balao(self, texto: str, alinhar_direita: bool, cor_fundo: str):
        linha = ctk.CTkFrame(self._area_mensagens, fg_color="transparent")
        linha.pack(fill="x", padx=16, pady=6)

        balao = ctk.CTkLabel(
            linha, text=texto, font=ctk.CTkFont(size=13),
            fg_color=cor_fundo, corner_radius=14,
            wraplength=480, justify="left",
            padx=14, pady=10,
        )
        balao.pack(side="right" if alinhar_direita else "left")

        self._rolar_para_baixo()

    def _rolar_para_baixo(self):
        self.after(50, lambda: self._area_mensagens._parent_canvas.yview_moveto(1.0))

    def mostrar_carregando(self):
        self._indicador_carregando = ctk.CTkLabel(
            self._area_mensagens, text="digitando...",
            font=ctk.CTkFont(size=12, slant="italic"), text_color="#6b6b85",
        )
        self._indicador_carregando.pack(anchor="w", padx=20, pady=4)
        self._rolar_para_baixo()

    def esconder_carregando(self):
        if hasattr(self, "_indicador_carregando"):
            self._indicador_carregando.destroy()
