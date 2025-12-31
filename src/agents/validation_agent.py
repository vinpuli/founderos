
# src/agents/validation_agent.py
"""
Validation & Quality Agent - Validates BMC completeness and quality
"""
from src.agents.base_agent import BaseAgent
from src.models.state import PipelineState
from src.utils.prompt_templates import PromptTemplates
from typing import Dict, Any, List

class ValidationAgent(BaseAgent):
    """Validates completeness and quality of the BMC""" 
    
    def create_prompt(self, state: PipelineState) -> str:
        """Create prompt for validation"""
        return PromptTemplates.VALIDATION.format(
            bmc=str(state.get("final_bmc", {}))[:5000],
            supporting_data=str({
                "market": state.get("market_analysis", {}),
                "financial": state.get("unit_economics", {}),
                "personas": len(state.get("personas", []))
            })[:2000]
        )
    
    def parse_response(self, response: str, state: PipelineState) -> Dict[str, Any]:
        """Parse validation results"""
        parsed_data = self.extract_json_from_response(response)
        
        if not parsed_data:
            parsed_data = self._perform_rule_based_validation(state)
        
        validation_results = {
            "is_complete": parsed_data.get("is_complete", False),
            "completeness_score": parsed_data.get("completeness_score", 0),
            "consistency_score": parsed_data.get("consistency_score", 0),
            "quality_score": parsed_data.get("quality_score", 0),
            "gaps": self.safe_get_list(parsed_data, "gaps"),
            "warnings": self.safe_get_list(parsed_data, "warnings"),
            "recommendations": self.safe_get_list(parsed_data, "recommendations")
        }
        
        return {
            "validation_results": validation_results,
            "quality_score": validation_results["quality_score"],
            "gaps_identified": validation_results["gaps"],
            "recommendations": validation_results["recommendations"],
            "current_stage": "validation_complete"
        }
    
    def _perform_rule_based_validation(self, state: PipelineState) -> Dict:
        """Rule-based validation as fallback"""
        final_bmc = state.get("final_bmc", {})
        
        # Check completeness of 9 components
        required_components = [
            "customer_segments",
            "value_propositions",
            "channels",
            "customer_relationships",
            "revenue_streams",
            "key_resources",
            "key_activities",
            "key_partnerships",
            "cost_structure"
        ]
        
        missing_components = []
        incomplete_components = []
        
        for component in required_components:
            if component not in final_bmc:
                missing_components.append(component)
            elif not final_bmc[component] or (isinstance(final_bmc[component], list) and len(final_bmc[component]) == 0):
                incomplete_components.append(component)
        
        completeness_score = ((9 - len(missing_components) - len(incomplete_components)) / 9) * 100
        
        # Basic consistency checks
        consistency_issues = []
        
        if len(final_bmc.get("customer_segments", [])) != len(final_bmc.get("value_propositions", [])):
            consistency_issues.append("Mismatch between customer segments and value propositions")
        
        consistency_score = 100 if not consistency_issues else 70
        
        # Overall quality score
        quality_score = (completeness_score + consistency_score) / 2
        
        gaps = missing_components + [f"{c} is incomplete" for c in incomplete_components]
        
        recommendations = [
            "Add more detail to incomplete sections",
            "Validate assumptions with real customer feedback",
            "Refine financial projections with actual data",
            "Test value propositions with target customers"
        ]
        
        return {
            "is_complete": len(missing_components) == 0 and len(incomplete_components) == 0,
            "completeness_score": completeness_score,
            "consistency_score": consistency_score,
            "quality_score": quality_score,
            "gaps": gaps,
            "warnings": consistency_issues,
            "recommendations": recommendations
        }

