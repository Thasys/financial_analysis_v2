import streamlit as st
from crew import FinancialAnalysisCrew


def run_app():
    """Função principal que executa a aplicação Streamlit."""

    # --- Configuração da Página ---
    st.set_page_config(
        page_title="Análise Financeira com IA",
        page_icon="🤖",
        layout="centered"
    )

    st.title("🤖 Análise Conversacional de Dados Financeiros")
    st.markdown("""
    Bem-vindo! Esta aplicação utiliza uma equipe de agentes de IA para responder
    perguntas sobre os dados de despesas financeiras. Faça sua pergunta em linguagem natural abaixo.
    """)

    # --- Gerenciamento do Histórico de Chat ---
    # Inicializa o histórico de mensagens se ele não existir
    if "messages" not in st.session_state:
        st.session_state.messages = []

    # Exibe as mensagens antigas do histórico a cada atualização da página
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # --- Lógica de Interação do Chat ---
    # Aguarda por uma nova entrada do usuário
    if prompt := st.chat_input("Qual sua pergunta sobre os dados? Ex: Qual o total pago para o campus de Aracaju?"):
        # Adiciona a mensagem do usuário ao histórico e a exibe na tela
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        # Exibe a mensagem do assistente (IA)
        with st.chat_message("assistant"):
            # Mostra um spinner enquanto a IA está "pensando"
            with st.spinner("A equipe de agentes está analisando sua pergunta..."):
                # Instancia e executa a Crew com a pergunta do usuário
                crew = FinancialAnalysisCrew(prompt)
                response = crew.run()
                st.markdown(response)

        # Adiciona a resposta da IA ao histórico
        st.session_state.messages.append(
            {"role": "assistant", "content": response})


if __name__ == "__main__":
    run_app()
