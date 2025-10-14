# 🤖 Análise Financeira Conversacional com IA (v2)

Este projeto implementa um sistema de IA conversacional para análise de dados financeiros. Utilizando uma arquitetura robusta de Planejamento-Execução com CrewAI, a aplicação permite que usuários façam perguntas em linguagem natural sobre dados de despesas e recebam respostas precisas, geradas a partir de consultas a um banco de dados MySQL.

### ✨ Principais Características

*   **Interface Conversacional:** Interaja com seus dados através de um chat amigável construído com Streamlit.
*   **Arquitetura Robusta:** Separação clara de responsabilidades entre a IA (planejamento) e o código (execução), garantindo precisão e confiabilidade.
*   **Processamento de Dados com ETL:** Um script de ETL transforma os dados brutos de um CSV em um modelo Star Schema otimizado para análise em um banco de dados MySQL.
*   **Containerizado com Docker:** A aplicação e o banco de dados são gerenciados com Docker e Docker Compose, garantindo um ambiente de execução consistente e uma configuração "clone and run".

### 🛠️ Tecnologias Utilizadas

| Categoria             | Ferramenta Principal                               |
| --------------------- | -------------------------------------------------- |
| **IA & Agentes**      | `crewai`                                           |
| **Interface Web**     | `Streamlit`                                        |
| **Banco de Dados**    | `MySQL`                                            |
| **ETL & Dados**       | `Pandas` & `SQLAlchemy`                            |
| **Modelo de Linguagem**| **API da OpenAI** (`gpt-4o-mini`)                  |
| **Containerização**   | `Docker` & `Docker Compose`                        |

### 🚀 Como Executar (Com Docker)

Siga estas instruções para configurar e executar o projeto em sua máquina local.

#### Pré-requisitos
*   [Git](https://git-scm.com/)
*   [Docker](https://www.docker.com/products/docker-desktop/)
*   [Docker Compose](https://docs.docker.com/compose/install/) (geralmente já vem com o Docker Desktop)

#### 1. Clone o Repositório
```bash
git clone https://github.com/Tharsys/financial_analysis_v2.git
cd financial_analysis_v2
```

#### 2. Configure as Variáveis de Ambiente
Crie um arquivo chamado `.env` na raiz do projeto. Você pode copiar o modelo `.env.example` e preencher com seus valores.
```bash
cp .env.example .env```
**Edite o arquivo `.env` e adicione sua senha do banco de dados e sua chave da API da OpenAI.**

**Importante:** O `DB_HOST` deve ser `db`, que é o nome do serviço do banco de dados definido no `docker-compose.yml`.

#### 3. Construa e Execute os Containers
Este comando irá construir a imagem da aplicação, baixar a imagem do MySQL e iniciar os dois containers em segundo plano.
```bash
docker-compose up --build -d
```
Aguarde alguns instantes para que o banco de dados seja inicializado.

#### 4. Execute o Processo de ETL
Com os containers em execução, precisamos popular o banco de dados. Execute o seguinte comando para rodar o script `etl.py` dentro do container da aplicação:
```bash
docker-compose exec app python -m src.etl
```
Você verá as mensagens de progresso do ETL no seu terminal.

#### 5. Acesse a Aplicação
Abra seu navegador e acesse o endereço:
[http://localhost:8501](http://localhost:8501)

Pronto! Agora você pode conversar com seus dados.