# src/agents/base_agent.py
"""
Base agent class that all specialized agents inherit from
"""
from abc import ABC, abstractmethod
from typing import Dict, Optional, Any, Union, List
from langchain_core.language_models.llms import BaseLLM as LLM
from langchain_anthropic import ChatAnthropic
from langchain_core.prompts import ChatPromptTemplate
from src.models.state import PipelineState
import logging
import json
import time

logger = logging.getLogger(__name__)

class BaseAgent(ABC): 
    """Base class for all agents in the pipeline"""
    
    def __init__(
        self,
        name: str,
        llm: Optional[Union[LLM, ChatAnthropic]] = None,
        tools: Optional[list] = None
    ):
        """
        Initialize base agent
        
        Args:
            name: Agent name
            llm: Language model instance (None for deterministic agents)
            tools: List of tools available to the agent
        """
        self.name = name
        self.llm = llm
        self.tools = tools or []
        self.logger = logging.getLogger(f"agent.{name}")
    
    @abstractmethod
    def create_prompt(self, state: PipelineState) -> str:
        """
        Create prompt based on current state
        
        Args:
            state: Current pipeline state
            
        Returns:
            Formatted prompt string
        """
        pass
    
    @abstractmethod
    def parse_response(self, response: str, state: PipelineState) -> Dict[str, Any]:
        """
        Parse LLM response into structured data
        
        Args:
            response: Raw LLM response
            state: Current pipeline state
            
        Returns:
            Dictionary with parsed data
        """
        pass
    
    def execute(self, state: PipelineState) -> Dict[str, Any]:
        """
        Main execution method - orchestrates the agent's work
        
        Args:
            state: Current pipeline state
            
        Returns:
            Dictionary with updates to state
        """
        start_time = time.time()
        self.logger.info(f"Starting execution of {self.name}")
        
        try:
            # Create prompt from state
            prompt = self.create_prompt(state)
            
            # Get response from LLM (if available)
            if self.llm is not None:
                response = self._invoke_llm(prompt)
            else:
                # For deterministic agents, override this method
                response = self._deterministic_process(state)
            
            # Parse response into structured data
            result = self.parse_response(response, state)
            
            # Add metadata
            result["_agent_name"] = self.name
            result["_processing_time"] = time.time() - start_time
            
            self.logger.info(
                f"Completed {self.name} in {result['_processing_time']:.2f}s"
            )
            
            return result
            
        except Exception as e:
            self.logger.error(f"Error in {self.name}: {e}", exc_info=True)
            return {
                "errors": [f"{self.name}: {str(e)}"],
                "_agent_name": self.name,
                "_processing_time": time.time() - start_time
            }
    
    def _invoke_llm(self, prompt: str) -> str:
        """
        Invoke the LLM with error handling and retries
        
        Args:
            prompt: Prompt to send to LLM
            
        Returns:
            LLM response text
        """
        max_retries = 3
        retry_delay = 2
        
        for attempt in range(max_retries):
            try:
                if isinstance(self.llm, ChatAnthropic):
                    # For chat models
                    messages = [{"role": "user", "content": prompt}]
                    response = self.llm.invoke(messages)
                    return response.content
                else:
                    # For other models (Groq, Ollama)
                    response = self.llm.invoke(prompt)
                    if hasattr(response, "content"):
                        return response.content
                    return str(response)
                    
            except Exception as e:
                self.logger.warning(
                    f"LLM invocation attempt {attempt + 1} failed: {e}"
                )
                if attempt < max_retries - 1:
                    time.sleep(retry_delay * (attempt + 1))
                else:
                    raise
    
    def _deterministic_process(self, state: PipelineState) -> str:
        """
        Override this for agents that don't use LLMs
        
        Args:
            state: Current pipeline state
            
        Returns:
            Processing result as string
        """
        raise NotImplementedError(
            f"{self.name} is deterministic but _deterministic_process not implemented"
        )
    
    def extract_json_from_response(self, response: str) -> Dict:
        """
        Extract JSON from LLM response that may contain markdown formatting
        
        Args:
            response: Raw response text
            
        Returns:
            Parsed JSON dictionary
        """
        try:
            # Try direct parsing first
            return json.loads(response)
        except json.JSONDecodeError:
            # Try to extract JSON from markdown code blocks
            import re
            json_pattern = r'```(?:json)?\s*(\{.*?\})\s*```'
            matches = re.findall(json_pattern, response, re.DOTALL)
            
            if matches:
                try:
                    return json.loads(matches[0])
                except json.JSONDecodeError:
                    pass
            
            # Try to find JSON object in text
            json_pattern = r'\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\}'
            matches = re.findall(json_pattern, response, re.DOTALL)
            
            for match in matches:
                try:
                    return json.loads(match)
                except json.JSONDecodeError:
                    continue
            
            self.logger.error(f"Could not extract JSON from response: {response[:200].encode('ascii', 'ignore').decode('ascii')}")
            return {}
    
    def safe_get_list(self, data: Dict, key: str) -> List:
        """Safely get list from dict, handling cases where model returns dict instead or different casing"""
        if not data:
            return []
            
        # Try exact match
        val = data.get(key)
        
        # Try case-insensitive match if not found
        if val is None:
            key_lower = key.lower()
            for k, v in data.items():
                if k.lower() == key_lower:
                    val = v
                    break
        
        if val is None:
            return []
            
        if isinstance(val, dict):
            # If it's a dict with numeric keys, convert to list
            if all(str(k).isdigit() for k in val.keys()):
                return [val[k] for k in sorted(val.keys(), key=lambda x: int(x))]
            return [val]
        return val if isinstance(val, list) else [val]

    def safe_get_dict(self, data: Dict, key: str) -> Dict:
        """Safely get dict from data, handling case-insensitive keys"""
        if not data:
            return {}
            
        # Try exact match
        val = data.get(key)
        
        # Try case-insensitive match if not found
        if val is None:
            key_lower = key.lower()
            for k, v in data.items():
                if k.lower() == key_lower:
                    val = v
                    break
                    
        if val is None:
            return {}
            
        return val if isinstance(val, dict) else {}
    
    def validate_required_fields(
        self,
        data: Dict,
        required_fields: list,
        context: str = ""
    ) -> bool:
        """
        Validate that required fields are present in data
        
        Args:
            data: Dictionary to validate
            required_fields: List of required field names
            context: Context for error messages
            
        Returns:
            True if all required fields present
        """
        missing_fields = [field for field in required_fields if field not in data]
        
        if missing_fields:
            self.logger.warning(
                f"{context} Missing required fields: {missing_fields}"
            )
            return False
        
        return True
    
    def safe_get(
        self,
        data: Dict,
        key: str,
        default: Any = None,
        expected_type: type = None
    ) -> Any:
        """
        Safely get value from dictionary with type checking
        
        Args:
            data: Source dictionary
            key: Key to retrieve
            default: Default value if key missing
            expected_type: Expected type of value
            
        Returns:
            Value from dictionary or default
        """
        value = data.get(key, default)
        
        if expected_type is not None and value is not None:
            if not isinstance(value, expected_type):
                self.logger.warning(
                    f"Expected {expected_type} for {key}, got {type(value)}"
                )
                return default
        
        return value