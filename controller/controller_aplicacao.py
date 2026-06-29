import threading

from model.agente_gemini import AgenteGemini
from model.configuracao_agente import ConfiguracaoAgente
from view.janela_chat import JanelaChat
from view.janela_configuracao import JanelaConfiguracao


class ControllerAplicacao:
    # essa classe e o maestro: ela nao guarda regra de negocio (isso e do model)
    # e nao desenha nada na tela (isso e da view), ela so liga uma coisa na outra

    def __init__(self):
        self._agente: AgenteGemini | None = None
        self._janela_chat: JanelaChat | None = None

    def iniciar(self):
        # tudo comeca pela tela de configuracao
        janela_configuracao = JanelaConfiguracao(ao_confirmar=self._abrir_chat)
        janela_configuracao.mainloop()

    def _abrir_chat(self, configuracao: ConfiguracaoAgente):
        try:
            self._agente = AgenteGemini(configuracao)
        except Exception as erro:
            print(f"falha ao criar o agente: {erro}")
            return

        self._janela_chat = JanelaChat(
            nome_agente=configuracao.nome_agente,
            ao_enviar_mensagem=self._processar_mensagem,
            ao_reiniciar=self._reiniciar_conversa,
        )
        self._janela_chat.mainloop()

    def _processar_mensagem(self, texto: str):
        # a chamada pra api demora um pouco, entao roda em outra thread
        # pra janela nao travar enquanto espera a resposta do gemini
        self._janela_chat.mostrar_carregando()

        def tarefa():
            try:
                resposta = self._agente.enviar_mensagem(texto)
            except Exception as erro:
                resposta = f"deu erro ao falar com o gemini: {erro}"

            self._janela_chat.esconder_carregando()
            self._janela_chat.adicionar_mensagem_agente(resposta)

        threading.Thread(target=tarefa, daemon=True).start()

    def _reiniciar_conversa(self):
        self._agente.reiniciar_conversa()
