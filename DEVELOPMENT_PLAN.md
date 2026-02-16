# 🗓️ Sentinel-AI: Plano de Desenvolvimento (6-8 Semanas)

> **Objetivo**: Construir um projeto enterprise-grade que demonstre expertise em AI Engineering para vagas de alto nível

---

## 📅 Cronograma Detalhado

### **SEMANAS 1-2: Fundação + Core Agentic**

#### Semana 1: Infraestrutura e Setup

**Objetivos**:
- ✅ Setup completo do ambiente (Docker, Poetry, dependências)
- ✅ Estrutura de projeto enterprise-grade
- ✅ Configuração de databases (PostgreSQL + Weaviate)
- ✅ API REST básica (FastAPI) com health checks

**Entregas**:
- [x] README.md e ARCHITECTURE.md
- [x] pyproject.toml com todas dependências
- [x] Docker Compose multi-serviço
- [x] Estrutura de diretórios
- [x] Scripts de setup automatizado
- [ ] CI/CD básico (GitHub Actions)
- [ ] Pre-commit hooks configurados

**Tarefas Técnicas**:
```bash
# Já feito:
✓ Estrutura de pastas
✓ Configuração base (src/core/config.py)
✓ Docker Compose
✓ FastAPI skeleton

# A fazer esta semana:
1. Implementar health checks completos
2. Configurar Alembic (migrations)
3. Setup de logging estruturado (structlog)
4. Configurar GitHub Actions para CI
```

#### Semana 2: Primeiro Agente (Triage)

**Objetivos**:
- Implementar o primeiro agente usando LangGraph
- Sistema de prompts versionado
- Testes unitários básicos

**Entregas**:
- [ ] `TriageAgent` funcional (classifica: fintech | healthcare | legal)
- [ ] Sistema de prompts em arquivos separados
- [ ] Testes unitários (pytest)
- [ ] Documentação do agent flow

**Código Base**:

```python
# src/agents/triage/agent.py
from langchain_anthropic import ChatAnthropic
from langgraph.graph import StateGraph, END
from typing import Literal

class TriageAgent:
    """
    Primeiro agente: classifica documentos por setor
    """
    
    def __init__(self):
        self.llm = ChatAnthropic(
            model="claude-3-5-sonnet-20241022",
            temperature=0.0
        )
        self.prompt_template = self._load_prompt()
    
    def _load_prompt(self) -> str:
        """Carrega prompt de arquivo versionado"""
        with open("src/agents/triage/prompts/v1.txt") as f:
            return f.read()
    
    async def classify(self, document_text: str) -> Literal["fintech", "healthcare", "legal"]:
        """
        Classifica documento usando Claude
        """
        # Implementação completa virá nesta semana
        pass
```

**Estrutura de Prompts**:
```
src/agents/triage/prompts/
├── v1.txt        # Prompt atual
├── v0.txt        # Versão anterior (para comparação)
└── changelog.md  # Histórico de mudanças
```

---

### **SEMANAS 3-4: RAG Pipeline + Vector Database**

> **Foco**: Seu aprendizado prático em RAG e Vector DBs

#### Semana 3: Ingestion Pipeline

**Objetivos**:
- Processar PDFs e DOCX
- Implementar chunking semântico
- Gerar embeddings e armazenar no Weaviate

**Entregas**:
- [ ] `DocumentPreprocessor` (extração de texto)
- [ ] `SemanticChunker` (chunking inteligente)
- [ ] `EmbeddingGenerator` (OpenAI text-embedding-3-small)
- [ ] Pipeline de ingestão end-to-end

**Pipeline Completo**:

```python
# src/rag/ingestion/pipeline.py
from pathlib import Path
from typing import List

class IngestionPipeline:
    def __init__(self):
        self.preprocessor = DocumentPreprocessor()
        self.chunker = SemanticChunker()
        self.embedder = EmbeddingGenerator()
        self.vector_store = WeaviateClient()
    
    async def ingest_document(self, file_path: Path, sector: str) -> str:
        """
        Pipeline completo de ingestão
        
        1. Extrair texto do documento
        2. Fazer chunking semântico
        3. Gerar embeddings
        4. Armazenar no Weaviate
        """
        # Step 1: Extract text
        processed_doc = await self.preprocessor.process(file_path)
        
        # Step 2: Chunking
        chunks = self.chunker.chunk(
            text=processed_doc.text,
            metadata=processed_doc.metadata
        )
        
        # Step 3: Embeddings (batch)
        embeddings = await self.embedder.embed_batch(
            texts=[chunk.text for chunk in chunks]
        )
        
        # Step 4: Store in Weaviate
        document_id = await self.vector_store.insert_chunks(
            chunks=chunks,
            embeddings=embeddings,
            sector=sector
        )
        
        return document_id
```

**Datasets de Teste**:
- Criar 3-5 documentos de exemplo por setor
- PDFs reais (anonimizados) ou samples públicos
- Diferentes tamanhos (1-20 páginas)

#### Semana 4: Retrieval + Reranking

**Objetivos**:
- Implementar busca híbrida (semantic + BM25)
- Integrar Cohere Reranking
- Avaliar qualidade do retrieval (métricas)

**Entregas**:
- [ ] `HybridRetriever` (Weaviate)
- [ ] `CohereReranker`
- [ ] `ContextBuilder` (monta contexto para LLM)
- [ ] Evals de retrieval (MRR, NDCG)

**Exemplo de Uso**:

```python
# src/rag/retrieval/search.py
retriever = HybridRetriever()
reranker = CohereReranker()

# Buscar documentos relevantes
results = await retriever.search(
    query="What are the payment terms in this contract?",
    sector="legal",
    top_k=20
)

# Reranking
reranked = await reranker.rerank(
    query="What are the payment terms in this contract?",
    documents=[r.content for r in results],
    top_n=5
)

# Montar contexto
context = context_builder.build(
    query=query,
    retrieved_docs=reranked,
    max_tokens=8000
)
```

**Evals Framework**:

```python
# tests/evals/retrieval_test.py
import pytest

@pytest.mark.evals
async def test_retrieval_quality():
    """
    Testa qualidade do retrieval usando dataset gold-standard
    """
    test_cases = load_eval_dataset("tests/evals/datasets/retrieval.jsonl")
    
    results = []
    for case in test_cases:
        retrieved = await retriever.search(case.query, case.sector)
        
        # Calcular métricas
        precision = calculate_precision(retrieved, case.relevant_docs)
        recall = calculate_recall(retrieved, case.relevant_docs)
        mrr = calculate_mrr(retrieved, case.relevant_docs)
        
        results.append({
            "query": case.query,
            "precision": precision,
            "recall": recall,
            "mrr": mrr
        })
    
    # Assert minimum quality thresholds
    avg_precision = mean([r["precision"] for r in results])
    assert avg_precision >= 0.75, f"Precision too low: {avg_precision}"
```

---

### **SEMANAS 5-6: Multi-Agent System + MCP**

#### Semana 5: ExtractionAgents (3 especializações)

**Objetivos**:
- Criar 3 agentes especializados (Fintech, Healthcare, Legal)
- Cada agente extrai entidades específicas do seu domínio
- Sistema de validação de confidence

**Entregas**:
- [ ] `FintechExtractionAgent` (valores, datas, contrapartes)
- [ ] `HealthcareExtractionAgent` (diagnósticos, medicamentos)
- [ ] `LegalExtractionAgent` (partes, cláusulas, obrigações)
- [ ] Pydantic schemas para structured outputs
- [ ] Confidence scoring system

**Exemplo de Structured Output**:

```python
# src/agents/extraction/schemas.py
from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import date

class FintechEntity(BaseModel):
    """Entidades extraídas de documentos financeiros"""
    
    class Party(BaseModel):
        name: str
        role: str  # "lender" | "borrower" | "guarantor"
        tax_id: Optional[str] = None
    
    class FinancialTerm(BaseModel):
        total_amount: float
        currency: str
        payment_date: date
        interest_rate: Optional[float] = None
    
    document_type: str = Field(..., description="invoice | contract | report")
    parties: List[Party]
    financial_terms: FinancialTerm
    confidence_score: float = Field(..., ge=0.0, le=1.0)
    flags: List[str] = Field(default_factory=list)  # ["missing_signature", "unusual_amount"]
```

**Uso do Agent**:

```python
# src/agents/extraction/fintech_agent.py
from langchain.output_parsers import PydanticOutputParser

class FintechExtractionAgent:
    def __init__(self):
        self.llm = ChatAnthropic(model="claude-3-5-sonnet-20241022")
        self.parser = PydanticOutputParser(pydantic_object=FintechEntity)
    
    async def extract(self, document_text: str, context: str) -> FintechEntity:
        """
        Extrai entidades financeiras do documento
        """
        prompt = self._build_prompt(document_text, context)
        
        response = await self.llm.ainvoke(prompt)
        
        # Parse structured output
        extracted = self.parser.parse(response.content)
        
        return extracted
```

#### Semana 6: LangGraph Orchestration + MCP

**Objetivos**:
- Orquestrar todos os agentes com LangGraph
- Implementar MCP Server básico
- Human-in-the-loop (escalação)

**Entregas**:
- [ ] `DocumentProcessingGraph` (StateGraph completo)
- [ ] MCP Server para integração com Claude Code/Windsurf
- [ ] Dashboard de monitoramento (React básico)

**LangGraph Flow Completo**:

```python
# src/agents/orchestrator/graph.py
from langgraph.graph import StateGraph, END
from typing import TypedDict, Literal

class DocumentState(TypedDict):
    """Estado compartilhado entre agentes"""
    document_id: str
    file_path: str
    raw_text: str
    sector: Literal["fintech", "healthcare", "legal"]
    extracted_data: dict | None
    validation_result: dict | None
    confidence_score: float
    decision: Literal["approve", "reject", "escalate"] | None
    audit_trail: list

def build_processing_graph() -> StateGraph:
    """
    Constrói o grafo de processamento completo
    """
    workflow = StateGraph(DocumentState)
    
    # Add nodes (agents)
    workflow.add_node("triage", triage_agent)
    workflow.add_node("extract_fintech", fintech_extraction_agent)
    workflow.add_node("extract_healthcare", healthcare_extraction_agent)
    workflow.add_node("extract_legal", legal_extraction_agent)
    workflow.add_node("compliance", compliance_agent)
    workflow.add_node("validate", validation_agent)
    workflow.add_node("decide", decision_agent)
    
    # Define edges (routing logic)
    workflow.set_entry_point("triage")
    
    workflow.add_conditional_edges(
        "triage",
        route_by_sector,
        {
            "fintech": "extract_fintech",
            "healthcare": "extract_healthcare",
            "legal": "extract_legal"
        }
    )
    
    # All extraction agents go to compliance
    workflow.add_edge("extract_fintech", "compliance")
    workflow.add_edge("extract_healthcare", "compliance")
    workflow.add_edge("extract_legal", "compliance")
    
    # Compliance → Validation → Decision
    workflow.add_edge("compliance", "validate")
    workflow.add_edge("validate", "decide")
    
    # Decision is final
    workflow.add_edge("decide", END)
    
    return workflow.compile()
```

**MCP Server** (Integração com Claude Code):

```python
# src/mcp/server.py
from mcp.server import Server
from mcp.server.stdio import stdio_server

app = Server("sentinel-ai")

@app.call_tool()
async def process_document(file_path: str, sector: str) -> dict:
    """
    Tool para Claude Code processar documentos
    """
    graph = build_processing_graph()
    
    result = await graph.ainvoke({
        "document_id": generate_uuid(),
        "file_path": file_path,
        "sector": sector
    })
    
    return result

@app.list_tools()
async def list_tools() -> list:
    return [
        {
            "name": "process_document",
            "description": "Process a document through Sentinel-AI pipeline",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "file_path": {"type": "string"},
                    "sector": {"type": "string", "enum": ["fintech", "healthcare", "legal"]}
                }
            }
        }
    ]

if __name__ == "__main__":
    stdio_server(app)
```

---

### **SEMANAS 7-8: Polish + Documentação + Deploy**

#### Semana 7: Observabilidade + Evals

**Objetivos**:
- Dashboard Grafana completo
- Suite de evals abrangente
- Documentação técnica finalizada

**Entregas**:
- [ ] Dashboards Grafana (3 principais)
- [ ] 20+ test cases de evals (com gold standard)
- [ ] Guias de troubleshooting
- [ ] Vídeo demo (5-10 min)

**Grafana Dashboards**:

1. **Operational Health**
   - Taxa de processamento (docs/hora)
   - Latência (P50, P95, P99)
   - Taxa de erro por agente
   - Custo por hora

2. **Quality Metrics**
   - Confidence score médio
   - Taxa de escalação
   - Precision/Recall do retrieval
   - Taxa de alucinação

3. **Cost Optimization**
   - Custo por documento (breakdown)
   - Token usage por modelo
   - Cache hit rate
   - Oportunidades de fine-tuning

#### Semana 8: Deploy + Portfolio Ready

**Objetivos**:
- Deploy em produção (AWS/GCP)
- Documentação de caso de uso real
- Preparação para entrevistas

**Entregas**:
- [ ] Deploy automatizado (Terraform + GitHub Actions)
- [ ] Casos de uso documentados (3 exemplos reais)
- [ ] Guia de "Deep Dive" para entrevistas
- [ ] Blog post técnico (opcional, mas recomendado)

**Terraform para AWS**:

```hcl
# infra/terraform/main.tf
module "sentinel_api" {
  source = "./modules/ecs_fargate"
  
  app_name = "sentinel-ai"
  container_image = "your-ecr-repo/sentinel-ai:latest"
  
  # Auto-scaling
  min_capacity = 2
  max_capacity = 10
  target_cpu_utilization = 70
  
  # Environment
  environment_variables = {
    ENVIRONMENT = "production"
    DATABASE_URL = module.rds.connection_string
    WEAVIATE_URL = module.weaviate.endpoint
  }
}
```

**Casos de Uso para Portfolio**:

1. **Fintech**: Análise automatizada de 100 contratos de crédito
   - Redução de 95% no tempo de processamento
   - 98% de precisão na extração de termos financeiros
   - $XX economizados em custos operacionais

2. **Healthcare**: Validação de prontuários contra HIPAA
   - 100% de aderência a regulamentações
   - Zero vazamentos de dados sensíveis
   - Tempo de auditoria reduzido de 4h para 8min

3. **Legal**: Análise de cláusulas contratuais
   - Identificação automática de 15 tipos de cláusulas
   - Alertas para cláusulas problemáticas
   - Comparação com contratos anteriores

---

## 🎯 Métricas de Sucesso

### KPIs do Projeto

| Métrica | Target | Como Medir |
|---------|--------|------------|
| **Cobertura de Testes** | > 80% | `pytest --cov` |
| **Latência (P95)** | < 10s | Prometheus metrics |
| **Precision (Extraction)** | > 90% | Evals com gold standard |
| **Custo por Doc** | < $0.50 | LangSmith traces |
| **Uptime** | > 99.5% | Health checks |

### Qualidade do Código

- **Type Coverage**: 100% (mypy strict)
- **Linting**: Zero errors (ruff)
- **Formatting**: Black compliant
- **Documentation**: Docstrings em 100% das funções públicas

---

## 📚 Recursos de Aprendizado

### Para RAG & Vector DBs (seu foco):

**Cursos/Tutoriais**:
1. [Weaviate Academy](https://weaviate.io/developers/academy) - 4 horas
2. [Advanced RAG Techniques](https://www.deeplearning.ai/short-courses/advanced-retrieval-for-ai/) - DeepLearning.AI
3. [LangChain RAG Cookbook](https://github.com/langchain-ai/rag-from-scratch)

**Papers Essenciais**:
- "Precise Zero-Shot Dense Retrieval" (Contriever)
- "Lost in the Middle" (context window optimization)
- "REPLUG: Retrieval-Augmented Black-Box Language Models"

**Benchmarks para Praticar**:
- BEIR (IR benchmark)
- HotpotQA (multi-hop reasoning)
- MS MARCO (retrieval)

### Para LangGraph:

**Documentação Oficial**:
- [LangGraph Documentation](https://langchain-ai.github.io/langgraph/)
- [Agent Examples](https://github.com/langchain-ai/langgraph/tree/main/examples)

---

## 🎤 Preparação para Entrevistas

### Deep Dive Topics (Prepare-se para explicar):

1. **Por que LangGraph ao invés de LangChain?**
   - Stateful agents
   - Conditional routing
   - Auditabilidade
   - Ciclos de feedback

2. **Como você avaliou a qualidade do RAG?**
   - Métricas: MRR, NDCG, Precision@K
   - Dataset de eval com gold standard
   - A/B testing de diferentes chunking strategies

3. **Como você lidou com custos de inferência?**
   - Caching de embeddings (Redis)
   - Fallback de modelos (Claude → GPT-3.5 fine-tuned)
   - Batch processing
   - Context window optimization

4. **Como você garantiu compliance/auditabilidade?**
   - Audit logs imutáveis (PostgreSQL)
   - Trace de cada decisão (LangSmith)
   - Versionamento de prompts
   - Confidence scores

5. **Escalabilidade: Como o sistema lida com 10,000 docs/dia?**
   - Horizontal scaling (Kubernetes/ECS)
   - Async processing (Celery)
   - Connection pooling
   - Vector DB sharding

---

## 📊 Checklist Final (Antes de Aplicar)

### Repositório GitHub

- [ ] README.md com diagrama de arquitetura
- [ ] ARCHITECTURE.md completo
- [ ] CONTRIBUTING.md
- [ ] LICENSE (MIT)
- [ ] .github/workflows/ci.yml (CI/CD)
- [ ] 80%+ code coverage badge
- [ ] Screenshots/GIFs de demonstração
- [ ] Link para demo ao vivo (opcional)

### Documentação

- [ ] API docs (OpenAPI/Swagger)
- [ ] Guia de instalação (< 5 min setup)
- [ ] Exemplos de uso (Jupyter notebooks)
- [ ] Troubleshooting guide
- [ ] Performance benchmarks

### Código

- [ ] Type hints em 100% do código
- [ ] Docstrings em funções públicas
- [ ] Testes unitários (80%+ coverage)
- [ ] Testes de integração
- [ ] Evals framework

### Deploy

- [ ] Docker Compose funcional
- [ ] Terraform/Pulumi para IaC
- [ ] GitHub Actions para CI/CD
- [ ] Monitoramento (Prometheus + Grafana)

---

## 🚀 Próximos Passos Imediatos

### Esta Semana (Semana 1):

**Segunda-feira**:
1. Rodar `scripts/setup/quick_start.sh`
2. Verificar que todos os services sobem
3. Implementar health checks completos

**Terça-feira**:
1. Configurar Alembic (migrations)
2. Criar primeiro modelo SQLAlchemy (Document)
3. Testar inserção/leitura no banco

**Quarta-feira**:
1. Setup de logging estruturado
2. Implementar middleware de métricas
3. Testar Prometheus scraping

**Quinta-feira**:
1. Começar TriageAgent
2. Criar sistema de prompts versionado
3. Primeiros testes unitários

**Sexta-feira**:
1. Finalizar TriageAgent
2. Documentar agent flow
3. Code review e refactoring

---

## 💬 Suporte Contínuo

Durante as próximas 6-8 semanas, você pode voltar aqui e pedir:

1. **Code Reviews**: "Revise meu TriageAgent"
2. **Debugging**: "Meu Weaviate está lento, como otimizar?"
3. **Arquitetura**: "Devo usar X ou Y para Z?"
4. **Preparação para Entrevistas**: "Como explicar minha escolha de LangGraph?"

**Comando de Check-in Semanal**:
```
Semana [N] completa:
- ✅ [Entrega 1]
- ✅ [Entrega 2]
- ⚠️ [Bloqueio]: [descrição]
- 🎯 Próxima semana: [objetivos]
```

---

**Let's build something incredible! 🚀**

*Este documento é vivo e será atualizado conforme o projeto evolui.*
