# src/agents/idea_analyzer_agent.py
"""
Idea Analyzer Agent - Parses and structures raw business ideas
"""
from src.agents.base_agent import BaseAgent
from src.models.state import PipelineState
from src.utils.prompt_templates import PromptTemplates
from typing import Dict, Any
import json

class IdeaAnalyzerAgent(BaseAgent):
    """Analyzes and structures raw business ideas""" 
    
    def create_prompt(self, state: PipelineState) -> str:
        """Create prompt for idea analysis"""
        return PromptTemplates.IDEA_ANALYZER.format(
            idea_text=state.get("idea_text", "")
        )
    
    def _get_case_insensitive(self, data: Dict, key: str, default: Any = None) -> Any:
        """Get value from dict with case-insensitive key search"""
        if key in data:
            return data[key]
        
        normalized_key = key.lower().replace("_", "").replace(" ", "")
        for k, v in data.items():
            if k.lower().replace("_", "").replace(" ", "") == normalized_key:
                return v
        return default

    def parse_response(self, response: str, state: PipelineState) -> Dict[str, Any]:
        """Parse LLM response into structured idea data"""
        # Try to extract JSON from response
        parsed_data = self.extract_json_from_response(response)
        
        if not parsed_data:
            # Fallback: create basic structure from text
            parsed_data = {
                "core_problem": "Not clearly identified",
                "solution": state.get("idea_text", "")[:200],
                "target_audience": ["General consumers"],
                "key_features": [],
                "idea_type": "Unknown",
                "domain": ["General"],
                "assumptions": []
            }
        
        return {
            "parsed_idea": parsed_data,
            "core_problem": self._get_case_insensitive(parsed_data, "core_problem"),
            "solution_hypothesis": self._get_case_insensitive(parsed_data, "solution"),
            "target_audience": self.safe_get_list(parsed_data, "target_audience"),
            "assumptions": self.safe_get_list(parsed_data, "assumptions"),
            "current_stage": "idea_analysis_complete"
        }
