# ============================================================================
# FILE: src/models/state.py
# ============================================================================

from typing import TypedDict, List, Dict, Optional, Annotated
from datetime import datetime
import operator

class PipelineState(TypedDict):
    """Main state object passed through the pipeline"""
    
    # Input
    idea_text: str
    timestamp: str
    
    # Stage 1: Idea Analysis
    parsed_idea: Optional[Dict]
    core_problem: Optional[str]
    solution_hypothesis: Optional[str]
    target_audience: Optional[List[str]]
    assumptions: Optional[List[str]]
    
    # Stage 2: Empathy & Research
    personas: Annotated[List[Dict], operator.add]
    empathy_maps: Optional[Dict]
    pain_points: Annotated[List[str], operator.add]
    gain_creators: Annotated[List[str], operator.add]
    jobs_to_be_done: Optional[List[Dict]]
    
    # Stage 3: Market Intelligence
    market_analysis: Optional[Dict]
    competitors: Annotated[List[Dict], operator.add]
    market_size: Optional[Dict]
    industry_trends: Annotated[List[str], operator.add]
    market_gaps: Annotated[List[str], operator.add]
    regulatory_notes: Optional[List[str]]
    
    # Stage 4: Ideation
    solution_alternatives: Annotated[List[Dict], operator.add]
    feature_sets: Optional[List[Dict]]
    mvp_recommendations: Optional[Dict]
    value_proposition_variants: Annotated[List[str], operator.add]
    business_model_patterns: Optional[List[str]]
    
    # Stage 5: Simulation & Testing
    simulation_results: Optional[Dict]
    demand_forecast: Optional[Dict]
    willingness_to_pay: Optional[Dict]
    adoption_scenarios: Optional[Dict]
    
    # Stage 6: Financial Modeling
    cost_structure: Optional[Dict]
    revenue_projections: Optional[Dict]
    unit_economics: Optional[Dict]
    break_even_analysis: Optional[Dict]
    financial_scenarios: Optional[Dict]
    
    # Stage 7: Strategy & Planning
    go_to_market_strategy: Optional[Dict]
    channel_strategy: Optional[Dict]
    partnership_strategy: Optional[Dict]
    resource_plan: Optional[Dict]
    risk_assessment: Optional[Dict]
    
    # Stage 8: BMC Generation
    bmc_components: Optional[Dict]
    customer_segments: Optional[List[Dict]]
    value_propositions: Optional[List[Dict]]
    channels: Optional[List[Dict]]
    customer_relationships: Optional[List[Dict]]
    revenue_streams: Optional[List[Dict]]
    key_resources: Optional[List[Dict]]
    key_activities: Optional[List[Dict]]
    key_partnerships: Optional[List[Dict]]
    
    # Final Output
    final_bmc: Optional[Dict]
    bmc_visualization: Optional[str]
    
    # Validation & Quality
    validation_results: Optional[Dict]
    quality_score: Optional[float]
    gaps_identified: Annotated[List[str], operator.add]
    recommendations: Annotated[List[str], operator.add]
    
    # Metadata
    iteration_count: int
    current_stage: str
    errors: Annotated[List[str], operator.add]
    warnings: Annotated[List[str], operator.add]
    processing_time: Optional[float]


# ============================================================================
# FILE: src/models/schemas.py
# ============================================================================

from pydantic import BaseModel, Field
from typing import List, Optional, Dict
from datetime import datetime

class ParsedIdea(BaseModel):
    """Structured representation of a parsed idea"""
    core_problem: str
    solution: str
    target_audience: List[str]
    key_features: List[str]
    idea_type: str
    domain: List[str]
    assumptions: List[str]

class Persona(BaseModel):
    """User persona model"""
    name: str
    age_range: str
    occupation: str
    demographics: Dict[str, str]
    psychographics: Dict[str, str]
    goals: List[str]
    pain_points: List[str]
    behaviors: List[str]
    preferred_channels: List[str]

class EmpathyMap(BaseModel):
    """Empathy map for a persona"""
    persona_name: str
    says: List[str]
    thinks: List[str]
    does: List[str]
    feels: List[str]

class Competitor(BaseModel):
    """Competitor analysis"""
    name: str
    description: str
    strengths: List[str]
    weaknesses: List[str]
    market_position: str
    pricing_model: Optional[str]
    target_segments: List[str]

class MarketAnalysis(BaseModel):
    """Market intelligence summary"""
    market_size_usd: Optional[float]
    growth_rate: Optional[float]
    trends: List[str]
    drivers: List[str]
    barriers: List[str]
    opportunities: List[str]
    threats: List[str]

class ValueProposition(BaseModel):
    """Value proposition for a segment"""
    segment: str
    headline: str
    benefits: List[str]
    differentiation: List[str]
    proof_points: List[str]

class FinancialModel(BaseModel):
    """Financial projections"""
    time_horizon_months: int
    revenue_streams: Dict[str, float]
    cost_structure: Dict[str, float]
    break_even_month: Optional[int]
    unit_economics: Dict[str, float] 

class BusinessModelCanvas(BaseModel):
    """Complete Business Model Canvas"""
    customer_segments: List[Dict]
    value_propositions: List[Dict] 
    channels: List[Dict]
    customer_relationships: List[Dict]
    revenue_streams: List[Dict]
    key_resources: List[Dict]
    key_activities: List[Dict]
    key_partnerships: List[Dict]
    cost_structure: Dict
    created_at: datetime
    confidence_score: Optional[float]

class ValidationResult(BaseModel):
    """Validation results"""
    is_complete: bool
    completeness_score: float
    consistency_score: float
    quality_score: float
    gaps: List[str]
    warnings: List[str]
    recommendations: List[str]