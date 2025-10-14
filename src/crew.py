from crewai import Crew, Process, Task
from agents import FinancialAgents
from custom_tools.database_tools import get_database_schema


class FinancialAnalysisCrew:

    """
    Orquestra a equipe de agentes de IA para analisar perguntas financeiras.

    Esta classe monta e executa uma Crew com dois agentes sequenciais:
    1. sql_planner_agent: Traduz a pergunta do usuário em uma consulta SQL.
    2. formatting_agent: Formata o resultado da consulta em uma resposta amigável.
    """

    def __init__(self, user_question: str):
        self.user_question = user_question
        self.agents = FinancialAgents()
        self.db_schema = get_database_schema()

    def run(self) -> str:
        """Executa o fluxo de trabalho da crew."""
        planner = self.agents.sql_planner_agent()
        formatter = self.agents.formatting_agent()

        # --- Tarefas com f-strings para injeção de contexto ---

        # Tarefa 1: Gerar a consulta SQL
        planning_task = Task(
            # USANDO F-STRING AQUI
            description=f"""
            1. Analise a pergunta do usuário: '{self.user_question}'.
            2. Consulte o esquema do banco de dados abaixo para entender as tabelas e colunas disponíveis.
            3. Crie uma única e completa consulta SQL que responda à pergunta. A query deve ser otimizada para MySQL.
            4. Use a 'Database Query Tool' para executar a consulta que você criou.

            **ESQUEMA DO BANCO DE DADOS:**
            {self.db_schema}
            """,
            expected_output=(
                "O resultado bruto e direto da execução da consulta SQL, "
                "retornado pela 'Database Query Tool'."
            ),
            agent=planner
            # O dicionário 'inputs' não é mais necessário aqui
        )

        # Tarefa 2: Formatar a resposta
        formatting_task = Task(
            # USANDO F-STRING AQUI
            description=f"""
            1. Receba o resultado bruto da consulta SQL da tarefa anterior.
            2. A pergunta original do usuário era: '{self.user_question}'.
            3. Formate este resultado em uma resposta clara, concisa e amigável em português.
            """,
            expected_output=(
                "Uma resposta final em linguagem natural, bem formatada, "
                "que responda diretamente à pergunta do usuário."
            ),
            agent=formatter,
            context=[planning_task]
        )

        crew = Crew(
            agents=[planner, formatter],
            tasks=[planning_task, formatting_task],
            process=Process.sequential,
            verbose=True
        )

        result = crew.kickoff()
        return result
