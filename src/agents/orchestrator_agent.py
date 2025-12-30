# src/agents/orchestrator_agent.py
"""
Orchestrator Agent - Controls the overall pipeline flow
"""
from src.agents.base_agent import BaseAgent
from src.models.state import PipelineState
from typing import Dict, Any

class OrchestratorAgent(BaseAgent):
    """Manages the overall pipeline execution and decision-making""" 
    
    def should_iterate(self, state: PipelineState) -> bool:
        """
        Decide if another iteration is needed
        
        Args:
            state: Current pipeline state
            
        Returns:
            True if iteration needed
        """
        iteration_count = state.get("iteration_count", 0)
        max_iterations = 3
        
        if iteration_count >= max_iterations:
            self.logger.info("Max iterations reached")
            return False
        
        # Check quality score
        quality_score = state.get("quality_score")
        if quality_score is None:
            quality_score = 0
            
        if quality_score >= 80:
            self.logger.info(f"Quality threshold met: {quality_score}")
            return False
        
        # Check for critical gaps
        gaps = state.get("gaps_identified", [])
        critical_gaps = [g for g in gaps if "missing" in g.lower() or "incomplete" in g.lower()]
        
        if len(critical_gaps) > 3:
            self.logger.info(f"Critical gaps found: {len(critical_gaps)}, iterating")
            return True
        
        return False
    
    def create_prompt(self, state: PipelineState) -> str:
        """Orchestrator doesn't need prompts"""
        return ""
    
    def parse_response(self, response: str, state: PipelineState) -> Dict[str, Any]:
        """Orchestrator doesn't parse responses"""
        return {}