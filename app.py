import streamlit as st
from agent import conversar_com_agente, criar_agente
from tools import carregar_dados

st.set_page_config(
    page_title="Assistente de Perfumes Árabes",
    page_icon="🧴",
    layout="centered",
)

st.title("🧴 Assistente de Avaliações de Perfumes")
st.caption(
    "Agente inteligente com LangChain + Gemini (ReAct + Memória Conversacional)"
)

# Barra lateral com visualização rápida dos dados
with st.sidebar:
    st.header("Base de Dados")
    try:
        df = carregar_dados()
        st.write(f"Total de perfumes avaliados: **{len(df)}**")
        st.dataframe(
            df[["ID", "Perfume", "Nota geral (0–10)", "Repetiria?"]],
            use_container_width=True,
            hide_index=True,
        )
    except Exception as erro:
        st.error(f"Erro ao carregar perfumes.csv: {erro}")

    if st.button("Limpar conversa"):
        st.session_state.mensagens = []
        st.session_state.thread_id = f"sessao_{len(st.session_state.get('mensagens', [])) + 1}"
        st.rerun()

# Inicializa o agente e o histórico na sessão do Streamlit
if "agente" not in st.session_state:
    try:
        st.session_state.agente = criar_agente()
    except Exception as erro:
        st.error(f"Erro ao inicializar o agente: {erro}")
        st.stop()

if "mensagens" not in st.session_state:
    st.session_state.mensagens = []

if "thread_id" not in st.session_state:
    st.session_state.thread_id = "sessao_principal"

# Exibe o histórico de mensagens na tela
for msg in st.session_state.mensagens:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# Campo de entrada para o usuário
if prompt := st.chat_input("Pergunte sobre seus perfumes, notas ou estatísticas..."):
    # Mostra a mensagem do usuário
    st.session_state.mensagens.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # Gera e mostra a resposta do agente
    with st.chat_message("assistant"):
        with st.spinner("Analisando avaliações..."):
            resposta = conversar_com_agente(
                st.session_state.agente,
                prompt,
                thread_id=st.session_state.thread_id,
            )
            st.markdown(resposta)

    st.session_state.mensagens.append({"role": "assistant", "content": resposta})
