# Integração com AIOS-Core

## 🎯 Objetivo

Este projeto foi projetado para ser gerenciado e desenvolvido pelo **aios-core**, um framework de desenvolvimento auto-modificável alimentado por IA que implementa desenvolvimento ágil dirigido por agentes.

## 🚀 Como Usar o AIOS-Core para Este Projeto

### 1. Inicialização

```bash
# Clone o aios-core
git clone https://github.com/jacquesbelmont/aios-core.git

# Configure o aios-core para gerenciar este projeto
cd aios-core
python setup.py --project-path=../sentinel-ai
```

### 2. Comandos Principais

#### Desenvolvimento de Features

```bash
# Adicionar novo agente
aios-core add-agent \
  --name="fraud_detection_agent" \
  --description="Detecta fraudes em documentos financeiros" \
  --dependencies="extraction_agent,validation_agent"

# Adicionar endpoint na API
aios-core add-endpoint \
  --path="/api/v1/fraud/check" \
  --method="POST" \
  --handler="fraud_detection_handler" \
  --auth-required=true
```

#### Testes e Qualidade

```bash
# Rodar todos os testes
aios-core test --all

# Rodar apenas evals
aios-core test --evals

# Gerar coverage report
aios-core test --coverage --min-coverage=80
```

#### Deploy e CI/CD

```bash
# Deploy para staging
aios-core deploy --env=staging

# Deploy para produção
aios-core deploy --env=production --approval-required=true

# Rollback
aios-core rollback --to-version=v0.1.0
```

### 3. Workflows com Claude Code

O aios-core integra perfeitamente com **Claude Code** para desenvolvimento assistido por IA:

#### Exemplo: Adicionar Nova Funcionalidade

```bash
# Inicie o Claude Code no diretório do projeto
cd sentinel-ai
claude-code

# Dentro do Claude Code, use o aios-core via MCP
> @aios-core create feature "Adicionar suporte para documentos em espanhol"

# O Claude Code irá:
# 1. Analisar o código existente
# 2. Identificar onde adicionar a funcionalidade
# 3. Criar os testes necessários
# 4. Implementar a feature
# 5. Rodar os testes
# 6. Criar PR automaticamente
```

#### Exemplo: Debugging Assistido

```bash
# No Claude Code
> @aios-core debug "TriageAgent está classificando contratos como invoices"

# O Claude Code irá:
# 1. Analisar logs e traces do LangSmith
# 2. Examinar o prompt do agente
# 3. Sugerir correções no system prompt
# 4. Criar teste de regressão
# 5. Validar a correção
```

### 4. MCP Server Integration

O projeto já está configurado para funcionar com Model Context Protocol (MCP):

```json
// .claude/mcp-config.json
{
  "mcpServers": {
    "sentinel-database": {
      "command": "python",
      "args": ["-m", "src.mcp.database_server"],
      "env": {
        "DATABASE_URL": "${DATABASE_URL}"
      }
    },
    "sentinel-docs": {
      "command": "python",
      "args": ["-m", "src.mcp.docs_server"],
      "env": {
        "DOCS_PATH": "${PWD}/docs"
      }
    }
  }
}
```

**Uso no Claude Code**:

```bash
# Consultar documentação diretamente
> @sentinel-docs Como funciona o TriageAgent?

# Consultar dados do banco
> @sentinel-database Quantos documentos foram processados hoje?

# Buscar código relevante
> @sentinel-code Mostre todos os agentes que usam Weaviate
```

### 5. Windsurf Integration

O projeto também funciona perfeitamente com **Windsurf**, a IDE de IA colaborativa:

#### Setup no Windsurf

```bash
# 1. Abra o projeto no Windsurf
windsurf sentinel-ai/

# 2. Configure o aios-core como copilot
# Settings > Extensions > Install "AIOS-Core Copilot"

# 3. Configure MCP servers
# Settings > MCP > Import from .claude/mcp-config.json
```

#### Workflows no Windsurf

**Desenvolvimento de Feature**:
```
1. Ctrl+K (Chat with AI)
2. "Adicionar agente de detecção de fraude que analisa padrões anômalos em faturas"
3. Windsurf + AIOS-Core irão:
   - Criar o arquivo src/agents/fraud_detection_agent.py
   - Adicionar testes em tests/unit/test_fraud_detection.py
   - Adicionar evals em tests/evals/test_fraud_evals.py
   - Atualizar docs/architecture/AGENTS.md
   - Atualizar o grafo do LangGraph
```

**Code Review Assistido**:
```
1. Selecionar código
2. Right-click > "AIOS Review"
3. Recebe feedback sobre:
   - Type safety
   - Error handling
   - Observability
   - Cost optimization
   - Best practices
```

### 6. Warp Terminal Integration

Use **Warp** para comandos de terminal com AI:

```bash
# Warp natural language commands
> #ai "mostrar logs dos últimos 10 documentos processados"
> #ai "qual é a latência média do extraction agent nas últimas 24h?"
> #ai "criar migration para adicionar campo 'fraud_score' na tabela documents"
```

### 7. LangGraph Cloud Integration

O aios-core pode deployar automaticamente para LangGraph Cloud:

```bash
# Deploy como LangGraph API
aios-core deploy --target=langgraph-cloud

# Isso cria:
# - Endpoint gerenciado: https://sentinel-ai.langgraph.dev
# - Monitoring dashboard automático
# - Scaling automático
# - Versioning de grafos
```

**Acesso via API**:
```python
from langgraph_sdk import get_client

client = get_client(url="https://sentinel-ai.langgraph.dev")

# Rodar processamento
thread = await client.threads.create()
run = await client.runs.create(
    thread_id=thread["thread_id"],
    assistant_id="sentinel-ai",
    input={"document_text": "..."}
)

# Monitorar progresso
while run["status"] != "completed":
    run = await client.runs.get(thread_id, run["run_id"])
    await asyncio.sleep(1)

result = await client.runs.get_result(thread_id, run["run_id"])
```

## 🔧 Configuração Avançada

### Custom Agent Templates

Crie templates para tipos específicos de agentes:

```python
# .aios/templates/compliance_agent_template.py
from src.agents.base_agent import BaseAgent

class ComplianceAgentTemplate(BaseAgent):
    """Template para agentes de compliance."""
    
    SYSTEM_PROMPT = """
    Você é um agente de compliance para {domain}.
    Suas responsabilidades:
    {responsibilities}
    
    Regras que você deve validar:
    {rules}
    """
    
    def __init__(self, domain: str, rules: List[str]):
        super().__init__(
            agent_name=f"{domain}_compliance_agent",
            system_prompt=self.SYSTEM_PROMPT.format(
                domain=domain,
                responsibilities="...",
                rules="\n".join(f"- {r}" for r in rules)
            )
        )
```

**Uso**:
```bash
aios-core create-agent \
  --template=compliance_agent \
  --domain="banking" \
  --rules="BACEN_001,BACEN_042,CVM_358"
```

### Hooks Customizados

```python
# .aios/hooks/pre_commit.py
def pre_commit_hook():
    """Roda antes de cada commit."""
    # 1. Roda testes
    run_tests()
    
    # 2. Roda evals
    run_evals()
    
    # 3. Verifica cost budget
    check_cost_budget()
    
    # 4. Atualiza métricas
    update_metrics()
```

### Custom Workflows

```yaml
# .aios/workflows/feature_development.yml
name: Feature Development
on:
  trigger: manual
  input:
    - feature_description: string
    - target_release: string

steps:
  - name: Analyze Requirements
    agent: requirements_analyzer
    input: ${feature_description}
    
  - name: Design Architecture
    agent: architect
    input: ${previous_step.output}
    
  - name: Generate Code
    agent: code_generator
    input: ${previous_step.output}
    
  - name: Write Tests
    agent: test_generator
    input: ${code_generator.output}
    
  - name: Run Tests
    command: pytest tests/ -v
    
  - name: Create PR
    agent: pr_creator
    input:
      code: ${code_generator.output}
      tests: ${test_generator.output}
      target_branch: main
```

## 📊 Métricas e Monitoring via AIOS-Core

```bash
# Dashboard de métricas em tempo real
aios-core dashboard

# Métricas específicas
aios-core metrics --agent=triage_agent --period=24h
aios-core metrics --cost --group-by=agent
aios-core metrics --latency --percentiles=50,95,99
```

## 🎓 Próximos Passos

1. **Familiarize-se com o aios-core**: Leia a [documentação oficial](https://github.com/jacquesbelmont/aios-core)
2. **Configure seu ambiente**: Instale Claude Code, Windsurf, e Warp
3. **Pratique workflows**: Comece com tarefas simples e evolua
4. **Customize**: Crie seus próprios templates e workflows
5. **Contribua**: O aios-core é open-source!

## 🆘 Suporte

- **Documentação AIOS-Core**: https://github.com/jacquesbelmont/aios-core/wiki
- **Discord**: [Link do Discord]
- **Issues**: https://github.com/jacquesbelmont/aios-core/issues

---

**Lembre-se**: O poder do aios-core está em automatizar tarefas repetitivas e permitir que você foque no que realmente importa - resolver problemas de negócio complexos.
