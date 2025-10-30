import os
from google.adk.agents import LlmAgent, SequentialAgent
from google.adk.tools import google_search

try:
    from dotenv import load_dotenv
    # Load environment variables from .env file (for local running)
    load_dotenv()
    MODEL_NAME = os.environ.get("GOOGLE_GENAI_MODEL", "gemini-2.0-flash")
except ImportError:
    # Fallback if python-dotenv is not installed
    print("Warning: python-dotenv not installed. Using default model.")
    MODEL_NAME = "gemini-2.0-flash"

# NOTE: You will need to consolidate all instructions (from both original files)
# into a single location, like 'instructions.py', and adjust the imports below.
# Placeholder imports for all required instructions:
from instructions import (
    MARKET_ANALYSIS_AGENT_INSTRUCTIONS,
    COMPETITOR_ANALYSIS_AGENT_INSTRUCTIONS,
    CUSTOMER_PROFILE_AGENT_INSTRUCTIONS,
    SWOT_RECOMMENDATION_AGENT_INSTRUCTIONS,
    MARKET_RESEARCH_ORCHESTRATOR_INSTRUCTION, # The orchestrator for market research
    FEATURE_ANALYSIS_AGENT_INSTRUCTIONS,
    PRODUCT_ORCHESTRATOR_INSTRUCTIONS # The root orchestrator
)

# ==============================================================================
# 1. MARKET RESEARCH SUB-AGENTS (The internal steps)
# ==============================================================================

# Agent 1: Market Analysis
market_analysis_agent = LlmAgent(
    name="MarketAnalysis",
    model=MODEL_NAME,
    description="Analyzes overall market size, trends, and segments.",
    instruction=MARKET_ANALYSIS_AGENT_INSTRUCTIONS,
    tools=[google_search],
    output_key="market_analysis_summary" # Saves detailed market data
)

# Agent 2: Competitor Analysis
competitor_analysis_agent = LlmAgent(
    name="CompetitorAnalysis",
    model=MODEL_NAME,
    description="Identifies and researches key competitors, pricing, and strategies.",
    instruction=COMPETITOR_ANALYSIS_AGENT_INSTRUCTIONS,
    tools=[google_search],
    output_key="competitor_analysis_summary" # Saves detailed competitor data
)

# Agent 3: Customer Profile
customer_profile_agent = LlmAgent(
    name="CustomerProfile",
    model=MODEL_NAME,
    description="Defines the target audience and creates detailed customer personas.",
    instruction=CUSTOMER_PROFILE_AGENT_INSTRUCTIONS,
    tools=[google_search],
    output_key="customer_profile_summary" # Saves detailed customer data
)

# Agent 4: SWOT & Recommendation
swot_recommendation_agent = LlmAgent(
    name="SwotRecommendation",
    model=MODEL_NAME,
    description="Synthesizes all research into a SWOT analysis and a final strategic recommendation.",
    instruction=SWOT_RECOMMENDATION_AGENT_INSTRUCTIONS,
    tools=[google_search],
    output_key="final_report_summary" # This is the main output of the inner loop
)


# ==============================================================================
# 2. MARKET RESEARCH ORCHESTRATOR (Sub-Agent 1 of the Root Agent)
# ==============================================================================

MarketResearchOrchestrator = SequentialAgent(
    name="DetailedMarketResearchAgent", # Renamed slightly for clarity in the hierarchy
    description=MARKET_RESEARCH_ORCHESTRATOR_INSTRUCTION,
    sub_agents=[
        market_analysis_agent,
        competitor_analysis_agent,
        customer_profile_agent,
        swot_recommendation_agent,
    ]
    # NOTE: Since this is a SequentialAgent, it passes the *full state*
    # (including final_report_summary) to the next agent in the root orchestrator.
)


# ==============================================================================
# 3. FEATURE ANALYSIS AGENT (Sub-Agent 2 of the Root Agent)
# ==============================================================================

feature_analysis_agent = LlmAgent(
    name="FeatureAnalysisAgent",
    model=MODEL_NAME,
    description="Evaluates a product idea based on the comprehensive market data and defines the Minimum Viable Product (MVP).",
    instruction=FEATURE_ANALYSIS_AGENT_INSTRUCTIONS,
    tools=[google_search],
    # This agent automatically receives the result of the previous orchestrator's run,
    # including the critical 'final_report_summary', as input context.
    output_key="feature_analysis_summary" # Saves the MVP definition
)


# ==============================================================================
# 4. PRODUCT ANALYSIS ORCHESTRATOR (The Root Agent)
# ==============================================================================

product_orchestrator = SequentialAgent(
    name="ProductAnalysisRootAgent",
    description=PRODUCT_ORCHESTRATOR_INSTRUCTIONS,
    sub_agents=[
        MarketResearchOrchestrator, # Step 1: Deep Dive Market Research
        feature_analysis_agent,     # Step 2: Feature Analysis/MVP Definition based on Step 1
    ]
)

# Set the orchestrator as the root entry point for the agent system
root_agent = MarketResearchOrchestrator
