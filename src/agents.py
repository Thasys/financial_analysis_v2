from crewai import Agent, LLM
from custom_tools.database_tools import DatabaseQueryTool


llm = LLM(
    model='gpt-4o-mini',
    temperature=0
)


class FinancialAgents:
    def sql_planner_agent(self) -> Agent:
        """Agente que traduz perguntas em consultas SQL."""
        return Agent(
            role="Planejador de Consultas SQL",
            goal=(
                "Com base na pergunta do usuário e no esquema do banco de dados, "
                "sua única tarefa é criar uma consulta SQL precisa e executável para "
                "extrair a informação solicitada. Sempre use os JOINs apropriados "
                "para conectar as tabelas fato e dimensão."
            ),
            backstory=(
                "Você é um especialista em SQL e em modelagem de dados (Star Schema). "
                "Sua força está em entender a semântica de uma pergunta de negócio "
                "e traduzi-la na consulta SQL mais eficiente e correta possível, "
                "utilizando o esquema do banco de dados como seu guia."
            ),
            llm=llm,
            tools=[DatabaseQueryTool()],
            verbose=True,
            allow_delegation=False,
        )

    def formatting_agent(self) -> Agent:
        """Agente que formata a resposta final para o usuário."""
        return Agent(
            role="Especialista em Comunicação de Dados",
            goal=(
                "Receber um resultado bruto de uma consulta de banco de dados e "
                "transformá-lo em uma resposta clara, perspicaz e amigável para o "
                "usuário final em português. A resposta deve ser útil e fácil de entender."
            ),
            backstory=(
                "Você é a ponte entre os dados técnicos e o entendimento humano. "
                "Sua especialidade é pegar dados brutos, como os retornados de uma "
                "consulta SQL, e tecer uma narrativa compreensível, formatando a "
                "informação da maneira mais clara e útil possível."
            ),
            llm=llm,
            verbose=True,
            allow_delegation=False,
        )
