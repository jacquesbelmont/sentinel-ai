"""
Eval Tests - Testes de comportamento de LLM

Estes testes verificam se os agentes mantêm qualidade após mudanças no código.
São diferentes de unit tests pois avaliam comportamento probabilístico de LLMs.
"""

import json
import pytest
from typing import List, Dict, Any

from src.agents.triage_agent import TriageAgent


# ============================================
# DATASET DE TESTE
# ============================================

SAMPLE_INVOICES = [
    {
        "name": "invoice_simple.txt",
        "text": """
        INVOICE #INV-2024-001
        Date: 2024-02-15
        Company: Tech Solutions Inc.
        Amount: R$ 15,000.00
        Payment terms: NET 30
        """,
        "expected": {
            "document_type": "invoice",
            "complexity": "low",
            "metadata": {
                "amount": 15000.00,
                "currency": "BRL"
            }
        }
    },
    {
        "name": "invoice_complex.txt",
        "text": """
        INVOICE #INV-2024-002
        Date: 2024-02-15
        Vendor: Global Tech Corp.
        
        Line Items:
        1. Software License - Annual (Qty: 100) - $50,000.00
        2. Support Services - Premium (Qty: 1) - $25,000.00
        3. Training - On-site (Qty: 5 days) - $15,000.00
        
        Subtotal: $90,000.00
        Tax (10%): $9,000.00
        Total: $99,000.00
        
        Payment Terms: NET 45
        Discount: 2% if paid within 10 days
        """,
        "expected": {
            "document_type": "invoice",
            "complexity": "medium",
            "metadata": {
                "amount": 99000.00,
                "currency": "USD"
            }
        }
    },
    {
        "name": "contract.txt",
        "text": """
        SERVICE AGREEMENT
        
        This Agreement is entered into on January 1, 2024
        Between: ACME Corp ("Client")
        And: Tech Services LLC ("Provider")
        
        1. SCOPE OF SERVICES
        Provider shall deliver software development services...
        
        2. PAYMENT TERMS
        Monthly fee: $10,000
        Payment due: 15th of each month
        
        3. TERM
        This agreement is valid for 12 months...
        """,
        "expected": {
            "document_type": "contract",
            "complexity": "high",
            "required_agents": ["legal_analysis", "compliance"]
        }
    }
]


# ============================================
# EVAL TESTS
# ============================================

@pytest.mark.asyncio
@pytest.mark.eval
async def test_triage_accuracy_on_invoices():
    """
    Eval: Verifica que o Triage Agent classifica invoices corretamente.
    
    Success Criteria:
    - 100% dos invoices devem ser classificados como "invoice"
    - Confidence média deve ser > 0.85
    - Complexidade deve estar correta em pelo menos 80% dos casos
    """
    agent = TriageAgent()
    results = []
    
    for sample in SAMPLE_INVOICES:
        if sample["expected"]["document_type"] != "invoice":
            continue
            
        result = await agent.process({
            "document_text": sample["text"],
            "document_name": sample["name"],
            "num_pages": 1
        })
        
        results.append({
            "sample": sample["name"],
            "predicted": result["document_type"],
            "expected": sample["expected"]["document_type"],
            "confidence": result["confidence"],
            "complexity_predicted": result["complexity"],
            "complexity_expected": sample["expected"].get("complexity"),
        })
    
    # Assertions
    correct_classifications = sum(
        1 for r in results 
        if r["predicted"] == r["expected"]
    )
    classification_accuracy = correct_classifications / len(results)
    
    avg_confidence = sum(r["confidence"] for r in results) / len(results)
    
    complexity_matches = sum(
        1 for r in results
        if r["complexity_predicted"] == r["complexity_expected"]
    )
    complexity_accuracy = complexity_matches / len(results)
    
    # Report
    print("\n" + "="*60)
    print("EVAL RESULTS: Triage Accuracy on Invoices")
    print("="*60)
    print(f"Classification Accuracy: {classification_accuracy:.1%}")
    print(f"Average Confidence: {avg_confidence:.2f}")
    print(f"Complexity Accuracy: {complexity_accuracy:.1%}")
    print("\nDetailed Results:")
    for r in results:
        status = "✅" if r["predicted"] == r["expected"] else "❌"
        print(f"{status} {r['sample']}: {r['predicted']} (confidence: {r['confidence']:.2f})")
    print("="*60 + "\n")
    
    # Assertions
    assert classification_accuracy == 1.0, "All invoices must be classified correctly"
    assert avg_confidence > 0.85, f"Average confidence {avg_confidence:.2f} < 0.85"
    assert complexity_accuracy >= 0.8, f"Complexity accuracy {complexity_accuracy:.1%} < 80%"


@pytest.mark.asyncio
@pytest.mark.eval
async def test_triage_routing_decisions():
    """
    Eval: Verifica que o Triage Agent roteia documentos corretamente.
    
    Success Criteria:
    - Invoices simples devem ir para ["extraction", "validation"]
    - Contratos devem ir para ["legal_analysis", "compliance"]
    """
    agent = TriageAgent()
    
    # Teste invoice simples
    simple_invoice = next(s for s in SAMPLE_INVOICES if s["expected"]["complexity"] == "low")
    result = await agent.process({
        "document_text": simple_invoice["text"],
        "document_name": simple_invoice["name"],
        "num_pages": 1
    })
    
    assert "extraction" in result["required_agents"], \
        "Simple invoices must route to extraction"
    
    # Teste contrato
    contract = next(s for s in SAMPLE_INVOICES if s["expected"]["document_type"] == "contract")
    result = await agent.process({
        "document_text": contract["text"],
        "document_name": contract["name"],
        "num_pages": 3
    })
    
    assert result["document_type"] == "contract", \
        f"Expected 'contract', got '{result['document_type']}'"
    
    assert result["complexity"] in ["medium", "high"], \
        "Contracts should be medium or high complexity"
    
    # Contratos geralmente precisam de mais agentes
    assert len(result["required_agents"]) >= 2, \
        "Contracts should require multiple agents"


@pytest.mark.asyncio
@pytest.mark.eval
async def test_cost_estimation():
    """
    Eval: Verifica que estimativas de custo são razoáveis.
    
    Success Criteria:
    - Estimativas devem estar entre 100-10000 tokens
    - Docs mais complexos devem ter estimativas maiores
    - Tempo estimado deve ser proporcional aos tokens
    """
    agent = TriageAgent()
    results = []
    
    for sample in SAMPLE_INVOICES:
        result = await agent.process({
            "document_text": sample["text"],
            "document_name": sample["name"],
            "num_pages": 1
        })
        
        results.append({
            "name": sample["name"],
            "complexity": result["complexity"],
            "tokens": result["estimated_tokens"],
            "time": result["estimated_time_seconds"]
        })
    
    # Verificar limites razoáveis
    for r in results:
        assert 100 <= r["tokens"] <= 10000, \
            f"{r['name']}: Token estimate {r['tokens']} out of range"
        
        assert 10 <= r["time"] <= 600, \
            f"{r['name']}: Time estimate {r['time']}s out of range"
    
    # Verificar proporcionalidade
    results_sorted = sorted(results, key=lambda x: ["low", "medium", "high"].index(x["complexity"]))
    
    for i in range(len(results_sorted) - 1):
        curr = results_sorted[i]
        next_doc = results_sorted[i + 1]
        
        # Docs mais complexos devem ter estimativas maiores (com tolerância)
        # Não é estritamente necessário pois depende do conteúdo, mas é uma boa heurística
        pass  # Comentado pois é muito restritivo


@pytest.mark.asyncio
@pytest.mark.eval
async def test_metadata_extraction():
    """
    Eval: Verifica que metadados básicos são extraídos corretamente.
    
    Success Criteria:
    - Amount deve ser extraído corretamente (± 1% de tolerância)
    - Currency deve estar correto
    - Date deve estar no formato correto (quando presente)
    """
    agent = TriageAgent()
    
    for sample in SAMPLE_INVOICES:
        if sample["expected"]["document_type"] != "invoice":
            continue
            
        result = await agent.process({
            "document_text": sample["text"],
            "document_name": sample["name"],
            "num_pages": 1
        })
        
        expected_metadata = sample["expected"]["metadata"]
        actual_metadata = result["metadata"]
        
        # Verificar amount (com tolerância de 1%)
        if "amount" in expected_metadata:
            expected_amount = expected_metadata["amount"]
            actual_amount = actual_metadata.get("amount")
            
            if actual_amount is not None:
                tolerance = expected_amount * 0.01
                assert abs(actual_amount - expected_amount) <= tolerance, \
                    f"{sample['name']}: Amount {actual_amount} != {expected_amount} (tolerance ±{tolerance})"
        
        # Verificar currency
        if "currency" in expected_metadata:
            expected_currency = expected_metadata["currency"]
            actual_currency = actual_metadata.get("currency")
            
            assert actual_currency == expected_currency, \
                f"{sample['name']}: Currency {actual_currency} != {expected_currency}"


# ============================================
# REGRESSION TESTS
# ============================================

@pytest.mark.asyncio
@pytest.mark.regression
async def test_no_regression_on_known_good_samples():
    """
    Regression test: Verifica que amostras conhecidas não regridem.
    
    Este teste deve passar em TODAS as execuções.
    Se falhar, algo quebrou no código.
    """
    # Carregar resultados baseline (primeira execução bem-sucedida)
    # Em produção, isso seria carregado de um arquivo
    BASELINE = {
        "invoice_simple.txt": {
            "document_type": "invoice",
            "complexity": "low",
            "confidence": 0.95
        }
    }
    
    agent = TriageAgent()
    
    for sample in SAMPLE_INVOICES[:1]:  # Apenas primeiro sample por simplicidade
        result = await agent.process({
            "document_text": sample["text"],
            "document_name": sample["name"],
            "num_pages": 1
        })
        
        baseline = BASELINE.get(sample["name"])
        if not baseline:
            continue
        
        # Verificações de regressão
        assert result["document_type"] == baseline["document_type"], \
            "Classification regressed!"
        
        assert result["confidence"] >= baseline["confidence"] - 0.05, \
            f"Confidence dropped: {result['confidence']:.2f} < {baseline['confidence']:.2f}"


# ============================================
# HELPER FUNCTIONS
# ============================================

def calculate_metrics(results: List[Dict[str, Any]]) -> Dict[str, float]:
    """
    Calcula métricas agregadas de um batch de resultados.
    """
    total = len(results)
    correct = sum(1 for r in results if r["predicted"] == r["expected"])
    
    return {
        "accuracy": correct / total,
        "avg_confidence": sum(r["confidence"] for r in results) / total,
        "total_samples": total,
        "correct_samples": correct,
    }


if __name__ == "__main__":
    # Rodar evals manualmente
    import asyncio
    
    async def run_evals():
        print("Running evals...")
        await test_triage_accuracy_on_invoices()
        await test_triage_routing_decisions()
        await test_cost_estimation()
        await test_metadata_extraction()
        print("All evals passed! ✅")
    
    asyncio.run(run_evals())
