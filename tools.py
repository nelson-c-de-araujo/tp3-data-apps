import pandas as pd
from langchain_core.tools import tool

# Caminho padrão do arquivo de avaliações de perfumes
CAMINHO_CSV = "perfumes.csv"


def carregar_dados() -> pd.DataFrame:
    """
    Carrega o arquivo CSV de perfumes e converte as colunas numéricas
    que usam vírgula decimal (ex: '6,5') para float.
    """
    df = pd.read_csv(CAMINHO_CSV)

    colunas_numericas = [
        "Topo (0–10)",
        "Coração (0–10)",
        "Fundo (0–10)",
        "Nota geral (0–10)",
        "Nota ponderada",
    ]

    for col in colunas_numericas:
        if col in df.columns:
            df[col] = (
                df[col]
                .astype(str)
                .str.replace(",", ".", regex=False)
                .astype(float)
            )

    return df


@tool
def consultar_perfumes(termo_busca: str = "") -> str:
    """
    Consulta a base de avaliações de perfumes árabes (perfumes.csv).
    Use esta ferramenta para buscar informações sobre um perfume específico,
    uma casa (marca), uma nota olfativa (ex: Cardamomo, Bergamota, Patchouli)
    ou listar todos os perfumes se o termo_busca for vazio.
    """
    try:
        df = carregar_dados()

        if not termo_busca.strip():
            # Retorna um resumo de todos os perfumes
            colunas_resumo = [
                "ID",
                "Perfume",
                "Casa",
                "Nota geral (0–10)",
                "Nota ponderada",
                "Repetiria?",
            ]
            return df[colunas_resumo].to_string(index=False)

        # Busca case-insensitive em todas as colunas de texto
        termo = termo_busca.strip().lower()
        mascara = df.apply(
            lambda linha: linha.astype(str).str.lower().str.contains(termo).any(),
            axis=1,
        )
        resultados = df[mascara]

        if resultados.empty:
            return f"Nenhum perfume encontrado para o termo: '{termo_busca}'."

        return resultados.to_string(index=False)

    except Exception as erro:
        return f"Erro ao consultar os dados dos perfumes: {erro}"


@tool
def calcular_estatisticas_perfumes(coluna: str = "Nota geral (0–10)") -> str:
    """
    Calcula estatísticas descritivas (média, mediana, mínimo, máximo e desvio padrão)
    para uma das colunas numéricas de avaliação dos perfumes.
    Opções válidas de coluna: 'Topo (0–10)', 'Coração (0–10)', 'Fundo (0–10)',
    'Nota geral (0–10)' ou 'Nota ponderada'.
    """
    try:
        df = carregar_dados()

        # Mapeamento simples para aceitar nomes parecidos sem erro
        mapa_colunas = {
            "topo": "Topo (0–10)",
            "coração": "Coração (0–10)",
            "coracao": "Coração (0–10)",
            "fundo": "Fundo (0–10)",
            "geral": "Nota geral (0–10)",
            "nota geral": "Nota geral (0–10)",
            "ponderada": "Nota ponderada",
            "nota ponderada": "Nota ponderada",
        }

        col_limpa = coluna.strip()
        if col_limpa not in df.columns:
            col_limpa = mapa_colunas.get(col_limpa.lower(), col_limpa)

        if col_limpa not in df.columns:
            return (
                f"Coluna '{coluna}' não encontrada. "
                "Use: 'Topo (0–10)', 'Coração (0–10)', 'Fundo (0–10)', "
                "'Nota geral (0–10)' ou 'Nota ponderada'."
            )

        serie = df[col_limpa]
        media = serie.mean()
        mediana = serie.median()
        minimo = serie.min()
        maximo = serie.max()
        desvio = serie.std()

        perfume_max = df.loc[serie.idxmax(), "Perfume"]
        perfume_min = df.loc[serie.idxmin(), "Perfume"]

        return (
            f"Estatísticas para '{col_limpa}':\n"
            f"- Média: {media:.2f}\n"
            f"- Mediana: {mediana:.2f}\n"
            f"- Mínimo: {minimo:.2f} ({perfume_min})\n"
            f"- Máximo: {maximo:.2f} ({perfume_max})\n"
            f"- Desvio Padrão: {desvio:.2f}"
        )

    except Exception as erro:
        return f"Erro ao calcular estatísticas: {erro}"
