"""
Triage Agent - Primeiro agente do pipeline.
Responsável por classificar documentos e rotear para agentes especializados.
"""

from typing import Any, Dict, Optional
import json

from src.agents.base_agent import BaseAgent


class TriageAgent(BaseAgent):
    """
    Agente de Triagem - classifica documentos e determina o fluxo de processamento.
    
    Responsabilidades:
    - Identificar tipo de documento (fatura, contrato, relatório, etc.)
    - Extrair metadados básicos (data, empresa, valor, etc.)
    - Determinar nível de complexidade
    - Decidir quais agentes especializados devem processar
    - Estimar custo e tempo de processamento
    """

    SYSTEM_PROMPT = """Você é o Agente de Triagem do Sentinel-AI, um sistema especializado em processamento de documentos regulatórios.

Sua missão é analisar documentos recebidos e realizar a classificação inicial para roteamento eficiente.

Tarefas:
1. CLASSIFICAÇÃO: Determine o tipo de documento (invoice, contract, regulatory_report, legal_document, other)
2. EXTRAÇÃO: Extraia metadados chave (date, company, amount, document_id se disponível)
3. COMPLEXIDADE: Avalie a complexidade (low, medium, high) baseado em:
   - Número de páginas
   - Presença de tabelas/gráficos
   - Linguagem técnica/legal
   - Necessidade de validação cruzada
4. ROTEAMENTO: Determine quais agentes especializados devem processar (compliance, extraction, validation)
5. ESTIMATIVA: Estime custo (tokens) e tempo de processamento

Retorne APENAS um JSON válido com esta estrutura:
{
    "document_type": "tipo",
    "metadata": {
        "date": "YYYY-MM-DD ou null",
        "company": "nome da empresa ou null",
        "amount": número ou null,
        "currency": "BRL/USD/etc ou null",
        "document_id": "id se encontrado ou null"
    },
    "complexity": "low/medium/high",
    "required_agents": ["lista", "de", "agentes"],
    "estimated_tokens": número,
    "estimated_time_seconds": número,
    "confidence": 0.0-1.0,
    "reasoning": "breve explicação da classificação"
}

Seja preciso e objetivo. Não adicione texto fora do JSON."""

    def __init__(self):
        super().__init__(
            agent_name="triage_agent",
            system_prompt=self.SYSTEM_PROMPT,
            temperature=0.0,  # Classificação precisa e determinística
        )

    async def _execute(
        self,
        input_data: Dict[str, Any],
        context: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Executa a triagem do documento.
        
        Args:
            input_data: Deve conter:
                - document_text: Texto extraído do documento
                - document_name: Nome do arquivo (opcional)
                - num_pages: Número de páginas (opcional)
            context: Contexto adicional
            
        Returns:
            Classificação completa do documento
        """
        # Extrair informações do input
        document_text = input_data.get("document_text", "")
        document_name = input_data.get("document_name", "unknown")
        num_pages = input_data.get("num_pages", 1)
        
        # Preparar prompt com informações do documento
        user_message = f"""Analise o seguinte documento e retorne a classificação em JSON:

Nome do arquivo: {document_name}
Número de páginas: {num_pages}

Conteúdo (primeiras 2000 caracteres):
{document_text[:2000]}

Retorne apenas o JSON conforme especificado."""

        # Criar mensagens e invocar LLM
        messages = self._create_messages(user_message, context)
        response = await self._invoke_llm(messages)
        
        # Parsear resposta JSON
        try:
            # Extrair conteúdo da resposta
            response_text = response.content
            
            # Tentar encontrar JSON na resposta
            json_start = response_text.find("{")
            json_end = response_text.rfind("}") + 1
            
            if json_start == -1 or json_end == 0:
                raise ValueError("No JSON found in response")
            
            json_str = response_text[json_start:json_end]
            result = json.loads(json_str)
            
            # Adicionar informações adicionais
            result["input_document_name"] = document_name
            result["input_num_pages"] = num_pages
            
            return result
            
        except json.JSONDecodeError as e:
            # Fallback se o JSON for inválido
            return {
                "document_type": "unknown",
                "metadata": {},
                "complexity": "high",
                "required_agents": ["human_review"],
                "estimated_tokens": 1000,
                "estimated_time_seconds": 300,
                "confidence": 0.0,
                "reasoning": f"Failed to parse LLM response as JSON: {str(e)}",
                "raw_response": response.content,
            }


# Exemplo de uso
async def example_usage():
    """Exemplo de como usar o TriageAgent."""
    agent = TriageAgent()
    
    # Simular documento de entrada
    input_data = {
        "document_text": """
        INVOICE #INV-2024-001
        Date: 2024-02-15
        Company: Tech Solutions Inc.
        Amount: R$ 15,000.00
        
        Services provided:
        - Software development: R$ 10,000.00
        - Consulting: R$ 5,000.00
        
        Payment terms: Net 30 days
        """,
        "document_name": "invoice_tech_solutions.pdf",
        "num_pages": 1,
    }
    
    result = await agent.process(input_data)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    import asyncio
    asyncio.run(example_usage())
