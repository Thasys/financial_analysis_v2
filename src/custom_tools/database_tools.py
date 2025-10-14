import os
import pymysql
from dotenv import load_dotenv
from crewai.tools.base_tool import BaseTool


class DatabaseQueryTool(BaseTool):
    name: str = "Database Query Tool"
    description: str = (
        "Executa uma consulta SQL em um banco de dados MySQL e retorna o resultado. "
        "Use esta ferramenta para responder a qualquer pergunta sobre dados financeiros, "
        "despesas, valores pagos, órgãos, unidades gestoras, etc."
    )

    def _get_db_connection(self):
        """Estabelece e retorna uma conexão com o banco de dados MySQL."""
        load_dotenv()
        connection = pymysql.connect(
            host=os.getenv("DB_HOST"),
            user=os.getenv("DB_USER"),
            password=os.getenv("DB_PASSWORD"),
            database=os.getenv("DB_NAME"),
            cursorclass=pymysql.cursors.DictCursor
        )
        return connection

    def _run(self, sql_query: str) -> str:
        """Executa a consulta SQL e retorna o resultado como uma string formatada."""
        connection = self._get_db_connection()
        try:
            with connection.cursor() as cursor:
                cursor.execute(sql_query)
                result = cursor.fetchall()
                if not result:
                    return "A consulta não retornou resultados."
                return "\n".join(str(row) for row in result)
        except Exception as e:
            return f"Erro ao executar a consulta: {e}"
        finally:
            connection.close()


def get_database_schema() -> str:
    """Obtém o esquema do banco de dados e as descrições das colunas."""
    # Esta função auxiliar não precisa de alterações.
    schema = """
    **Tabela: fato_despesas**
    - id (INTEGER): Identificador único da transação.
    - orgao_id (INTEGER): Chave para a tabela dim_orgao.
    - unidade_gestora_id (INTEGER): Chave para a tabela dim_unidade_gestora.
    - tempo_id (INTEGER): Chave para a tabela dim_tempo.
    - valor_empenhado (REAL): Valor que o governo se comprometeu a pagar.
    - valor_liquidado (REAL): Valor verificado e confirmado como devido.
    - valor_pago (REAL): Valor efetivamente pago ao credor.
    - valor_restos_a_pagar_pagos (REAL): Pagamento de despesas de anos anteriores.

    **Tabela: dim_orgao**
    - id (INTEGER): Identificador único do órgão.
    - nome_orgao_superior (TEXT): Nome da entidade governamental de nível mais alto (ex: 'Ministério da Educação').
    - nome_entidade_vinculada (TEXT): Nome da entidade específica ligada ao órgão superior (ex: 'Instituto Federal de Sergipe').

    **Tabela: dim_unidade_gestora**
    - id (INTEGER): Identificador único da unidade gestora.
    - nome_unidade_gestora (TEXT): O nome da unidade responsável pela despesa (ex: 'INSTIT FED. DE SERGIPE/CAMPUS TOBIAS BARRETO').

    **Tabela: dim_tempo**
    - id (INTEGER): Identificador único do registro de tempo.
    - data_completa (DATE): Data da transação (primeiro dia do mês, ex: '2025-04-01').
    - mes (INTEGER): O número do mês (ex: 4).
    - ano (INTEGER): O ano da transação (ex: 2025).
    """
    return schema
