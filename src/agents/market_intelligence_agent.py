# src/agents/market_intelligence_agent.py
"""
Market Intelligence Agent - Conducts market research and competitive analysis
"""
from src.agents.base_agent import BaseAgent
from src.models.state import PipelineState
from src.utils.prompt_templates import PromptTemplates
from typing import Dict, Any

class MarketIntelligenceAgent(BaseAgent):
    """Performs market research and competitive intelligence""" 
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # This agent should have web_search tool
        self.use_web_search = True
    
    def create_prompt(self, state: PipelineState) -> str:
        """Create prompt for market analysis"""
        parsed_idea = state.get("parsed_idea", {})
        
        domain = parsed_idea.get("domain", ["General"])
        if isinstance(domain, list):
            domain_str = ", ".join([str(item) for item in domain])
        else:
            domain_str = str(domain)
            
        prompt = PromptTemplates.MARKET_INTELLIGENCE.format(
            idea_summary=state.get("solution_hypothesis", ""),
            domain=domain_str
        )
        
        # Add instruction to use web search
        prompt += "\n\nIMPORTANT: Use web search to find current market data, competitor information, and industry trends. This is critical for accuracy."
        
        return prompt
    
    def parse_response(self, response: str, state: PipelineState) -> Dict[str, Any]:
        """Parse market intelligence from response"""
        # Try to extract structured data
        parsed_data = self.extract_json_from_response(response)
        
        if not parsed_data:
            # Extract information from unstructured text
            parsed_data = self._parse_unstructured_market_data(response)
            
        if parsed_data is None:
            parsed_data = {}
        
        market_analysis = {
            "market_size": parsed_data.get("market_size", {}),
            "growth_rate": parsed_data.get("growth_rate"),
            "trends": parsed_data.get("trends", []),
            "opportunities": parsed_data.get("opportunities", []),
            "threats": parsed_data.get("threats", [])
        }
        
        competitors = self.safe_get_list(parsed_data, "competitors")
        industry_trends = self.safe_get_list(parsed_data, "trends")
        market_gaps = self.safe_get_list(parsed_data, "opportunities")
        
        return {
            "market_analysis": market_analysis,
            "competitors": competitors,
            "industry_trends": industry_trends,
            "market_gaps": market_gaps,
            "regulatory_notes": self.safe_get_list(parsed_data, "regulatory"),
            "current_stage": "market_intelligence_complete"
        }
    
    def _parse_unstructured_market_data(self, text: str) -> Dict:
        """Fallback parser for unstructured market data"""
        return {
            "market_size": {"description": "See analysis"},
            "competitors": [],
            "trends": [],
            "opportunities": [],
            "threats": [],
            "regulatory": []
        }
