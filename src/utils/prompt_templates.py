# ============================================================================
# FILE: src/utils/prompt_templates.py
# ============================================================================

class PromptTemplates:
    """Collection of prompt templates for agents"""
    
    IDEA_ANALYZER = """You are an expert at analyzing business ideas and extracting structured information.

Given the following business idea, extract and structure the key information:

IDEA:
{idea_text}

Provide a structured analysis with:
1. Core Problem: What problem does this solve? 
2. Solution: What is the proposed solution?
3. Target Audience: Who are the potential customers?
4. Key Features: What are the main features/capabilities?
5. Idea Type: (e.g., mobile app, web platform, physical product, service)
6. Domain: What industry/domain does this belong to?
7. Assumptions: What assumptions is this idea based on?

Respond with clear, structured JSON format using exactly these keys: "core_problem", "solution", "target_audience", "key_features", "idea_type", "domain", "assumptions"."""

    EMPATHY_RESEARCH = """You are a design thinking expert specializing in user empathy and persona development.

Based on this business idea and target audience:

IDEA: {idea_summary}
TARGET AUDIENCE: {target_audience}

Create 3-5 detailed user personas including:
- Demographics (age, occupation, location, income level)
- Psychographics (values, motivations, lifestyle)
- Goals and aspirations
- Pain points and challenges
- Current behaviors and solutions they use (What are they doing without this solution? Manual workarounds, spreadsheets, etc.)
- Preferred communication channels

For each persona, also create:
1. An empathy map showing what they:
   - Say (quotes, concerns they express)
   - Think (what they're thinking, worries)
   - Do (actions, behaviors)
   - Feel (emotions, frustrations)

2. A "Status Quo" analysis:
   - Existing alternatives: What tools or processes are they using right now?
   - Frictions: What are the specific pains or inefficiencies in their current approach?

Make the personas realistic and based on actual user research patterns.
Respond in JSON format using exactly these keys: "personas" (list), "empathy_maps" (dict), "status_quo" (dict)."""

    MARKET_INTELLIGENCE = """You are a market research analyst with expertise in competitive intelligence and market analysis.

Research and analyze the market for this business idea:

IDEA: {idea_summary}
DOMAIN: {domain}

Provide comprehensive analysis including:

1. Market Size and Growth
   - Total addressable market (TAM)
   - Serviceable addressable market (SAM)
   - Growth rate and trends

2. Competitive Landscape
   - Direct competitors (at least 3-5)
   - Indirect competitors
   - Competitive advantages and disadvantages
   - Market positioning opportunities

3. Industry Trends
   - Key trends driving the market
   - Emerging technologies or approaches
   - Regulatory changes

4. Market Opportunities
   - Underserved segments
   - Geographic opportunities
   - Timing advantages

Use web search to find current, accurate market data.
Respond in JSON format using exactly these keys: "market_size" (dict), "growth_rate" (str), "trends" (list), "opportunities" (list), "competitors" (list), "regulatory" (list)."""

    IDEATION = """You are a creative innovation strategist specializing in solution ideation.

Given this validated problem and market context:

PROBLEM: {problem}
MARKET CONTEXT: {market_context}
USER NEEDS: {user_needs}

Generate multiple solution alternatives using:

1. Core Solution Variations (3-5 different approaches)
2. Feature Sets for each variation
3. MVP Recommendations (what to build first)
4. Value Proposition Options for different segments
5. Business Model Patterns to consider:
   - Subscription
   - Freemium
   - Marketplace
   - Transaction-based
   - Enterprise licensing
   - Other creative models

Apply SCAMPER technique (Substitute, Combine, Adapt, Modify, Put to other uses, Eliminate, Reverse) to generate creative variations.
Respond in JSON format using exactly these keys: "solution_alternatives" (list), "feature_sets" (list), "mvp_recommendations" (dict), "value_propositions" (list), "business_models" (list)."""

    SIMULATION_PARAMS = """Based on this business model and market analysis:

BUSINESS MODEL: {business_model}
MARKET DATA: {market_data}
TARGET SEGMENTS: {segments}

Generate realistic parameters for market simulation:

1. Customer Segments (for each segment):
   - Segment size
   - Adoption rate distribution
   - Price sensitivity
   - Willingness to pay (mean and std dev)

2. Demand Parameters:
   - Innovation adoption type (innovators %, early adopters %, etc.)
   - Diffusion rate (p and q parameters for Bass model)
   - Seasonal factors
   - Market saturation point

3. Competitive Dynamics:
   - Competitive pressure factor
   - Market entry barriers
   - Switching costs

Output as structured JSON for simulation input using exactly these keys: "customer_segments" (list), "demand_parameters" (dict), "competitive_dynamics" (dict)."""

    STRATEGY_PLANNING = """You are a strategic business planning consultant.

Develop comprehensive go-to-market and operational strategies:

BUSINESS MODEL: {business_model}
MARKET ANALYSIS: {market_analysis}
RESOURCES AVAILABLE: {resources}

Create strategies for:

1. Go-to-Market Strategy
   - Target segment prioritization
   - Market entry approach
   - Positioning and messaging
   - Launch timeline

2. Channel Strategy
   - Channel selection for each customer journey stage
   - Channel partner identification
   - Omnichannel integration

3. Partnership Strategy
   - Strategic partners needed
   - Supplier relationships
   - Technology partners
   - Distribution partners

4. Resource Planning
   - Critical resources needed
   - Build vs buy decisions
   - Team composition
   - Technology stack

5. Risk Management
   - Key risks identified
   - Mitigation strategies
   - Contingency plans

Respond in JSON format using exactly these keys: "go_to_market_strategy" (dict), "channel_strategy" (dict), "partnership_strategy" (dict), "resource_plan" (dict), "risk_assessment" (dict)."""

    BMC_GENERATION = """You are an expert in Business Model Canvas creation and business model design.

Synthesize all the research and analysis into a complete Business Model Canvas:

INPUTS:
- Idea Analysis: {idea_analysis}
- Personas: {personas}
- Market Analysis: {market_analysis}
- Solutions: {solutions}
- Financial Model: {financial_model}
- Strategy: {strategy}

Generate a complete Business Model Canvas with detailed, specific information for each component:

1. Customer Segments (specific, prioritized segments)
2. Value Propositions (for each segment)
3. Channels (across customer journey phases)
4. Customer Relationships (acquisition, retention strategies)
5. Revenue Streams (pricing models, monetization)
6. Key Resources (physical, intellectual, human, financial)
7. Key Activities (critical operations)
8. Key Partnerships (strategic partners)
9. Cost Structure (fixed and variable costs)

Ensure internal consistency and strategic alignment across all components.
Respond in JSON format using exactly these keys: "customer_segments" (list), "value_propositions" (list), "channels" (list), "customer_relationships" (list), "revenue_streams" (list), "key_resources" (list), "key_activities" (list), "key_partnerships" (list), "cost_structure" (dict)."""

    VALIDATION = """You are a business model validation expert and quality assurance specialist.

Review this Business Model Canvas for completeness, consistency, and quality:

BUSINESS MODEL CANVAS:
{bmc}

SUPPORTING DATA:
{supporting_data}

Perform comprehensive validation:

1. Completeness Check
   - Are all 9 components filled with sufficient detail?
   - Are there missing critical elements?

2. Consistency Check
   - Do value propositions align with customer segments?
   - Do revenue streams match the value delivery?
   - Are costs aligned with activities and resources?
   - Do channels match customer preferences?

3. Quality Assessment
   - Is the BMC specific enough (not generic)?
   - Are assumptions realistic?
   - Is differentiation clear?
   - Are metrics and numbers credible?

4. Risk Assessment
   - What are the critical assumptions that need validation?
   - What are the biggest risks?
   - What could make this fail?

Provide:
- Overall quality score (0-100)
- Completeness score (0-100)
- Consistency score (0-100)
- List of gaps and issues
- Prioritized recommendations for improvement

Respond in JSON format using exactly these keys: "quality_score" (int), "completeness_score" (int), "consistency_score" (int), "gaps" (list), "recommendations" (list), "is_complete" (bool)."""
