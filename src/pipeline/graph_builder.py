# src/pipeline/graph_builder.py
"""
LangGraph pipeline builder for the BMC generation pipeline
"""
from langgraph.graph import StateGraph, END
from src.models.state import PipelineState
from src.agents.idea_analyzer_agent import IdeaAnalyzerAgent
from src.agents.empathy_research_agent import EmpathyResearchAgent
from src.agents.market_intelligence_agent import MarketIntelligenceAgent
from src.agents.ideation_agent import IdeationAgent
from src.agents.simulation_agent import SimulationAgent
from src.agents.financial_agent import FinancialAgent
from src.agents.strategy_agent import StrategyAgent
from src.agents.bmc_agent import BMCAgent
from src.agents.validation_agent import ValidationAgent
from src.agents.orchestrator_agent import OrchestratorAgent
from src.utils.model_loader import model_loader
from src.utils.output_saver import output_saver
from config.settings import settings
from typing import Dict, Any
import logging

logger = logging.getLogger(__name__)


class PipelineGraphBuilder:
    """Builds the LangGraph pipeline for BMC generation"""
    
    def __init__(self):
        self.agents = self._initialize_agents()
        self.orchestrator = OrchestratorAgent(
            name="orchestrator",
            llm=model_loader.get_model_for_agent("orchestrator")
        )
    
    def _initialize_agents(self) -> Dict[str, Any]:
        """Initialize all agents with appropriate models"""
        logger.info("Initializing agents...")
        
        agents = {
            "idea_analyzer": IdeaAnalyzerAgent(
                name="idea_analyzer",
                llm=model_loader.get_model_for_agent("idea_analyzer")
            ),
            "empathy_research": EmpathyResearchAgent(
                name="empathy_research",
                llm=model_loader.get_model_for_agent("empathy_research")
            ),
            "market_intelligence": MarketIntelligenceAgent(
                name="market_intelligence",
                llm=model_loader.get_model_for_agent("market_intelligence")
            ),
            "ideation": IdeationAgent(
                name="ideation",
                llm=model_loader.get_model_for_agent("ideation")
            ),
            "simulation": SimulationAgent(
                name="simulation",
                llm=model_loader.get_model_for_agent("simulation")
            ),
            "financial": FinancialAgent(
                name="financial",
                llm=None  # Deterministic
            ),
            "strategy": StrategyAgent(
                name="strategy",
                llm=model_loader.get_model_for_agent("strategy_planning")
            ),
            "bmc": BMCAgent(
                name="bmc",
                llm=model_loader.get_model_for_agent("bmc")
            ),
            "validation": ValidationAgent(
                name="validation",
                llm=model_loader.get_model_for_agent("validation")
            )
        }
        
        logger.info(f"Initialized {len(agents)} agents")
        return agents
    
    def build_graph(self) -> StateGraph:
        """
        Build the complete pipeline graph
        
        Returns:
            Compiled StateGraph
        """
        # Create the graph
        workflow = StateGraph(PipelineState)
        
        # Add all agent nodes
        workflow.add_node("idea_analyzer", self._create_node_function("idea_analyzer"))
        workflow.add_node("empathy_research", self._create_node_function("empathy_research"))
        workflow.add_node("market_intelligence", self._create_node_function("market_intelligence"))
        workflow.add_node("ideation", self._create_node_function("ideation"))
        workflow.add_node("simulation", self._create_node_function("simulation"))
        workflow.add_node("financial", self._create_node_function("financial"))
        workflow.add_node("strategy", self._create_node_function("strategy"))
        workflow.add_node("bmc", self._create_node_function("bmc"))
        workflow.add_node("validation", self._create_node_function("validation"))
        
        # Define the workflow
        # Stage 1: Idea Analysis
        workflow.set_entry_point("idea_analyzer")
        
        # Stage 2: Parallel research
        workflow.add_edge("idea_analyzer", "empathy_research")
        workflow.add_edge("empathy_research", "market_intelligence")
        
        # Stage 3: Ideation
        workflow.add_edge("market_intelligence", "ideation")
        
        # Stage 4: Parallel analysis
        workflow.add_edge("ideation", "simulation")
        workflow.add_edge("simulation", "financial")
        
        # Stage 5: Strategy
        workflow.add_edge("financial", "strategy")
        
        # Stage 6: BMC Generation
        workflow.add_edge("strategy", "bmc")
        
        # Stage 7: Validation
        workflow.add_edge("bmc", "validation")
        
        # Stage 8: Decision point - iterate or finish
        workflow.add_conditional_edges(
            "validation",
            self._should_continue,
            {
                "iterate": "empathy_research",  # Go back to refine
                "complete": END
            }
        )
        
        # Compile the graph
        compiled_graph = workflow.compile()
        
        logger.info("Pipeline graph built successfully")
        return compiled_graph
    
    def _create_node_function(self, agent_name: str):
        """
        Create a node function for an agent
        
        Args:
            agent_name: Name of the agent
            
        Returns:
            Function that executes the agent
        """
        def node_function(state: PipelineState) -> Dict[str, Any]:
            """Node function that executes the agent"""
            agent = self.agents[agent_name]
            logger.info(f"Executing {agent_name}...")
            
            try:
                result = agent.execute(state)
                logger.info(f"Completed {agent_name}")
                
                # Save stage output
                try:
                    output_saver.save_stage_output(agent_name, result)
                except Exception as save_error:
                    logger.warning(f"Failed to save stage output for {agent_name}: {save_error}")
                    
                return result
            except Exception as e:
                logger.error(f"Error in {agent_name}: {e}", exc_info=True)
                return {
                    "errors": [f"{agent_name}: {str(e)}"],
                    "current_stage": f"{agent_name}_failed"
                }
        
        return node_function
    
    def _should_continue(self, state: PipelineState) -> str:
        """
        Decide whether to iterate or complete
        
        Args:
            state: Current pipeline state
            
        Returns:
            "iterate" or "complete"
        """
        # Increment iteration count
        current_iteration = state.get("iteration_count", 0)
        state["iteration_count"] = current_iteration + 1
        
        # Check if we should iterate
        if self.orchestrator.should_iterate(state):
            logger.info(f"Iteration {state['iteration_count']}: Quality needs improvement")
            return "iterate"
        else:
            logger.info("Pipeline complete")
            return "complete"
