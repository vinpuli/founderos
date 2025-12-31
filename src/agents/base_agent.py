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
        if not response or not isinstance(response, str):
            return {}
            
        # Clean response
        response = response.strip()
            
        try:
            # Try direct parsing first
            return json.loads(response)
        except json.JSONDecodeError:
            # Try to extract JSON from markdown code blocks with more variations
            import re
            # Matches ```json { ... } ``` or ``` { ... } ``` or just the block content
            json_pattern = r'```(?:json)?\s*(\{.*?\})\s*```'
            matches = re.findall(json_pattern, response, re.DOTALL)
            
            if not matches:
                # Try even more flexible pattern
                json_pattern = r'(\{.*\})'
                matches = re.findall(json_pattern, response, re.DOTALL)
            
            if matches:
                # Sort by length and try longest first (usually the main JSON)
                for match in sorted(matches, key=len, reverse=True):
                    try:
                        # Clean up some common LLM artifacts in JSON strings
                        cleaned_match = match.strip()
                        # Remove comments if any (simple line comments)
                        cleaned_match = re.sub(r'//.*$', '', cleaned_match, flags=re.MULTILINE)
                        return json.loads(cleaned_match)
                    except json.JSONDecodeError:
                        # Try the comma cleanup on this match
                        cleaned = re.sub(r',\s*([\]}])', r'\1', match)
                        try:
                            return json.loads(cleaned)
                        except json.JSONDecodeError:
                            continue
            
            # Try to find the outermost braces as last resort
            start_idx = response.find('{')
            end_idx = response.rfind('}')
            
            if start_idx != -1:
                # If end_idx is before start_idx (invalid) or not found, try to assume truncation
                if end_idx == -1 or end_idx < start_idx:
                    json_str = response[start_idx:]
                    return self.safe_parse_json(json_str)
                
                # Standard extraction
                json_str = response[start_idx:end_idx+1]
                try:
                    return json.loads(json_str)
                except json.JSONDecodeError:
                    # Still failing, try to fix truncation if it looks suspicious
                    return self.safe_parse_json(json_str)
            
            self.logger.error(f"Could not extract JSON from response. Length: {len(response)}")
            # Log more of the response if it failed
            self.logger.error(f"Raw response (first 4000 chars): {response[:4000]}")
            return {}

    def safe_parse_json(self, json_str: str) -> Dict:
        """
        Attempt to parse JSON that might be truncated or malformed
        """
        try:
            return json.loads(json_str)
        except json.JSONDecodeError:
            pass
            
        # Try some common cleanup
        cleaned = json_str.strip()
        
        # 1. Remove trailing commas
        import re
        cleaned = re.sub(r',\s*([\]}])', r'\1', cleaned)
        
        # 2. Try closing open brackets/braces if it looks truncated
        # Count braces/brackets
        open_braces = cleaned.count('{')
        close_braces = cleaned.count('}')
        open_brackets = cleaned.count('[')
        close_brackets = cleaned.count(']')
        
        # If unbalanced, append missing chars
        if open_braces > close_braces:
            cleaned += '}' * (open_braces - close_braces)
        if open_brackets > close_brackets:
            cleaned += ']' * (open_brackets - close_brackets)
            
        try:
            self.logger.warning("Attempting to repair truncated/malformed JSON...")
            return json.loads(cleaned)
        except json.JSONDecodeError:
            # Last ditch: try to find the last valid comma and close it there
            last_comma = cleaned.rfind(',')
            if last_comma != -1:
                truncated = cleaned[:last_comma]
                # Re-balance
                open_braces = truncated.count('{')
                close_braces = truncated.count('}') 
                if open_braces > close_braces:
                    truncated += '}' * (open_braces - close_braces)
                try:
                    return json.loads(truncated)
                except:
                    pass
            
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