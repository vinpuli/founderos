# src/agents/bmc_agent.py
"""
Business Model Canvas Agent - Synthesizes all inputs into BMC
"""
from src.agents.base_agent import BaseAgent
from src.models.state import PipelineState
from src.utils.prompt_templates import PromptTemplates
from typing import Dict, Any
from datetime import datetime

class BMCAgent(BaseAgent):
    """Creates the final Business Model Canvas"""
    
    def create_prompt(self, state: PipelineState) -> str: 
        """Create prompt for BMC generation"""
        return PromptTemplates.BMC_GENERATION.format(
            idea_analysis=str(state.get("parsed_idea", {})),
            personas=str(state.get("personas", [])),
            market_analysis=str(state.get("market_analysis", {})),
            solutions=str(state.get("solution_alternatives", [])),
            financial_model=str(state.get("unit_economics", {})),
            strategy=str(state.get("go_to_market_strategy", {}))
        )
    
    def parse_response(self, response: str, state: PipelineState) -> Dict[str, Any]:
        """Parse BMC components from response"""
        parsed_data = self.extract_json_from_response(response)
        
        if not parsed_data:
            parsed_data = self._synthesize_bmc_from_state(state)
        
        # Extract all 9 components
        bmc_components = {
            "customer_segments": self.safe_get_list(parsed_data, "customer_segments"),
            "value_propositions": self.safe_get_list(parsed_data, "value_propositions"),
            "channels": self.safe_get_list(parsed_data, "channels"),
            "customer_relationships": self.safe_get_list(parsed_data, "customer_relationships"),
            "revenue_streams": self.safe_get_list(parsed_data, "revenue_streams"),
            "key_resources": self.safe_get_list(parsed_data, "key_resources"),
            "key_activities": self.safe_get_list(parsed_data, "key_activities"),
            "key_partnerships": self.safe_get_list(parsed_data, "key_partnerships"),
            "cost_structure": self.safe_get_dict(parsed_data, "cost_structure")
        }
        
        # Create final BMC
        final_bmc = {
            **bmc_components,
            "metadata": {
                "created_at": datetime.now().isoformat(),
                "idea": state.get("idea_text", "")[:200],
                "version": "1.0"
            }
        }
        
        return {
            "bmc_components": bmc_components,
            "customer_segments": bmc_components["customer_segments"],
            "value_propositions": bmc_components["value_propositions"],
            "channels": bmc_components["channels"],
            "customer_relationships": bmc_components["customer_relationships"],
            "revenue_streams": bmc_components["revenue_streams"],
            "key_resources": bmc_components["key_resources"],
            "key_activities": bmc_components["key_activities"],
            "key_partnerships": bmc_components["key_partnerships"],
            "final_bmc": final_bmc,
            "current_stage": "bmc_generation_complete"
        }
    
    def _synthesize_bmc_from_state(self, state: PipelineState) -> Dict:
        """Synthesize BMC from state when LLM fails"""
        personas = state.get("personas", [])
        financial = state.get("unit_economics", {})
        
        return {
            "customer_segments": [
                {
                    "name": p.get("name", "Segment"),
                    "description": p.get("occupation", ""),
                    "size": "TBD",
                    "characteristics": p.get("demographics", {})
                }
                for p in personas
            ],
            "value_propositions": [
                {
                    "segment": p.get("name", ""),
                    "value": state.get("solution_hypothesis", ""),
                    "benefits": p.get("goals", [])[:3]
                }
                for p in personas
            ],
            "channels": [
                {"phase": "Awareness", "channels": ["Digital marketing", "Social media"]},
                {"phase": "Purchase", "channels": ["Website", "Mobile app"]},
                {"phase": "Delivery", "channels": ["Online platform"]},
                {"phase": "Support", "channels": ["Email", "Chat"]}
            ],
            "customer_relationships": [
                {"type": "Self-service", "description": "Online platform"},
                {"type": "Automated", "description": "Email campaigns"},
                {"type": "Personal", "description": "Customer support"}
            ],
            "revenue_streams": [
                {
                    "type": "Subscription",
                    "pricing": financial.get("monthly_revenue_per_user", 50),
                    "description": "Monthly recurring revenue"
                }
            ],
            "key_resources": [
                {"type": "Physical", "items": ["Office space", "Equipment"]},
                {"type": "Intellectual", "items": ["Technology", "Brand"]},
                {"type": "Human", "items": ["Team", "Advisors"]},
                {"type": "Financial", "items": ["Initial capital", "Revenue"]}
            ],
            "key_activities": [
                {"activity": "Product development", "importance": "Critical"},
                {"activity": "Marketing & sales", "importance": "Critical"},
                {"activity": "Customer support", "importance": "High"}
            ],
            "key_partnerships": [
                {"type": "Strategic alliances", "partners": ["TBD"]},
                {"type": "Suppliers", "partners": ["Technology providers"]},
                {"type": "Distribution", "partners": ["TBD"]}
            ],
            "cost_structure": state.get("cost_structure", {})
        }

