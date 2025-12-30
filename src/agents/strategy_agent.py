# src/agents/strategy_agent.py
"""
Strategy & Planning Agent - Develops go-to-market and operational strategies
"""
from src.agents.base_agent import BaseAgent
from src.models.state import PipelineState
from src.utils.prompt_templates import PromptTemplates
from typing import Dict, Any

class StrategyAgent(BaseAgent):
    """Creates strategic plans for market entry and operations"""
    
    def create_prompt(self, state: PipelineState) -> str:
        """Create prompt for strategy planning"""
        return PromptTemplates.STRATEGY_PLANNING.format(
            business_model=str(state.get("mvp_recommendations", {})),
            market_analysis=str(state.get("market_analysis", {})),
            resources=str(state.get("key_resources", []))
        )
    
    def parse_response(self, response: str, state: PipelineState) -> Dict[str, Any]:
        """Parse strategic plans from response"""
        parsed_data = self.extract_json_from_response(response)
        
        if not parsed_data:
            parsed_data = self._create_default_strategy(state)
        
        return {
            "go_to_market_strategy": self.safe_get_dict(parsed_data, "go_to_market_strategy"),
            "channel_strategy": self.safe_get_dict(parsed_data, "channel_strategy"),
            "partnership_strategy": self.safe_get_dict(parsed_data, "partnership_strategy"),
            "resource_plan": self.safe_get_dict(parsed_data, "resource_plan"),
            "risk_assessment": self.safe_get_dict(parsed_data, "risk_assessment"),
            "current_stage": "strategy_planning_complete"
        }
     
    def _create_default_strategy(self, state: PipelineState) -> Dict:
        """Create default strategy if parsing fails"""
        return {
            "go_to_market": {
                "target_segments": [p.get("name") for p in state.get("personas", [])],
                "positioning": "Value-driven solution",
                "timeline": "6-month launch plan"
            },
            "channels": {
                "primary": ["Digital marketing", "Direct sales"],
                "secondary": ["Partnerships", "Content marketing"]
            },
            "partnerships": {
                "strategic": [],
                "technology": [],
                "distribution": []
            },
            "resources": {
                "team": ["Product", "Engineering", "Marketing", "Sales"],
                "technology": ["Cloud infrastructure", "Development tools"],
                "financial": "Initial investment needed"
            },
            "risks": {
                "market": ["Competition", "Market timing"],
                "operational": ["Team scaling", "Technology challenges"],
                "financial": ["Burn rate", "Revenue ramp"]
            }
        }
