# src/agents/ideation_agent.py
"""
Ideation Agent - Generates solution alternatives and features
"""
from src.agents.base_agent import BaseAgent
from src.models.state import PipelineState
from src.utils.prompt_templates import PromptTemplates
from typing import Dict, Any

class IdeationAgent(BaseAgent):
    """Generates creative solution alternatives using design thinking"""  
    
    def create_prompt(self, state: PipelineState) -> str:
        """Create prompt for solution ideation"""
        market_analysis = state.get("market_analysis", {})
        
        return PromptTemplates.IDEATION.format(
            problem=state.get("core_problem", ""),
            market_context=str(market_analysis),
            user_needs=", ".join([str(p) for p in state.get("pain_points", [])])
        )
    
    def parse_response(self, response: str, state: PipelineState) -> Dict[str, Any]:
        """Parse solution alternatives from response"""
        parsed_data = self.extract_json_from_response(response)
        
        if not parsed_data:
            # Create minimal structure
            parsed_data = {
                "solution_alternatives": [{
                    "name": "Primary Solution",
                    "description": state.get("solution_hypothesis", ""),
                    "features": []
                }],
                "mvp_recommendations": {},
                "value_propositions": [],
                "business_models": []
            }
        
        return {
            "solution_alternatives": self.safe_get_list(parsed_data, "solution_alternatives"),
            "feature_sets": self.safe_get_list(parsed_data, "feature_sets"),
            "mvp_recommendations": self.safe_get_dict(parsed_data, "mvp_recommendations"),
            "value_proposition_variants": self.safe_get_list(parsed_data, "value_propositions"),
            "business_model_patterns": self.safe_get_list(parsed_data, "business_models"),
            "current_stage": "ideation_complete"
        }