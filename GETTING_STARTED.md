# 🚀 Getting Started - Sentinel-AI

## Bem-vindo!

Este guia vai te guiar pelos primeiros passos para rodar o Sentinel-AI localmente e começar a desenvolver.

## 📋 Pré-requisitos

### Obrigatório
- **Python 3.11+** - [Download](https://www.python.org/downloads/)
- **Docker 24+** - [Download](https://www.docker.com/get-started)
- **Docker Compose 2.20+** - Geralmente vem com Docker Desktop
- **Git** - [Download](https://git-scm.com/downloads)

### Recomendado (para desenvolvimento)
- **Claude Code** - Para desenvolvimento assistido por IA
- **Windsurf** - IDE colaborativa com IA
- **Warp Terminal** - Terminal com AI commands
- **VS Code** / **PyCharm** - IDEs com suporte Python

### API Keys Necessárias
- **Anthropic API Key** - [Obter aqui](https://console.anthropic.com/)
- **Cohere API Key** (opcional para reranking) - [Obter aqui](https://cohere.com/)
- **LangSmith API Key** (opcional para traces) - [Obter aqui](https://smith.langchain.com/)

## 🏃‍♂️ Quick Start (5 minutos)

### 1. Clone o Repositório

```bash
git clone https://github.com/[seu-usuario]/sentinel-ai.git
cd sentinel-ai
```

### 2. Configure Variáveis de Ambiente

```bash
# Copie o template
cp .env.example .env

# Edite o .env e adicione suas API keys
nano .env  # ou use seu editor favorito
```

**Mínimo necessário no .env**:
```bash
ANTHROPIC_API_KEY=sk-ant-your-key-here
POSTGRES_PASSWORD=change_me_in_production
SECRET_KEY=your-secret-key-change-in-production
```

### 3. Inicie os Serviços

```bash
# Inicie todos os serviços em background
docker-compose up -d

# Verifique o status
docker-compose ps

# Deve ver:
# - sentinel-api (healthy)
# - sentinel-postgres (healthy)
# - sentinel-weaviate (healthy)
# - sentinel-prometheus
# - sentinel-grafana
```

### 4. Execute as Migrações do Banco

```bash
# Aguarde uns 10 segundos para o Postgres inicializar
sleep 10

# Execute as migrações
docker-compose exec api alembic upgrade head
```

### 5. Verifique se está Funcionando

```bash
# Health check
curl http://localhost:8000/health

# Deve retornar:
# {
#   "status": "healthy",
#   "app_name": "sentinel-ai",
#   "version": "0.1.0",
#   "environment": "development"
# }
```

### 6. Acesse a Documentação da API

Abra no seu browser:
- **API Docs (Swagger)**: http://localhost:8000/docs
- **API Docs (ReDoc)**: http://localhost:8000/redoc
- **Grafana Dashboard**: http://localhost:3001 (admin/admin)
- **Prometheus**: http://localhost:9090

## 🧪 Testando o Sistema

### Teste 1: Upload de Documento via API

```bash
# Crie um documento de teste
cat > test_invoice.txt << 'EOF'
INVOICE #INV-2024-001
Date: 2024-02-15
Company: Tech Solutions Inc.
Amount: R$ 15,000.00

Services provided:
- Software development: R$ 10,000.00
- Consulting: R$ 5,000.00

Payment terms: Net 30 days
EOF

# Upload via API (no browser em http://localhost:8000/docs)
# Ou via curl:
curl -X POST http://localhost:8000/api/v1/documents/upload \
  -H "Content-Type: multipart/form-data" \
  -F "file=@test_invoice.txt" \
  -F "document_type=invoice"
```

### Teste 2: Rodar Agente Localmente

```bash
# Entre no container
docker-compose exec api bash

# Rode o exemplo do Triage Agent
python -m src.agents.triage_agent
```

### Teste 3: Rodar Testes

```bash
# Testes unitários
docker-compose exec api pytest tests/unit/ -v

# Testes de integração
docker-compose exec api pytest tests/integration/ -v

# Testes de evals (comportamento de LLM)
docker-compose exec api pytest tests/evals/ -v

# Todos os testes com coverage
docker-compose exec api pytest tests/ -v --cov --cov-report=html
```

## 💻 Setup de Desenvolvimento Local

### Opção 1: Ambiente Virtual Python

```bash
# Crie ambiente virtual
python -m venv venv

# Ative
source venv/bin/activate  # Linux/Mac
# ou
.\venv\Scripts\activate  # Windows

# Instale dependências de desenvolvimento
pip install -e ".[dev]"

# Configure pre-commit hooks
pre-commit install

# Inicie o servidor de desenvolvimento
uvicorn src.api.main:app --reload --port 8000
```

### Opção 2: VS Code DevContainer

```bash
# Abra o projeto no VS Code
code .

# Pressione F1 e selecione:
# "Dev Containers: Reopen in Container"

# Aguarde o container buildar
# Pronto! Ambiente completo configurado
```

### Opção 3: Claude Code

```bash
# Inicie Claude Code no diretório
claude-code

# Comandos úteis:
> @sentinel-docs Como funciona o TriageAgent?
> @sentinel-database Quantos documentos foram processados?
> @aios-core add agent FraudDetectionAgent
```

## 📚 Próximos Passos

### 1. Entenda a Arquitetura
Leia a documentação de arquitetura:
- [Visão Geral](docs/architecture/OVERVIEW.md)
- [Agentes em Detalhe](docs/architecture/AGENTS.md)
- [RAG Pipeline](docs/architecture/RAG.md)

### 2. Explore o Código
Arquivos principais para começar:
- `src/agents/base_agent.py` - Classe base de todos os agentes
- `src/agents/triage_agent.py` - Exemplo completo de agente
- `src/api/main.py` - API FastAPI
- `src/core/config.py` - Configurações

### 3. Desenvolva sua Primeira Feature

```bash
# Exemplo: Adicionar novo tipo de documento

# 1. Crie uma branch
git checkout -b feature/add-contract-support

# 2. Adicione lógica no TriageAgent
# Edite: src/agents/triage_agent.py

# 3. Adicione testes
# Crie: tests/unit/test_contract_classification.py

# 4. Rode os testes
pytest tests/ -v

# 5. Commite e crie PR
git add .
git commit -m "feat: add contract document support"
git push origin feature/add-contract-support
```

### 4. Integre com AIOS-Core

Leia o guia de integração:
- [AIOS Integration](docs/guides/AIOS_INTEGRATION.md)

### 5. Prepare para Deploy

Quando estiver pronto para deploy:
- [Deployment Guide](docs/guides/DEPLOYMENT.md)

## 🔧 Comandos Úteis

### Docker Compose

```bash
# Ver logs de um serviço
docker-compose logs -f api

# Restart de um serviço
docker-compose restart api

# Stop de todos os serviços
docker-compose down

# Stop e remove volumes (limpa banco)
docker-compose down -v

# Rebuild de imagens
docker-compose up -d --build

# Ver uso de recursos
docker-compose top
```

### Development

```bash
# Formatar código
black src/ tests/

# Ordenar imports
isort src/ tests/

# Type checking
mypy src/

# Linting
ruff check src/

# Executar todos os formatters
pre-commit run --all-files
```

### Database

```bash
# Criar nova migration
docker-compose exec api alembic revision --autogenerate -m "add new table"

# Aplicar migrations
docker-compose exec api alembic upgrade head

# Rollback última migration
docker-compose exec api alembic downgrade -1

# Ver histórico de migrations
docker-compose exec api alembic history

# Conectar ao PostgreSQL
docker-compose exec postgres psql -U sentinel_user -d sentinel_ai
```

## 🐛 Troubleshooting

### Problema: "Port already in use"

```bash
# Descubra o processo usando a porta
lsof -i :8000  # Mac/Linux
netstat -ano | findstr :8000  # Windows

# Mate o processo ou mude a porta no docker-compose.yml
```

### Problema: "Database connection failed"

```bash
# Verifique se Postgres está rodando
docker-compose ps postgres

# Veja logs do Postgres
docker-compose logs postgres

# Recrie o container
docker-compose down postgres
docker-compose up -d postgres
```

### Problema: "ANTHROPIC_API_KEY not found"

```bash
# Verifique se o .env existe
ls -la .env

# Verifique se a variável está definida
cat .env | grep ANTHROPIC_API_KEY

# Reinicie os serviços após editar .env
docker-compose restart api
```

### Problema: Testes falhando

```bash
# Limpe o ambiente
docker-compose down -v
docker-compose up -d

# Aguarde serviços iniciarem
sleep 10

# Rode migrations
docker-compose exec api alembic upgrade head

# Rode testes novamente
docker-compose exec api pytest tests/ -v
```

## 📞 Precisa de Ajuda?

- **Documentação**: Veja `docs/`
- **Issues**: [GitHub Issues](https://github.com/[seu-usuario]/sentinel-ai/issues)
- **Discord**: [Link do Discord]
- **Email**: [seu-email]

## 🎓 Recursos de Aprendizado

### Documentação Oficial
- [FastAPI](https://fastapi.tiangolo.com/)
- [LangChain](https://python.langchain.com/)
- [LangGraph](https://langchain-ai.github.io/langgraph/)
- [Anthropic Claude](https://docs.anthropic.com/)
- [Weaviate](https://weaviate.io/developers/weaviate)

### Tutoriais Recomendados
- [LangGraph Crash Course](https://langchain-ai.github.io/langgraph/tutorials/)
- [RAG from Scratch](https://github.com/langchain-ai/rag-from-scratch)
- [FastAPI Best Practices](https://github.com/zhanymkanov/fastapi-best-practices)

### Artigos Técnicos
- [Building Production-Ready LLM Applications](https://www.anthropic.com/research)
- [RAG Best Practices](https://www.pinecone.io/learn/retrieval-augmented-generation/)
- [LangSmith Observability Guide](https://docs.smith.langchain.com/)

---

**Pronto para começar!** 🚀

Se encontrar algum problema, não hesite em abrir uma issue ou entrar em contato.

**Boa codificação!** 👨‍💻👩‍💻
