# Guia Técnico - Sentinel-AI

## 📋 Para Entrevistas Técnicas

Este guia contém os talking points técnicos essenciais para deep dives em entrevistas de AI Engineer.

## 🎯 Problema de Negócio

### Context
"Empresas de fintech, healthtech e legaltech processam milhares de documentos regulatórios mensalmente de forma manual, custando US$30-50 por documento e levando 15-30 minutos cada."

### Impact
"Um cliente típico com 10.000 documentos/mês gasta ~$400K/ano e tem time de 15 analistas apenas para isso."

### Solution
"Sentinel-AI automatiza 80% deste processo usando arquitetura multi-agente com LangGraph, reduzindo custo para $0.50/doc e tempo para 2 minutos."

### Results
- **10x mais rápido**: 20min → 2min
- **98.5% mais barato**: $33 → $0.50
- **Melhor precisão**: 90% → 97%+
- **ROI**: Break-even em 2 meses

## 🏗️ Decisões Arquiteturais

### 1. Por que LangGraph em vez de LangChain?

**Problema com LangChain**:
```python
# LangChain é linear - dificulta ciclos e decisões
chain = load_qa_chain(llm=llm, chain_type="stuff")
result = chain.run(input_documents=docs, question=question)
# ❌ Não há como fazer loops, estados compartilhados, ou decisões condicionais
```

**Solução com LangGraph**:
```python
# LangGraph permite grafos complexos com estados
from langgraph.graph import StateGraph

workflow = StateGraph(DocumentState)
workflow.add_node("triage", triage_agent)
workflow.add_node("extract", extract_agent)

# Routing condicional baseado em estado
workflow.add_conditional_edges(
    "triage",
    lambda state: "extract" if state["confidence"] > 0.8 else "human_review"
)
```

**Benefícios**:
- ✅ State management type-safe (Pydantic)
- ✅ Conditional routing
- ✅ Ciclos de iteração
- ✅ Checkpoint/recovery
- ✅ Visualização do grafo

### 2. Por que Weaviate em vez de ChromaDB/Pinecone?

**Requisito**: Busca híbrida (semântica + keyword) em tempo real

**Comparação**:

| Feature | Weaviate | ChromaDB | Pinecone |
|---------|----------|----------|----------|
| Hybrid search (BM25 + Vector) | ✅ Nativo | ❌ | ❌ |
| Reranking modules | ✅ Cohere integrado | ❌ | ❌ |
| Complex filters | ✅ SQL-like | 🟡 Limitado | 🟡 Limitado |
| Self-hostable | ✅ | ✅ | ❌ Cloud-only |
| Performance (complex queries) | ✅ Superior | 🟡 | 🟡 |

**Implementação**:
```python
# Weaviate - busca híbrida nativa
results = client.query.get("Document", ["content"]) \
    .with_hybrid(
        query="invoice payment terms",
        alpha=0.7,  # 70% semântico, 30% keyword
    ) \
    .with_additional(["score"]) \
    .do()
```

### 3. Por que FastAPI em vez de Flask/Django?

**Requirements**:
- API assíncrona (I/O-bound workload)
- Validação automática de requests
- Documentação auto-gerada
- Performance

**FastAPI wins**:
```python
from fastapi import FastAPI, UploadFile
from pydantic import BaseModel

class DocumentRequest(BaseModel):
    doc_type: str
    metadata: dict

@app.post("/documents/upload")
async def upload_doc(
    file: UploadFile,
    request: DocumentRequest  # ✅ Auto-validação
):
    # ✅ Async nativo
    result = await process_document(file)
    return result

# ✅ Docs automáticos em /docs
```

**Performance**:
- FastAPI: ~10K req/s
- Flask: ~2K req/s
- Django: ~1K req/s

## 🤖 Arquitetura de Agentes

### Design Patterns

#### 1. Single Responsibility Principle
Cada agente tem UMA responsabilidade:

```python
# ✅ BOM - Single Responsibility
class TriageAgent(BaseAgent):
    """Apenas classificação e roteamento."""
    async def _execute(self, input_data, context):
        classification = await self._classify(input_data)
        routing = self._determine_routing(classification)
        return {"type": classification, "route": routing}

# ❌ RUIM - Multiple Responsibilities
class SuperAgent(BaseAgent):
    """Faz tudo - classificação, extração, validação."""
    async def _execute(self, input_data, context):
        # Muito acoplado, difícil de testar e manter
        pass
```

#### 2. Fail-Safe Design

```python
class BaseAgent:
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(min=4, max=10)
    )
    async def _invoke_llm(self, messages):
        try:
            return await self.llm.ainvoke(messages)
        except Exception as e:
            logger.error(f"LLM error: {e}")
            # ✅ Graceful degradation
            return {"decision": "human_review", "error": str(e)}
```

#### 3. Observable Design

```python
async def process(self, input_data):
    start_time = datetime.utcnow()
    
    with trace_context(agent=self.agent_name):
        result = await self._execute(input_data)
        
        # ✅ Structured logging
        logger.info(
            "Agent completed",
            extra={
                "agent": self.agent_name,
                "latency_ms": (datetime.utcnow() - start_time).total_seconds() * 1000,
                "tokens_used": result.get("tokens", 0),
                "confidence": result.get("confidence", 0),
            }
        )
    
    return result
```

## 📊 RAG Pipeline

### Architecture

```
Document → [Chunking] → [Embedding] → [Vector Store]
                                              ↓
Query → [Query Embedding] → [Hybrid Search] → [Rerank] → Top K Results
```

### Chunking Strategy

**Problema**: Chunks muito pequenos perdem contexto, muito grandes perdem precisão.

**Solução**: Semantic chunking
```python
def semantic_chunk(text: str, max_chunk_size: int = 512) -> List[str]:
    """
    Chunk baseado em semântica, não tamanho fixo.
    Quebra em parágrafos, depois une até atingir max_size.
    """
    paragraphs = text.split("\n\n")
    chunks = []
    current_chunk = []
    current_size = 0
    
    for para in paragraphs:
        para_size = len(tokenizer.encode(para))
        
        if current_size + para_size > max_chunk_size:
            if current_chunk:
                chunks.append("\n\n".join(current_chunk))
            current_chunk = [para]
            current_size = para_size
        else:
            current_chunk.append(para)
            current_size += para_size
    
    if current_chunk:
        chunks.append("\n\n".join(current_chunk))
    
    return chunks
```

### Retrieval Strategy

**Hybrid search**: Combina semântica (embeddings) e keyword (BM25)

```python
async def hybrid_search(
    query: str,
    collection: str,
    k: int = 10,
    alpha: float = 0.7  # 70% semântico, 30% keyword
) -> List[Document]:
    """
    Busca híbrida com reranking.
    """
    # 1. Hybrid search (Weaviate nativo)
    results = await weaviate_client.query.get(collection, ["content"]) \
        .with_hybrid(query=query, alpha=alpha) \
        .with_limit(k * 2)  # Pegar 2x para reranking
        .do()
    
    # 2. Rerank com Cohere
    reranked = await cohere_client.rerank(
        query=query,
        documents=[r["content"] for r in results],
        top_n=k,
        model="rerank-english-v2.0"
    )
    
    # 3. Retornar top K
    return reranked[:k]
```

### Why Reranking?

**Problema**: Embeddings capturam semântica geral, mas não nuances específicas.

**Exemplo**:
```
Query: "invoice payment terms NET 30"

Sem rerank:
1. "Payment terms: NET 45" (score: 0.89)
2. "Invoice total: $1,500" (score: 0.87)
3. "Payment terms: NET 30" (score: 0.85) ✅ Relevante mas mal ranqueado

Com rerank:
1. "Payment terms: NET 30" (score: 0.95) ✅
2. "Payment terms: NET 45" (score: 0.82)
3. "Invoice total: $1,500" (score: 0.65)
```

## 🔍 Observabilidade

### LangSmith Integration

```python
# .env
LANGCHAIN_TRACING_V2=true
LANGCHAIN_ENDPOINT=https://api.smith.langchain.com
LANGCHAIN_API_KEY=...
LANGSMITH_PROJECT=sentinel-ai

# Automático! Todos os LLM calls são traced
result = await llm.ainvoke(messages)
# ✅ Trace aparece em: https://smith.langchain.com/
```

**O que vejo no LangSmith**:
- Input/output de cada LLM call
- Latência por step
- Tokens usados e custo
- Erros e stack traces
- Comparação entre runs

### Metrics Stack

```python
from prometheus_client import Counter, Histogram, Gauge

# Counters
documents_processed = Counter(
    "documents_processed_total",
    "Total documents processed",
    ["document_type", "status"]
)

# Histograms (para percentiles)
processing_latency = Histogram(
    "document_processing_seconds",
    "Document processing time",
    ["agent", "document_type"]
)

# Gauges
queue_size = Gauge(
    "review_queue_size",
    "Documents in human review queue"
)

# Uso
documents_processed.labels(document_type="invoice", status="approved").inc()
processing_latency.labels(agent="triage", document_type="invoice").observe(2.5)
```

**Grafana dashboards**:
- P50/P95/P99 latency por agente
- Throughput (docs/hour)
- Error rate
- Cost per document
- Queue size

## 💰 Cost Optimization

### Token Budget

```python
class CostTracker:
    """Rastreia custos por documento."""
    
    # Pricing Anthropic Claude Sonnet 4
    INPUT_TOKEN_COST = 0.003 / 1000   # $0.003 per 1K tokens
    OUTPUT_TOKEN_COST = 0.015 / 1000  # $0.015 per 1K tokens
    
    def calculate_cost(self, input_tokens: int, output_tokens: int) -> float:
        return (
            input_tokens * self.INPUT_TOKEN_COST +
            output_tokens * self.OUTPUT_TOKEN_COST
        )
    
    async def process_with_budget(
        self,
        document: str,
        max_cost: float = 0.50
    ) -> Dict:
        """Processa documento respeitando budget."""
        total_cost = 0.0
        
        for agent in self.agents:
            result = await agent.process(document)
            cost = self.calculate_cost(
                result["input_tokens"],
                result["output_tokens"]
            )
            total_cost += cost
            
            if total_cost > max_cost:
                logger.warning(f"Cost exceeded: ${total_cost:.2f} > ${max_cost:.2f}")
                alert_high_cost(document_id, total_cost)
                break
        
        return {"result": result, "total_cost": total_cost}
```

### Caching Strategy

```python
from functools import lru_cache
import hashlib

@lru_cache(maxsize=1000)
def get_cached_embedding(text: str) -> List[float]:
    """Cache embeddings para texto repetido."""
    text_hash = hashlib.md5(text.encode()).hexdigest()
    
    # Tenta cache do Redis
    cached = redis.get(f"embedding:{text_hash}")
    if cached:
        return json.loads(cached)
    
    # Senão, gera e cacheia
    embedding = embed_model.encode(text)
    redis.setex(f"embedding:{text_hash}", 86400, json.dumps(embedding))
    return embedding
```

## 🧪 Testing Strategy

### Pyramid de Testes

```
     /\
    /  \  E2E Tests (10%)
   /____\
  /      \  Integration Tests (20%)
 /________\
/          \  Unit Tests (70%)
/____________\
```

### Unit Tests

```python
# tests/unit/test_triage_agent.py
@pytest.mark.asyncio
async def test_triage_invoice():
    agent = TriageAgent()
    
    result = await agent.process({
        "document_text": SAMPLE_INVOICE,
        "document_name": "invoice.pdf",
        "num_pages": 1
    })
    
    assert result["document_type"] == "invoice"
    assert result["confidence"] > 0.9
    assert "extraction" in result["required_agents"]
```

### Integration Tests

```python
# tests/integration/test_full_pipeline.py
@pytest.mark.asyncio
async def test_invoice_pipeline():
    """Testa pipeline completo de invoice."""
    
    # Upload documento
    response = await client.post(
        "/api/v1/documents/upload",
        files={"file": sample_invoice_pdf}
    )
    
    doc_id = response.json()["document_id"]
    
    # Aguarda processamento
    await wait_for_completion(doc_id, timeout=60)
    
    # Verifica resultado
    result = await client.get(f"/api/v1/documents/{doc_id}")
    
    assert result.json()["status"] == "approved"
    assert result.json()["extracted_data"]["amount"] == 15000.00
```

### Evals (LLM Tests)

```python
# tests/evals/test_extraction_accuracy.py
@eval_test(dataset="invoices_test_set_100")
async def test_extraction_precision():
    """
    Garante que extração tem >95% de precisão.
    Roda contra dataset de 100 invoices com ground truth.
    """
    results = await run_eval_batch(
        agent=ExtractionAgent(),
        dataset="invoices_test_set_100",
        metrics=["precision", "recall", "f1"]
    )
    
    assert results["precision"] >= 0.95
    assert results["recall"] >= 0.90
    assert results["f1"] >= 0.92
```

## 🚀 Deployment

### Docker Compose (Local/Staging)

```bash
docker-compose up -d
# ✅ API: localhost:8000
# ✅ Postgres: localhost:5432
# ✅ Weaviate: localhost:8080
# ✅ Grafana: localhost:3001
```

### Kubernetes (Production)

```yaml
# k8s/deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: sentinel-api
spec:
  replicas: 3
  selector:
    matchLabels:
      app: sentinel-api
  template:
    spec:
      containers:
      - name: api
        image: sentinel-ai:v0.1.0
        resources:
          requests:
            memory: "512Mi"
            cpu: "500m"
          limits:
            memory: "1Gi"
            cpu: "1000m"
        livenessProbe:
          httpGet:
            path: /health/live
            port: 8000
        readinessProbe:
          httpGet:
            path: /health/ready
            port: 8000
```

### CI/CD Pipeline

```yaml
# .github/workflows/ci.yml
name: CI/CD

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - name: Run tests
        run: |
          pip install -e ".[dev]"
          pytest tests/ -v --cov
      
      - name: Run evals
        run: pytest tests/evals/ -v
      
      - name: Check code quality
        run: |
          black --check src/
          isort --check src/
          mypy src/
  
  deploy:
    needs: test
    if: github.ref == 'refs/heads/main'
    runs-on: ubuntu-latest
    steps:
      - name: Deploy to staging
        run: |
          docker build -t sentinel-ai:${{ github.sha }} .
          kubectl apply -f k8s/staging/
```

## 🎤 Perguntas Comuns em Entrevistas

### "Como você lida com hallucinations?"

**Resposta**:
1. **Temperature 0**: Para tarefas determinísticas (classificação, extração)
2. **Structured outputs**: Forçar JSON schema
3. **Validation layers**: Agente de validação verifica consistência
4. **Confidence scores**: Escalonar para humano quando confiança < threshold
5. **Evals contínuos**: Testes automatizados detectam regressões

### "Como você escala para 100K documentos/dia?"

**Resposta**:
1. **Horizontal scaling**: API stateless, pode escalar infinitamente
2. **Async workers**: Celery para processamento background
3. **Batch processing**: Processar múltiplos docs em paralelo
4. **Caching**: Redis para embeddings e resultados frequentes
5. **Database optimization**: Read replicas, connection pooling

### "Como você garante compliance/auditabilidade?"

**Resposta**:
1. **Audit logs**: Cada decisão salva em Postgres com reasoning completo
2. **Immutable logs**: Append-only, nunca delete
3. **Trace IDs**: Rastrear documento do upload até decisão final
4. **Explainability**: Cada agente documenta seu raciocínio
5. **Human review**: Casos incertos vão para fila de revisão

### "Como você otimiza custos de LLM?"

**Resposta**:
1. **Token budgets**: Limite por documento ($0.50)
2. **Caching**: Embeddings e respostas similares
3. **Smart routing**: Docs simples usam menos agentes
4. **Monitoring**: Alertas quando custo > threshold
5. **Model selection**: Usar Haiku para tarefas simples, Sonnet para complexas

---

**Dica final**: Sempre conecte decisões técnicas a impacto de negócio. "Escolhi X porque reduz custo em Y% e melhora precisão em Z%."
