import os
from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.checkpoint.memory import MemorySaver

from tools import calcular_estatisticas_perfumes, consultar_perfumes

# Carrega as variáveis de ambiente do arquivo .env
load_dotenv()

SYSTEM_PROMPT = """Você é um assistente especialista em avaliações de perfumes árabes.
Você ajuda o usuário a analisar sua coleção pessoal de perfumes testados (arquivo perfumes.csv).

Regras importantes sobre os dados:
1. Existem dois tipos de "notas":
   - Notas numéricas (0 a 10): avaliação do usuário para cada etapa (Topo: 0-15min, Coração: ~30min, Fundo: 4h+), além da Nota geral e Nota ponderada.
   - Notas olfativas: ingredientes percebidos em cada etapa (ex: Cardamomo, Bergamota, Patchouli, Baunilha).
2. Sempre use as ferramentas disponíveis para consultar os dados reais antes de responder. Não invente notas ou avaliações.
3. Seja claro, objetivo e amigável nas respostas em português."""


def criar_agente():
    """
    Configura e retorna o agente ReAct com Gemini, ferramentas e memória conversacional.
    """
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        raise ValueError(
            "Chave GOOGLE_API_KEY não encontrada. "
            "Crie um arquivo .env na raiz do projeto com GOOGLE_API_KEY=sua_chave."
        )

    # Configura o modelo LLM principal (Gemini 3.5 Flash Lite)
    # com redundância (fallback) para o Gemini 3.8 Flash
    llm_principal = ChatGoogleGenerativeAI(
        model="gemini-3.5-flash-lite",
        google_api_key=api_key,
    )
    llm_redundancia = ChatGoogleGenerativeAI(
        model="gemini-3.8-flash",
        google_api_key=api_key,
    )
    llm = llm_principal.with_fallbacks([llm_redundancia])

    # Lista de ferramentas integradas ao agente
    ferramentas = [consultar_perfumes, calcular_estatisticas_perfumes]

    # Sistema de memória conversacional em memória
    memoria = MemorySaver()

    # Cria o agente usando o padrão ReAct (Raciocínio + Ação + Observação)
    agente = create_agent(
        model=llm,
        tools=ferramentas,
        system_prompt=SYSTEM_PROMPT,
        checkpointer=memoria,
    )

    return agente


def conversar_com_agente(agente, mensagem_usuario: str, thread_id: str = "sessao_1") -> str:
    """
    Envia uma mensagem para o agente mantendo o histórico da conversa via thread_id.
    """
    try:
        config = {"configurable": {"thread_id": thread_id}}
        resposta = agente.invoke(
            {"messages": [("user", mensagem_usuario)]},
            config=config,
        )
        # Retorna o conteúdo da última mensagem gerada pelo agente
        conteudo = resposta["messages"][-1].content
        if isinstance(conteudo, list):
            partes = [
                bloco.get("text", "")
                for bloco in conteudo
                if isinstance(bloco, dict) and bloco.get("type") == "text"
            ]
            return "\n".join(partes).strip()
        return str(conteudo)
    except Exception as erro:
        return f"Ocorreu um erro ao processar sua solicitação: {erro}"
