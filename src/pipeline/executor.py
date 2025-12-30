# src/pipeline/executor.py
"""
Pipeline executor that runs the BMC generation pipeline
"""
from src.pipeline.graph_builder import PipelineGraphBuilder
from src.models.state import PipelineState
from datetime import datetime
from typing import Dict, Any
import logging
import json
import time

logger = logging.getLogger(__name__)


class PipelineExecutor:
    """Executes the BMC generation pipeline"""
    
    def __init__(self):
        self.builder = PipelineGraphBuilder()
        self.graph = self.builder.build_graph()
    
    def execute(self, idea_text: str) -> Dict[str, Any]:
        """
        Execute the pipeline for a business idea
        
        Args:
            idea_text: The business idea text
            
        Returns:
            Final state with BMC and all analysis
        """
        logger.info("=" * 80)
        logger.info("Starting BMC Generation Pipeline")
        logger.info("=" * 80)
        
        start_time = time.time()
        
        # Initialize state
        initial_state: PipelineState = {
            "idea_text": idea_text,
            "timestamp": datetime.now().isoformat(),
            "parsed_idea": None,
            "core_problem": None,
            "solution_hypothesis": None,
            "target_audience": [],
            "assumptions": [],
            "personas": [],
            "empathy_maps": None,
            "pain_points": [],
            "gain_creators": [],
            "jobs_to_be_done": None,
            "market_analysis": None,
            "competitors": [],
            "market_size": None,
            "industry_trends": [],
            "market_gaps": [],
            "regulatory_notes": None,
            "solution_alternatives": [],
            "feature_sets": None,
            "mvp_recommendations": None,
            "value_proposition_variants": [],
            "business_model_patterns": None,
            "simulation_results": None,
            "demand_forecast": None,
            "willingness_to_pay": None,
            "adoption_scenarios": None,
            "cost_structure": None,
            "revenue_projections": None,
            "unit_economics": None,
            "break_even_analysis": None,
            "financial_scenarios": None,
            "go_to_market_strategy": None,
            "channel_strategy": None,
            "partnership_strategy": None,
            "resource_plan": None,
            "risk_assessment": None,
            "bmc_components": None,
            "customer_segments": None,
            "value_propositions": None,
            "channels": None,
            "customer_relationships": None,
            "revenue_streams": None,
            "key_resources": None,
            "key_activities": None,
            "key_partnerships": None,
            "final_bmc": None,
            "bmc_visualization": None,
            "validation_results": None,
            "quality_score": None,
            "gaps_identified": [],
            "recommendations": [],
            "iteration_count": 0,
            "current_stage": "initialized",
            "errors": [],
            "warnings": [],
            "processing_time": None
        }
        
        try:
            # Execute the graph
            logger.info(f"Processing idea: {idea_text[:100]}...")
            final_state = self.graph.invoke(
                initial_state,
                config={"recursion_limit": 50}
            )
            
            # Calculate processing time
            processing_time = time.time() - start_time
            final_state["processing_time"] = processing_time
            
            logger.info("=" * 80)
            logger.info(f"Pipeline completed in {processing_time:.2f} seconds")
            quality_score = final_state.get('quality_score')
            if quality_score is None:
                quality_score = 0.0
            logger.info(f"Quality Score: {quality_score:.1f}/100")
            logger.info(f"Iterations: {final_state.get('iteration_count', 0)}")
            logger.info("=" * 80)
            
            return final_state
            
        except Exception as e:
            logger.error(f"Pipeline execution failed: {e}", exc_info=True)
            raise
    
    def save_results(self, state: Dict[str, Any], output_path: str):
        """
        Save pipeline results to file
        
        Args:
            state: Final pipeline state
            output_path: Path to save results
        """
        # Create output dictionary with key results
        output = {
            "metadata": {
                "timestamp": state.get("timestamp"),
                "processing_time": state.get("processing_time"),
                "quality_score": state.get("quality_score"),
                "iterations": state.get("iteration_count")
            },
            "idea": {
                "original": state.get("idea_text"),
                "parsed": state.get("parsed_idea")
            },
            "business_model_canvas": state.get("final_bmc"),
            "validation": state.get("validation_results"),
            "market_analysis": state.get("market_analysis"),
            "financial_projections": {
                "unit_economics": state.get("unit_economics"),
                "revenue_projections": state.get("revenue_projections"),
                "break_even": state.get("break_even_analysis")
            },
            "recommendations": state.get("recommendations", []),
            "errors": state.get("errors", []),
            "warnings": state.get("warnings", [])
        }
        
        with open(output_path, 'w') as f:
            json.dump(output, f, indent=2)
        
        logger.info(f"Results saved to {output_path}")