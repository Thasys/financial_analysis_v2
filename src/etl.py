import os
import pandas as pd
from sqlalchemy import create_engine
from dotenv import load_dotenv


def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    
    """
    Recebe um DataFrame bruto do CSV de despesas e realiza a limpeza.

    Ações de limpeza:
    - Renomeia colunas para um formato padronizado.
    - Converte a coluna 'mes_ano' para o tipo datetime.
    - Limpa e converte as colunas de valores monetários para o tipo numérico (float).

    Args:
        df: DataFrame do Pandas lido diretamente do arquivo CSV.

    Returns:
        DataFrame limpo e pronto para a etapa de transformação.
    """

    print("Iniciando limpeza dos dados...")

    # Renomeia as colunas para nomes amigáveis sem caracteres especiais
    df.columns = [
        'mes_ano', 'orgao_superior', 'orgao_entidade_vinculada',
        'unidade_gestora', 'valor_empenhado', 'valor_liquidado',
        'valor_pago', 'valor_restos_a_pagar_pagos'
    ]

    # Converte 'mes_ano' para datetime, tratando erros
    df['mes_ano'] = pd.to_datetime(
        df['mes_ano'], format='%m/%Y', errors='coerce')

    # Lista de colunas de valores para limpeza
    value_columns = [
        'valor_empenhado', 'valor_liquidado',
        'valor_pago', 'valor_restos_a_pagar_pagos'
    ]

    # Limpa e converte colunas de valores para formato numérico
    for col in value_columns:
        df[col] = df[col].astype(str).str.replace(
            '.', '', regex=False).str.replace(',', '.', regex=False)
        df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0)

    print("Limpeza dos dados concluída.")
    return df


def main():
    """Função principal que orquestra todo o processo de ETL."""

    # --- 1. CONFIGURAÇÃO E CONEXÃO ---
    print("Iniciando processo de ETL.")
    load_dotenv()

    db_user = os.getenv("DB_USER")
    db_password = os.getenv("DB_PASSWORD")
    db_host = os.getenv("DB_HOST")
    db_name = os.getenv("DB_NAME")

    # String de conexão específica para MySQL com o driver mysql-connector-python
    DATABASE_URL = f"mysql+mysqlconnector://{db_user}:{db_password}@{db_host}/{db_name}"
    engine = create_engine(DATABASE_URL)

    # --- 2. EXTRACT (EXTRAÇÃO) ---
    csv_path = os.path.join('data', 'despesasPorOrgao.csv')
    print(f"Lendo dados de '{csv_path}'...")
    df = pd.read_csv(csv_path, sep=';', encoding='utf-8-sig')

    # Remove a última coluna se ela for completamente nula (problema comum em alguns CSVs)
    if df.iloc[:, -1].isnull().all():
        df = df.iloc[:, :-1]

    # --- 3. TRANSFORM (LIMPEZA) ---
    df_cleaned = clean_data(df)

    # --- 4. TRANSFORM & LOAD - DIMENSÕES ---
    print("Preparando e carregando tabelas de dimensão...")

    # Dimensão Órgão
    df_orgao = df_cleaned[['orgao_superior', 'orgao_entidade_vinculada']
                          ].drop_duplicates().reset_index(drop=True)
    # CORREÇÃO: Renomeia as colunas para corresponder ao esquema do AI
    df_orgao = df_orgao.rename(columns={
        'orgao_superior': 'nome_orgao_superior',
        'orgao_entidade_vinculada': 'nome_entidade_vinculada'
    })
    df_orgao.to_sql('dim_orgao', con=engine, if_exists='replace',
                    index=True, index_label='id')

    # Dimensão Unidade Gestora
    df_unidade = df_cleaned[['unidade_gestora']
                            ].drop_duplicates().reset_index(drop=True)
    # CORREÇÃO: Renomeia a coluna para corresponder ao esquema do AI
    df_unidade = df_unidade.rename(columns={'unidade_gestora': 'nome_unidade_gestora'})
    df_unidade.to_sql('dim_unidade_gestora', con=engine,
                      if_exists='replace', index=True, index_label='id')

    # Dimensão Tempo
    df_tempo = df_cleaned[['mes_ano']].drop_duplicates().reset_index(drop=True)
    df_tempo = df_tempo.rename(columns={'mes_ano': 'data_completa'})
    df_tempo['mes'] = df_tempo['data_completa'].dt.month
    df_tempo['ano'] = df_tempo['data_completa'].dt.year
    df_tempo.to_sql('dim_tempo', con=engine, if_exists='replace',
                    index=True, index_label='id')

    print("Tabelas de dimensão carregadas com sucesso.")

    # --- 5. TRANSFORM - MAPEAMENTO DE IDs PARA A TABELA FATO ---
    print("Mapeando chaves estrangeiras para a tabela de fatos...")

    # Lê as dimensões de volta do banco para obter os IDs gerados
    orgao_map = pd.read_sql('dim_orgao', engine)
    unidade_map = pd.read_sql('dim_unidade_gestora', engine)
    tempo_map = pd.read_sql('dim_tempo', engine)

    # Junta o DataFrame principal com os mapas de dimensão para obter os IDs
    # CORREÇÃO: Usa left_on e right_on para juntar com as colunas renomeadas
    df_merged = df_cleaned.merge(
        orgao_map,
        left_on=['orgao_superior', 'orgao_entidade_vinculada'],
        right_on=['nome_orgao_superior', 'nome_entidade_vinculada'],
        suffixes=('', '_orgao')
    )
    df_merged = df_merged.merge(
        unidade_map,
        left_on='unidade_gestora',
        right_on='nome_unidade_gestora',
        suffixes=('', '_unidade')
    )
    df_merged = df_merged.merge(
        tempo_map, left_on='mes_ano', right_on='data_completa', suffixes=('', '_tempo'))

    # Renomeia as colunas de ID para o padrão
    df_merged = df_merged.rename(columns={
                                 'id': 'orgao_id', 'id_unidade': 'unidade_gestora_id', 'id_tempo': 'tempo_id'})

    # --- 6. LOAD - TABELA FATO ---
    print("Preparando e carregando a tabela de fatos...")

    # Seleciona apenas as colunas necessárias para a tabela de fatos
    cols_fato = [
        'orgao_id', 'unidade_gestora_id', 'tempo_id',
        'valor_empenhado', 'valor_liquidado', 'valor_pago', 'valor_restos_a_pagar_pagos'
    ]
    df_fato = df_merged[cols_fato]

    # Carrega os dados na tabela fato_despesas
    df_fato.to_sql('fato_despesas', con=engine,
                   if_exists='replace', index=True, index_label='id')

    print("Tabela de fatos carregada com sucesso.")
    print("\nPROCESSO DE ETL CONCLUÍDO!")


if __name__ == "__main__":
    main()