# src/agents/empathy_research_agent.py
"""
Empathy & Research Agent - Creates personas and empathy maps
"""
from src.agents.base_agent import BaseAgent
from src.models.state import PipelineState
from src.utils.prompt_templates import PromptTemplates
from typing import Dict, Any, List

class EmpathyResearchAgent(BaseAgent):
    """Creates user personas and empathy maps using design thinking"""
     
    def create_prompt(self, state: PipelineState) -> str:
        """Create prompt for persona generation"""
        parsed_idea = state.get("parsed_idea", {})
        
        target_audience = state.get("target_audience", [])
        if isinstance(target_audience, list):
            target_audience_str = ", ".join([str(item) for item in target_audience])
        else:
            target_audience_str = str(target_audience)
            
        return PromptTemplates.EMPATHY_RESEARCH.format(
            idea_summary=state.get("solution_hypothesis", ""),
            target_audience=target_audience_str
        )
    
    def parse_response(self, response: str, state: PipelineState) -> Dict[str, Any]:
        """Parse personas and empathy maps from response"""
        parsed_data = self.extract_json_from_response(response)
        self.logger.info(f"DEBUG: Parsed keys: {list(parsed_data.keys())}")
        
        personas = self.safe_get_list(parsed_data, "personas")
        empathy_maps = self.safe_get_dict(parsed_data, "empathy_maps")
        status_quo = self.safe_get_dict(parsed_data, "status_quo")
        
        # Extract pain points and gains from all personas
        all_pain_points = []
        all_gain_creators = []
        jobs_to_be_done = []
        existing_solutions = []
        
        for persona in personas:
            all_pain_points.extend(persona.get("pain_points", []))
            all_gain_creators.extend(persona.get("goals", []))
            
            # Collect existing solutions/workarounds
            current_solutions = persona.get("current_behaviors", persona.get("solutions_used", []))
            if isinstance(current_solutions, list):
                existing_solutions.extend(current_solutions)
            elif isinstance(current_solutions, str):
                existing_solutions.append(current_solutions)
            
            # Create jobs-to-be-done from persona
            jtbd = {
                "persona": persona.get("name", "Unknown"),
                "functional_jobs": persona.get("goals", [])[:3],
                "emotional_jobs": [
                    f"Feel {emotion}" 
                    for emotion in persona.get("emotions", ["confident", "satisfied"])
                ]
            }
            jobs_to_be_done.append(jtbd)
        
        return {
            "personas": personas,
            "empathy_maps": empathy_maps,
            "status_quo": status_quo,
            "existing_solutions": existing_solutions,
            "pain_points": all_pain_points,
            "gain_creators": all_gain_creators,
            "jobs_to_be_done": jobs_to_be_done,
            "current_stage": "empathy_research_complete"
        }
