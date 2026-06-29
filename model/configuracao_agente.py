from dataclasses import dataclass


@dataclass
class ConfiguracaoAgente:
    # guarda tudo que o usuario define na janela de setup antes do chat comecar

    chave_api: str
    modelo: str = "gemini-flash-latest"
    nome_agente: str = "Assistente"
    personalidade: str = "Você é um assistente útil, direto e simpático. Responda em português do Brasil."
    temperatura: float = 0.7

    def esta_valida(self) -> bool:
        # uma chave em branco ou so com espaco nao serve pra nada
        return bool(self.chave_api and self.chave_api.strip())
