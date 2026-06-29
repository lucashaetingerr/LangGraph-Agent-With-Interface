from typing import Annotated, TypedDict

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages

from model.configuracao_agente import ConfiguracaoAgente


class EstadoConversa(TypedDict):
    # essa lista vai acumulando as mensagens da conversa inteira
    # e o add_messages garante que cada mensagem nova entra no historico
    # em vez de substituir o que ja existia, e isso que da memoria ao agente
    messages: Annotated[list, add_messages]


class AgenteGemini:
    # essa classe representa o agente em si: o cerebro da aplicacao
    # ela nao sabe nada sobre janelas, botoes ou interface, so sabe conversar

    def __init__(self, configuracao: ConfiguracaoAgente):
        self.configuracao = configuracao
        self.thread_id = "conversa-principal"

        self._llm = ChatGoogleGenerativeAI(
            model=configuracao.modelo,
            google_api_key=configuracao.chave_api,
            temperature=configuracao.temperatura,
        )

        self._grafo = self._montar_grafo()

    def _chamar_modelo(self, estado: EstadoConversa) -> EstadoConversa:
        mensagens = estado["messages"]

        # o system prompt sempre vai na frente, garantindo que a
        # personalidade definida na janela de setup nunca se perde
        if not mensagens or not isinstance(mensagens[0], SystemMessage):
            mensagens = [SystemMessage(content=self.configuracao.personalidade)] + mensagens

        resposta = self._llm.invoke(mensagens)
        return {"messages": [resposta]}

    def _montar_grafo(self):
        grafo = StateGraph(EstadoConversa)
        grafo.add_node("modelo", self._chamar_modelo)
        grafo.add_edge(START, "modelo")
        grafo.add_edge("modelo", END)

        # memorysaver guarda o historico em memoria enquanto o app roda,
        # associado a um thread_id, e isso permite o agente lembrar do
        # que ja foi dito sem precisar mandar o historico manualmente
        memoria = MemorySaver()
        return grafo.compile(checkpointer=memoria)

    def enviar_mensagem(self, texto: str) -> str:
        config = {"configurable": {"thread_id": self.thread_id}}

        resultado = self._grafo.invoke(
            {"messages": [HumanMessage(content=texto)]},
            config=config,
        )

        ultima_resposta = resultado["messages"][-1]
        return ultima_resposta.content

    def reiniciar_conversa(self):
        # troca o thread_id, entao o grafo passa a tratar como uma
        # conversa nova, sem historico anterior
        import uuid
        self.thread_id = f"conversa-{uuid.uuid4().hex[:8]}"

    def obter_historico(self) -> list:
        config = {"configurable": {"thread_id": self.thread_id}}
        estado_atual = self._grafo.get_state(config)
        return estado_atual.values.get("messages", [])
