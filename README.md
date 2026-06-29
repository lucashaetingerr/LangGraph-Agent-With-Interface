# Agente Gemini — Chat com interface gráfica (MVC)

Agente de IA conversacional construído com **LangGraph** + **Gemini**, com interface gráfica moderna feita em **CustomTkinter** e memória/contexto de de conversa. O projeto segue o padrão de arquitetura **MVC (Model-View-Controller)**, separando regra de negócio, interface visual e orquestração em camadas diferentes.

Ao rodar o projeto, uma janela de configuração abre primeiro, onde você define a chave da API, o modelo do Gemini, a personalidade do agente e o nível de criatividade. Depois de confirmar, uma segunda janela abre com o chat propriamente dito, e o agente vai lembrar de tudo que for dito durante aquela sessão.

---

## Estrutura do projeto

```
agente-gemini/
├── main.py                          # ponto de entrada, o arquivo que você executa
├── requirements.txt                 # lista de dependências do projeto
├── README.md                        # este arquivo
│
├── model/                           # camada de regra de negócio
│   ├── __init__.py
│   ├── configuracao_agente.py       # estrutura de dados com as configurações do agente
│   └── agente_gemini.py             # o agente em si: LangGraph + Gemini + memória
│
├── view/                            # camada de interface visual
│   ├── __init__.py
│   ├── janela_configuracao.py       # tela inicial onde você configura o agente
│   └── janela_chat.py               # tela do chat onde a conversa acontece
│
└── controller/                      # camada que conecta tudo
    ├── __init__.py
    └── controller_aplicacao.py      # orquestra a troca de telas e mensagens
```

### Estrutura principal

**`main.py`**
É o arquivo que você roda. Ele só cria o controller e chama o método que inicia a aplicação. Não tem nenhuma lógica aqui de propósito — o ponto de entrada deve ser o mais simples possível.

**`model/configuracao_agente.py`**
Define a classe `ConfiguracaoAgente`, que é basicamente uma "caixinha" com os dados que você preenche na tela inicial: chave da API, modelo escolhido, nome do agente, personalidade (system prompt) e temperatura. Também tem um método `esta_valida()` que checa se a chave da API não está vazia.

**`model/agente_gemini.py`**
O coração do projeto. Aqui mora a classe `AgenteGemini`, que monta um grafo do LangGraph com um único nó responsável por chamar o Gemini. A memória da conversa funciona através do `MemorySaver` do LangGraph, que guarda o histórico de mensagens associado a um `thread_id`. Sempre que você manda uma mensagem nova, o grafo recupera tudo que já foi dito naquela thread e manda junto, e é isso que faz o agente "lembrar" do contexto. O método `reiniciar_conversa()` simplesmente troca o `thread_id`, fazendo o agente esquecer o histórico anterior.

**`view/janela_configuracao.py`**
A primeira tela que aparece. Tem os campos para colar a chave da API, escolher o modelo do Gemini, dar um nome ao agente, escrever a personalidade dele e ajustar a temperatura (criatividade) através de um slider. Quando você clica em "Iniciar conversa", ela valida se a chave foi preenchida e dispara um callback (`ao_confirmar`) passando a configuração pronta pro controller.

**`view/janela_chat.py`**
A tela onde a conversa acontece. Tem uma área de mensagens com scroll, balões diferentes para mensagens do usuário e do agente, um indicador de "digitando..." enquanto espera a resposta da API, e um botão para começar uma nova conversa do zero. Essa janela não conversa diretamente com o Gemini — ela só avisa o controller (`ao_enviar_mensagem`) quando você manda uma mensagem.

**`controller/controller_aplicacao.py`**
A camada que liga tudo. Primeiro abre a `JanelaConfiguracao`; quando ela é confirmada, cria uma instância do `AgenteGemini` com a configuração escolhida e abre a `JanelaChat`. Cada mensagem enviada na tela do chat é processada numa thread separada (pra interface não travar enquanto espera a resposta da API) e a resposta é exibida assim que chega.

---

## Como instalar e rodar

### 1. Pré-requisitos
- Python 3.10 ou superior instalado
- Uma chave de API do Gemini, gerada em [aistudio.google.com/app/apikey](https://aistudio.google.com/app/apikey)

### 2. Instale as dependências

Dentro da pasta do projeto, rode:

```bash
pip install -r requirements.txt
```

### 3. Execute o projeto

```bash
python main.py
```

### 4. Configure o agente

A primeira janela que abre é a de configuração. Preencha:

- **Chave da API do Gemini** — cole a chave que você gerou no AI Studio
- **Nome do agente** — como ele vai se chamar (aparece no título do chat)
- **Modelo** — escolha entre os modelos disponíveis do Gemini
- **Personalidade** — escreva como você quer que o agente se comporte (esse texto vira o system prompt)
- **Temperatura** — quanto mais alto, mais criativas e variadas ficam as respostas; quanto mais baixo, mais previsíveis e diretas

Depois de preencher tudo, clique em **Iniciar conversa**.

### 5. Converse

A janela de chat abre e você já pode digitar. O agente vai lembrar de tudo que for dito enquanto aquela janela estiver aberta. Se quiser começar do zero sem fechar o programa, use o botão **Nova conversa** no topo da tela — isso limpa o histórico que o agente usa como contexto.

---

## Sobre a memória de conversa

A "memória" aqui não é um banco de dados nem um arquivo salvo no disco — ela vive na memória RAM enquanto o programa está aberto, através do checkpointer `MemorySaver` do LangGraph. Isso significa que:

- Durante a sessão, o agente lembra de tudo que foi dito.
- Se você fechar o programa e abrir de novo, o histórico anterior se perde (cada execução começa do zero).
- Clicar em "Nova conversa" tem o mesmo efeito de reiniciar o histórico, mas sem precisar fechar o programa.

Se quiser persistir o histórico entre execuções diferentes do programa (salvando em disco), seria necessário trocar o `MemorySaver` por um checkpointer como `SqliteSaver`, dentro do arquivo `model/agente_gemini.py`.

---

## Segurança da chave de API

A chave que você cola na tela de configuração fica apenas na memória do programa enquanto ele está rodando — ela não é salva em nenhum arquivo. Se quiser não precisar digitar a chave toda vez, você pode adaptar o projeto para ler de uma variável de ambiente, mas, da forma como está, o objetivo é justamente deixar a configuração centralizada na interface gráfica.

Nunca compartilhe sua chave de API em prints, repositórios públicos ou mensagens — se ela for exposta acidentalmente, gere uma nova no AI Studio e revogue a antiga.
