"""
Base Agent - Classe abstrata para todos os agentes do sistema.
Implementa padrões comuns de observabilidade, retry e error handling.
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, Optional
from datetime import datetime
import logging

from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from langchain_anthropic import ChatAnthropic
from tenacity import retry, stop_after_attempt, wait_exponential

from src.core.config import get_settings

settings = get_settings()
logger = logging.getLogger(__name__)


class BaseAgent(ABC):
    """
    Classe base para todos os agentes do Sentinel-AI.
    
    Implementa:
    - Configuração padronizada do LLM
    - Retry automático com backoff exponencial
    - Logging estruturado
    - Métricas de performance
    - Audit trail
    """

    def __init__(
        self,
        agent_name: str,
        system_prompt: str,
        model: str = settings.anthropic_model,
        temperature: float = settings.anthropic_temperature,
        max_tokens: int = settings.anthropic_max_tokens,
    ):
        self.agent_name = agent_name
        self.system_prompt = system_prompt
        self.model = model
        self.temperature = temperature
        self.max_tokens = max_tokens
        
        # Inicializar LLM
        self.llm = ChatAnthropic(
            model=self.model,
            temperature=self.temperature,
            max_tokens=self.max_tokens,
            anthropic_api_key=settings.anthropic_api_key,
        )
        
        logger.info(
            f"Initialized agent: {self.agent_name}",
            extra={
                "agent_name": self.agent_name,
                "model": self.model,
                "temperature": self.temperature,
            },
        )

    @retry(
        stop=stop_after_attempt(settings.agent_retry_attempts),
        wait=wait_exponential(multiplier=1, min=4, max=10),
        reraise=True,
    )
    async def _invoke_llm(
        self,
        messages: list,
        **kwargs: Any,
    ) -> AIMessage:
        """
        Invoca o LLM com retry automático.
        
        Args:
            messages: Lista de mensagens para o LLM
            **kwargs: Argumentos adicionais para o LLM
            
        Returns:
            Resposta do LLM
        """
        try:
            response = await self.llm.ainvoke(messages, **kwargs)
            return response
        except Exception as e:
            logger.error(
                f"Error invoking LLM for agent {self.agent_name}",
                extra={
                    "agent_name": self.agent_name,
                    "error": str(e),
                    "error_type": type(e).__name__,
                },
            )
            raise

    async def process(
        self,
        input_data: Dict[str, Any],
        context: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Processa o input e retorna o resultado.
        
        Args:
            input_data: Dados de entrada para processamento
            context: Contexto adicional (histórico, metadados, etc.)
            
        Returns:
            Resultado do processamento com metadados
        """
        start_time = datetime.utcnow()
        
        try:
            # Log do início do processamento
            logger.info(
                f"Agent {self.agent_name} starting processing",
                extra={
                    "agent_name": self.agent_name,
                    "input_keys": list(input_data.keys()),
                    "context_keys": list(context.keys()) if context else [],
                },
            )
            
            # Processar com implementação específica do agente
            result = await self._execute(input_data, context)
            
            # Calcular tempo de processamento
            end_time = datetime.utcnow()
            processing_time = (end_time - start_time).total_seconds()
            
            # Adicionar metadados ao resultado
            result["_metadata"] = {
                "agent_name": self.agent_name,
                "processing_time_seconds": processing_time,
                "start_time": start_time.isoformat(),
                "end_time": end_time.isoformat(),
                "model": self.model,
                "success": True,
            }
            
            logger.info(
                f"Agent {self.agent_name} completed successfully",
                extra={
                    "agent_name": self.agent_name,
                    "processing_time": processing_time,
                    "success": True,
                },
            )
            
            return result
            
        except Exception as e:
            end_time = datetime.utcnow()
            processing_time = (end_time - start_time).total_seconds()
            
            logger.error(
                f"Agent {self.agent_name} failed",
                extra={
                    "agent_name": self.agent_name,
                    "processing_time": processing_time,
                    "error": str(e),
                    "error_type": type(e).__name__,
                },
            )
            
            return {
                "error": str(e),
                "error_type": type(e).__name__,
                "_metadata": {
                    "agent_name": self.agent_name,
                    "processing_time_seconds": processing_time,
                    "start_time": start_time.isoformat(),
                    "end_time": end_time.isoformat(),
                    "success": False,
                },
            }

    @abstractmethod
    async def _execute(
        self,
        input_data: Dict[str, Any],
        context: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Implementação específica do agente.
        Deve ser sobrescrita por cada agente concreto.
        
        Args:
            input_data: Dados de entrada
            context: Contexto adicional
            
        Returns:
            Resultado do processamento
        """
        pass

    def _create_messages(
        self,
        user_message: str,
        context: Optional[Dict[str, Any]] = None,
    ) -> list:
        """
        Cria a lista de mensagens para o LLM.
        
        Args:
            user_message: Mensagem do usuário
            context: Contexto adicional para incluir
            
        Returns:
            Lista de mensagens formatadas
        """
        messages = [SystemMessage(content=self.system_prompt)]
        
        # Adicionar contexto se fornecido
        if context:
            context_str = self._format_context(context)
            messages.append(HumanMessage(content=f"Context:\n{context_str}"))
        
        # Adicionar mensagem principal
        messages.append(HumanMessage(content=user_message))
        
        return messages

    def _format_context(self, context: Dict[str, Any]) -> str:
        """Formata o contexto para inclusão no prompt."""
        return "\n".join([f"{key}: {value}" for key, value in context.items()])
