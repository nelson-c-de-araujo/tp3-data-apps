# Assistente de Avaliações de Perfumes Árabes (Agente ReAct com LangChain)

Projeto desenvolvido para aplicar conceitos de **Agentes Inteligentes** utilizando o framework **LangChain**, o modelo **Google Gemini** (`gemini-3.5-flash-lite` com redundância para `gemini-3.8-flash`), raciocínio **ReAct**, **ferramentas externas** e **memória conversacional**.

---

## 1. Descrição do Problema e da Solução

### Problema
Ao testar e avaliar uma coleção de perfumes árabes, o usuário registra diversas informações em uma planilha (`perfumes.csv`), incluindo:
- **Notas numéricas (0 a 10)** para cada etapa de evolução do perfume: *Topo* (0–15 min), *Coração* (~30 min), *Fundo* (4h+), além da *Nota geral* e *Nota ponderada*.
- **Notas olfativas** percebidas em cada etapa (ex.: *Cardamomo*, *Bergamota*, *Patchouli*, *Baunilha*).
- **Observações pessoais** e indicação de recompra (*Repetiria?*).

Consultar cruzamentos específicos (como "quais perfumes têm Cardamomo e qual teve a melhor nota?") ou calcular estatísticas rápidas manualmente em planilhas exige filtros repetitivos e fórmulas manuais.

### Solução
Foi desenvolvido um **agente inteligente conversacional** com interface web em **Streamlit**. O agente interpreta perguntas em linguagem natural, decide qual ferramenta utilizar através do padrão **ReAct** (Raciocínio -> Ação -> Observação), consulta os dados reais do CSV e mantém o histórico da conversa para responder perguntas de acompanhamento.

---

## 2. Estrutura do Projeto

- `perfumes.csv`: Base de dados com as 100 avaliações de perfumes árabes.
- `tools.py`: Definição das ferramentas externas (`consultar_perfumes` e `calcular_estatisticas_perfumes`) com tratamento de números decimais no padrão brasileiro (vírgula para ponto).
- `agent.py`: Configuração do LLM (Gemini 3.5 Flash Lite + fallback para Gemini 3.8 Flash), integração das ferramentas, padrão ReAct (`create_react_agent`) e memória conversacional (`MemorySaver`).
- `app.py`: Interface de usuário em Streamlit com chat interativo e visualização rápida da tabela na barra lateral.
- `requirements.txt`: Lista de dependências do projeto.
- `.env.example`: Modelo para configuração da chave de API (`GOOGLE_API_KEY`).

---

## 3. Casos de Uso Testados e Resultados Observados

Foi adicionado um print com a utilização da ferramenta via streamlit.

---

## 4. Instruções para Execução

1. **Clone o repositório** e acesse a pasta do projeto.
2. **Crie e ative o ambiente virtual:**
   ```bash
   python -m venv venv
   # No Windows:
   .\venv\Scripts\activate
   ```
3. **Instale as dependências:**
   ```bash
   pip install -r requirements.txt
   ```
4. **Configure a chave de API:**
   - Crie um arquivo `.env` na raiz do projeto (baseado no `.env.example`) e adicione sua chave do Google AI Studio:
     ```env
     GOOGLE_API_KEY=sua_chave_api_aqui
     ```
5. **Execute a interface Streamlit:**
   ```bash
   streamlit run app.py
   ```

---

## 5. Reflexão: Agente vs. Abordagem Manual

Sem o uso de um agente inteligente, o usuário precisaria abrir o arquivo CSV em um editor de planilhas ou escrever scripts em Python/Pandas a cada nova dúvida: aplicar filtros textuais para buscar notas olfativas específicas, tratar manualmente a conversão de vírgulas para pontos decimais e escrever fórmulas separadas para média, mediana e desvio padrão.

Com o agente ReAct e a memória conversacional, todo esse processo é feito em **linguagem natural** em poucos segundos, permitindo fazer perguntas encadeadas (como filtrar por um ingrediente e, em seguida, comparar apenas os resultados filtrados) sem precisar reescrever código ou refazer filtros manuais.
