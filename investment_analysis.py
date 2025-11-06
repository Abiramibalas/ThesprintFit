# """
# Enhanced Investment Analysis System with Agent Architecture
# Implements the agent model and scoring mechanism based on TheSprintFit requirements
# """

# import logging
# import openai
# import json
# import re
# import os
# from pydantic import BaseModel
# from typing import List, Dict, Any, Optional, Union
# from typing_extensions import Annotated
# from pydantic import BaseModel, Field
# from datetime import datetime
# import concurrent.futures
# from concurrent.futures import ThreadPoolExecutor
# # LangGraph and LangChain imports
# from langchain_openai import ChatOpenAI
# from langchain.schema import SystemMessage, HumanMessage
# from langgraph.graph import StateGraph, END
# import operator

# # Import prompts
# try:
#     from prompts import (
#         PITCH_DECK_EXTRACTION_PROMPT, 
#         EXTERNAL_DATA_VALIDATION_PROMPT,
#         SIGNAL_STRENGTH_PROMPT,
#         INNOVATION_INDEX_PROMPT,
#         MARKET_PULSE_PROMPT,
#         THESIS_MATCHING_PROMPT,
#         INVESTMENT_SUMMARY_PROMPT,
#         FINANCIAL_VIABILITY_PROMPT
#     )
# except ImportError:
#     # Define minimal prompts in case the prompts.py file is missing
#     logger = logging.getLogger(__name__)
#     logger.warning("Could not import prompts.py, using minimal default prompts")
#     PITCH_DECK_EXTRACTION_PROMPT = "Extract structured data from the pitch deck."
#     EXTERNAL_DATA_VALIDATION_PROMPT = "Validate the pitch deck data against external sources."
#     SIGNAL_STRENGTH_PROMPT = "Evaluate the signal strength of the pitch deck."
#     INNOVATION_INDEX_PROMPT = "Evaluate the innovation index of the pitch deck."
#     MARKET_PULSE_PROMPT = "Evaluate the market pulse of the pitch deck."
#     THESIS_MATCHING_PROMPT = "Match the pitch deck against the investor thesis."
#     INVESTMENT_SUMMARY_PROMPT = "Generate an investment summary."

# # Configure logging
# logger = logging.getLogger(__name__)

# # State Model for LangGraph
# # class InvestmentAnalysisState(BaseModel):
# #     # ID and basic info
# #     startup_name: str = "Unknown Startup"
# #     investor_data: Dict[str, Any] = {}
# #     s3_url: str = ""
    
# #     # Raw data
# #     extracted_text: str = ""
    
# #     # Structured data from pitch deck
# #     structured_pitch_analysis: Dict[str, Any] = {}
    
# #     # External validation data
# #     external_validation_data: Dict[str, Any] = {}
    
# #     # Component scores
# #     signal_strength: Dict[str, Any] = {}
# #     innovation_index: Dict[str, Any] = {}
# #     market_pulse: Dict[str, Any] = {}
    
# #     # Thesis matching data
# #     thesis_matching_data: Dict[str, Any] = {}
    
# #     # Agent completion tracking
# #     completed_agents: Dict[str, bool] = Field(default_factory=dict)
    
# #     # Missing data flags
# #     missing_data_flags: Dict[str, bool] = Field(default_factory=dict)

# #     # Final results
# #     thesis_fit_score: float = 0.0
# #     executive_summary: Dict[str, Any] = {}
# #     market_fit_score: Dict[str, Any] = Field(default_factory=dict)
# #     traction_score: Dict[str, Any] = Field(default_factory=dict)
# #     tech_maturity_score: Dict[str, Any] = Field(default_factory=dict)
# #     team_strength_score: Dict[str, Any] = Field(default_factory=dict)
# #     financial_viability_score: Dict[str, Any] = Field(default_factory=dict)

# class InvestmentAnalysisState(BaseModel):
#     """State model for the investment analysis workflow with support for parallel processing."""
    
#     #######################################
#     # Initial Information (always present)
#     #######################################
#     startup_name: str = "Unknown Startup"
#     investor_data: Dict[str, Any] = Field(default_factory=dict)
#     s3_url: str = ""
#     extracted_text: str = ""
    
#     #######################################
#     # Early Processing (sequential)
#     #######################################
#     # Structured data from pitch deck
#     structured_pitch_analysis: Dict[str, Any] = Field(default_factory=dict)
    
#     # External validation data
#     external_validation_data: Dict[str, Any] = Field(default_factory=dict)
    
#     #######################################
#     # Parallel Evaluation Components
#     #######################################
#     # Signal Strength (problem validation)
#     signal_strength: Dict[str, Any] = Field(default_factory=dict)
    
#     # Innovation Index (tech & solution)
#     innovation_index: Dict[str, Any] = Field(default_factory=dict)
    
#     # Market Pulse (market opportunity)
#     market_pulse: Dict[str, Any] = Field(default_factory=dict)
    
#     # Financial Viability
#     financial_viability_score: Dict[str, Any] = Field(default_factory=dict)
    
#     #######################################
#     # Later Processing (sequential)
#     #######################################
#     # Thesis matching data
#     thesis_matching_data: Dict[str, Any] = Field(default_factory=dict)
    
#     # Final thesis fit score
#     thesis_fit_score: float = 0.0
    
#     # Executive summary
#     executive_summary: Dict[str, Any] = Field(default_factory=dict)
    
#     #######################################
#     # Component Scores (derived/legacy)
#     #######################################
#     market_fit_score: Dict[str, Any] = Field(default_factory=dict)
#     traction_score: Dict[str, Any] = Field(default_factory=dict)
#     tech_maturity_score: Dict[str, Any] = Field(default_factory=dict)
#     team_strength_score: Dict[str, Any] = Field(default_factory=dict)
    
#     #######################################
#     # Tracking Information
#     #######################################
#     # Agent completion tracking
#     completed_agents: Dict[str, bool] = Field(default_factory=dict)
    
#     # Missing data flags
#     missing_data_flags: Dict[str, bool] = Field(default_factory=dict)
    
#     # Processing metadata
#     process_start_time: Optional[datetime] = None
#     process_end_time: Optional[datetime] = None
    
#     # Error tracking
#     errors: Dict[str, str] = Field(default_factory=dict)
    
#     def mark_agent_complete(self, agent_name: str) -> None:
#         """Helper method to mark an agent as complete"""
#         if not self.completed_agents:
#             self.completed_agents = {}
#         self.completed_agents[agent_name] = True

#     def add_error(self, component: str, error_message: str) -> None:
#         """Helper method to track errors in processing"""
#         if not self.errors:
#             self.errors = {}
#         self.errors[component] = error_message

#     def all_evaluations_complete(self) -> bool:
#         """Check if all parallel evaluations are complete"""
#         required = ["signal_strength", "innovation_index", "market_pulse", "financial_viability"]
#         if not self.completed_agents:
#             return False
#         return all(self.completed_agents.get(r, False) for r in required)

# # Initialize LangChain model
# def get_llm():
#     """Returns the language model to be used for all agents"""
#     return ChatOpenAI(model="gpt-4o", openai_api_key=os.getenv("OPENAI_API_KEY"))

# def safe_update_dict(original_dict, updates):
#     """Safely update a dictionary by creating a copy first."""
#     if original_dict is None:
#         return updates
#     result = original_dict.copy()
#     result.update(updates)
#     return result

# def attempt_manual_extraction(text, partial_json=None):
#     """
#     Attempt to manually extract structured data when JSON parsing fails.
    
#     Args:
#         text (str or bytes): Input text to extract data from.
#         partial_json (str, optional): Additional context for extraction.
    
#     Returns:
#         dict: Structured data containing score, label, explanation, strengths, and weaknesses.
#     """
    
#     # Ensure the input text is properly decoded
#     if isinstance(text, bytes):
#         try:
#             text = text.decode('utf-8')
#         except UnicodeDecodeError:
#             logger.warning("UTF-8 decoding failed. Attempting fallback decoding.")
#             try:
#                 text = text.decode('windows-1252', errors='replace')
#             except Exception as e:
#                 logger.error(f"Fallback decoding also failed: {str(e)}")
#                 return {
#                     "score": 50,
#                     "label": "Moderate",
#                     "explanation": "Failed to decode input text, using default values",
#                     "strengths": [],
#                     "weaknesses": []
#                 }
    
#     # Check for relevance to innovation index
#     if "innovation" in text.lower() or (partial_json and "innovation" in partial_json.lower()):
#         try:
#             # Extract score
#             score_match = re.search(r'(?:score|rating)[\s:]*["\']?(\d+)', text)
#             score = int(score_match.group(1)) if score_match else 50  # Default score
            
#             # Extract label (High/Moderate/Low)
#             label_match = re.search(r'(?:label|rating|level)[\s:]*["\']?(High|Moderate|Low)', text, re.IGNORECASE)
#             label = label_match.group(1).capitalize() if label_match else "Moderate"  # Default label
            
#             # Extract explanation
#             explanation_match = re.search(r'explanation[\s:]*["\']?([^"\']+)', text)
#             explanation = explanation_match.group(1).strip() if explanation_match else None
            
#             if not explanation:
#                 # Fallback: Find a sentence containing 'innovation'
#                 sentences = re.split(r'[.!?]+', text)
#                 for sentence in sentences:
#                     if 'innovation' in sentence.lower():
#                         explanation = sentence.strip()
#                         break
#                 explanation = explanation or "Manually extracted from response"
            
#             # Extract strengths
#             strengths_section = re.search(
#                 r'(?:strengths|key\s+strengths)[:\s]*(.*?)(?:weaknesses|concerns|main\s+concerns|$)', 
#                 text, re.IGNORECASE | re.DOTALL
#             )
#             strengths_text = strengths_section.group(1) if strengths_section else ""
#             strengths = extract_list_items(strengths_text)[:3]  # Limit to 3 items
            
#             # Extract weaknesses
#             weaknesses_section = re.search(
#                 r'(?:weaknesses|concerns|main\s+concerns)[:\s]*(.*?)(?:overall|judgment|$)', 
#                 text, re.IGNORECASE | re.DOTALL
#             )
#             weaknesses_text = weaknesses_section.group(1) if weaknesses_section else ""
#             weaknesses = extract_list_items(weaknesses_text)[:3]  # Limit to 3 items
            
#             return {
#                 "score": score,
#                 "label": label,
#                 "explanation": explanation,
#                 "strengths": strengths,
#                 "weaknesses": weaknesses
#             }
        
#         except Exception as e:
#             logger.error(f"[ERROR] Manual extraction failed: {str(e)}")
    
#     # Default structure if specific extraction fails
#     return {
#         "score": 50,
#         "label": "Moderate",
#         "explanation": "Could not parse complete data, using default values",
#         "strengths": [],
#         "weaknesses": []
#     }

# def extract_list_items(section_text):
#     """
#     Helper function to extract list items from a section of text.
    
#     Args:
#         section_text (str): Text containing potential list items.
    
#     Returns:
#         list: Extracted list items.
#     """
#     # Look for bulleted or numbered lists
#     items = re.findall(r'(?:\*|\d+\.)\s*([^\*\d\n]+)', section_text)
    
#     if items:
#         return [item.strip() for item in items if len(item.strip()) > 10]
    
#     # Fallback: Split by sentences if no list format is found
#     return [sentence.strip() for sentence in re.split(r'[.!?]+', section_text) if len(sentence.strip()) > 10]


# def extract_json_from_text(text):
#     """Extract JSON object from a text response and handle special characters."""
#     try:
#         # First try to extract JSON from code blocks
#         json_match = re.search(r"```(?:json)?\n([\s\S]*?)\n```", text)
        
#         if not json_match:
#             # Fallback to looking for JSON objects with balanced braces
#             pattern = r'(\{(?:[^{}]|(?:\{(?:[^{}]|(?:\{[^{}]*\}))*\}))*\})'
#             json_match = re.search(pattern, text)
            
#         if json_match:
#             raw_json = json_match.group(1)
            
#             # Clean common formatting issues
#             raw_json = raw_json.replace('"', '"').replace('"', '"')  # Replace smart quotes
#             raw_json = raw_json.replace(''', "'").replace(''', "'")  # Replace smart apostrophes
#             raw_json = raw_json.replace('isn"t', "isn't")
            
#             # Fix apostrophes before replacing quotes
#             raw_json = re.sub(r'(\w+)"s', r'\1\'s', raw_json)
#             raw_json = re.sub(r'([^"])(\w+)"s([^"])', r'\1\2\'s\3', raw_json)
            
#             # Fix possessive forms
#             raw_json = raw_json.replace('investor"s', 'investor\'s')
#             raw_json = raw_json.replace('company"s', 'company\'s')
#             raw_json = raw_json.replace('product"s', 'product\'s')
#             raw_json = raw_json.replace('startup"s', 'startup\'s')
            
#             # Single to double quotes
#             raw_json = raw_json.replace("'", '"')
            
#             # Quote keys without quotes
#             raw_json = re.sub(r'(\w+)\s*:', r'"\1":', raw_json)
            
#             # Fix trailing commas
#             raw_json = re.sub(r',\s*}', '}', raw_json)
#             raw_json = re.sub(r',\s*]', ']', raw_json)
            
#             # Final apostrophe cleanup
#             raw_json = raw_json.replace('"s ', "\'s ")
#             raw_json = raw_json.replace('"s,', "\'s,")
#             raw_json = raw_json.replace('"s"', "\'s\"")
            
#             if "Innovation Index" in text or "innovation index" in text.lower():
#                 # If text contains typical innovation index terms but JSON parsing fails
#                 # Create a minimal valid structure
#                 try:
#                     innovation_score_match = re.search(r'score["\s:]+(\d+)', raw_json)
#                     innovation_score = 50
#                     if innovation_score_match:
#                         try:
#                             innovation_score = int(innovation_score_match.group(1))
#                         except ValueError:
#                             pass
                    
#                     explanation_match = re.search(r'explanation["\s:]+([^"]+)', raw_json)
#                     explanation = "Extracted from partial data"
#                     if explanation_match:
#                         explanation = explanation_match.group(1).strip()
                    
#                     label_match = re.search(r'label["\s:]+([^",\}]+)', raw_json)
#                     label = "Moderate"
#                     if label_match:
#                         label = label_match.group(1).strip().strip('"')
                    
#                     # Construct a valid JSON structure for innovation index
#                     if "Innovation" in text:
#                         return {
#                             "score": innovation_score,
#                             "explanation": explanation,
#                             "label": label,
#                             "strengths": [],
#                             "weaknesses": []
#                         }
#                 except Exception as parsing_error:
#                     logger.error(f"[ERROR] Failed fallback parsing for Innovation Index: {str(parsing_error)}")
            
#             logger.debug(f"Cleaned JSON: {raw_json[:200]}...")
            
#             try:
#                 return json.loads(raw_json)
#             except json.JSONDecodeError as e:
#                 logger.error(f"[ERROR] JSON decode error: {str(e)}")
#                 # More lenient approach if needed
#                 try:
#                     import demjson3  # Use if available
#                     return demjson3.decode(raw_json)
#                 except ImportError:
#                     # Alternative approach
#                     escaped_json = re.sub(r'(\w+)\'s', r'\1\\\'s', raw_json)
#                     try:
#                         return json.loads(escaped_json)
#                     except json.JSONDecodeError:
#                         # Final attempt - try to manually extract key parts
#                         return attempt_manual_extraction(text, raw_json)
            
#         logger.error("[ERROR] No valid JSON found in response text")
        
#         # If all else fails, try to construct a basic JSON from the text
#         return attempt_manual_extraction(text)
        
#     except re.error as e:
#         logger.error(f"[ERROR] Regex Error: {str(e)}")
        
#         # Simpler fallback
#         try:
#             start = text.find('{')
#             end = text.rfind('}')
            
#             if start >= 0 and end > start:
#                 simple_json = text[start:end+1]
#                 simple_json = simple_json.replace('"', '"').replace('"', '"')
#                 simple_json = simple_json.replace(''', "'").replace(''', "'")
#                 simple_json = simple_json.replace('investor"s', 'investor\'s')
#                 simple_json = simple_json.replace('"s ', "\'s ")
#                 simple_json = simple_json.replace('"s,', "\'s,")
#                 simple_json = simple_json.replace("'", '"')
                
#                 return json.loads(simple_json)
#         except:
#             pass
        
#         return attempt_manual_extraction(text)
        
#     except Exception as e:
#         logger.error(f"[ERROR] Unexpected extraction error: {str(e)}")
#         return attempt_manual_extraction(text)

# #######################################
# # Pitch Deck Processing Agent
# #######################################

# def process_pitch_deck(state):
#     """
#     Agent responsible for extracting and structuring data from the pitch deck.
#     """
#     logger.info("🚀 Pitch Deck Processing Agent started")

#     try:
#         # Create a new state to avoid modifying the original
#         new_state = state.model_copy(deep=True)
        
#         # Extract structured data from the pitch deck
#         client = openai.OpenAI()
#         response = client.chat.completions.create(
#             model="gpt-4o",
#             messages=[
#                 {
#                     "role": "system", 
#                     "content": "You are an expert at extracting structured data from startup pitch decks."
#                 },
#                 {
#                     "role": "user", 
#                     "content": PITCH_DECK_EXTRACTION_PROMPT + f"\n\nPitch Deck Text:\n{state.extracted_text}"
#                 }
#             ],
#             temperature=0.3,
#         )
        
#         structured_analysis = response.choices[0].message.content.strip()
        
#         # Parse the structured analysis
#         parsed_json = extract_json_from_text(structured_analysis)
        
#         if parsed_json:
#             new_state.structured_pitch_analysis = parsed_json
#             logger.info(f"✅ Structured analysis generated: {len(str(parsed_json))} characters")
            
#             # Update startup name if available
#             if "Startup Name" in parsed_json and parsed_json["Startup Name"]:
#                 new_state.startup_name = parsed_json["Startup Name"]
#                 logger.info(f"✅ Extracted Startup Name: {new_state.startup_name}")
#             elif "Startup_Name" in parsed_json and parsed_json["Startup_Name"]:
#                 new_state.startup_name = parsed_json["Startup_Name"]
#                 logger.info(f"✅ Extracted Startup Name: {new_state.startup_name}")
#             # Check for nested structure like in the sample output
#             elif "Basic Startup Profile" in parsed_json and parsed_json["Basic Startup Profile"]:
#                 profile = parsed_json["Basic Startup Profile"]
#                 if "Startup Name" in profile and profile["Startup Name"]:
#                     new_state.startup_name = profile["Startup Name"]
#                     logger.info(f"[SUCCESS] Extracted Startup Name from nested structure: {new_state.startup_name}")
#                 elif "Startup_Name" in profile and profile["Startup_Name"]:
#                     new_state.startup_name = profile["Startup_Name"]
#                     logger.info(f"[SUCCESS] Extracted Startup Name from nested structure: {new_state.startup_name}")
            
#             # Nested in Basic_Startup_Profile (with underscores)
#             elif "Basic_Startup_Profile" in parsed_json and parsed_json["Basic_Startup_Profile"]:
#                 profile = parsed_json["Basic_Startup_Profile"]
#                 if "Startup_Name" in profile and profile["Startup_Name"]:
#                     new_state.startup_name = profile["Startup_Name"]
#                     logger.info(f"[SUCCESS] Extracted Startup Name from nested structure: {new_state.startup_name}")
#                 elif "Startup Name" in profile and profile["Startup Name"]:
#                     new_state.startup_name = profile["Startup Name"]
#                     logger.info(f"[SUCCESS] Extracted Startup Name from nested structure: {new_state.startup_name}")
#         else:
#             logger.error("❌ Failed to parse structured analysis")
#             new_state.missing_data_flags["structured_analysis"] = True
            
#         # Check for missing data
#         missing_flags = check_missing_data(new_state.structured_pitch_analysis)
        
#         # Initialize missing_data_flags if needed
#         if not new_state.missing_data_flags:
#             new_state.missing_data_flags = {}
            
#         # Update with missing flags
#         for key, value in missing_flags.items():
#             new_state.missing_data_flags[key] = value
        
#         # Mark this agent as completed
#         if not new_state.completed_agents:
#             new_state.completed_agents = {}
#         new_state.completed_agents["pitch_processing"] = True
        
#         return new_state
    
#     except Exception as e:
#         logger.error(f"❌ Error in pitch deck processing: {str(e)}", exc_info=True)
        
#         # Create minimal updated state for error case
#         new_state = state.model_copy(deep=True)
        
#         # Set error flag
#         if not new_state.missing_data_flags:
#             new_state.missing_data_flags = {}
#         new_state.missing_data_flags["pitch_processing"] = True
        
#         return new_state

# #######################################
# # External Data Validation Agent
# #######################################
# def extract_market_claims(structured_data):
#     """Extract market-related claims from the structured pitch deck data."""
#     market_claims = {
#         "market_size": {},
#         "growth_rate": None,
#         "economic_burden": None,
#         "regulatory_environment": None
#     }
    
#     # Check if the data is in the expected BasicStartupProfile format
#     if isinstance(structured_data, dict):
#         # First check if we have ProblemStatementMarketValidation structure
#         if "ProblemStatementMarketValidation" in structured_data:
#             problem_data = structured_data["ProblemStatementMarketValidation"]
            
#             # Try to extract economic burden
#             if "SupportingStatisticsData" in problem_data and "EconomicBurden" in problem_data["SupportingStatisticsData"]:
#                 market_claims["economic_burden"] = problem_data["SupportingStatisticsData"]["EconomicBurden"]
            
#             # Try to extract market growth CAGR
#             if "SupportingStatisticsData" in problem_data and "MarketGrowthCAGR" in problem_data["SupportingStatisticsData"]:
#                 market_claims["growth_rate"] = problem_data["SupportingStatisticsData"]["MarketGrowthCAGR"]
        
#         # Check if we have MarketResearchGoToMarketStrategy structure for market size
#         if "MarketResearchGoToMarketStrategy" in structured_data:
#             market_data = structured_data["MarketResearchGoToMarketStrategy"]
#             if "MarketSizeMetrics" in market_data:
#                 market_claims["market_size"] = market_data["MarketSizeMetrics"]
        
#         # Check for regulatory information in various places
#         if "SolutionTechnologyOverview" in structured_data:
#             solution_data = structured_data["SolutionTechnologyOverview"]
#             if "TechnologyDetails" in solution_data:
#                 tech_details = solution_data["TechnologyDetails"]
#                 # Look for FDA or regulatory mentions in tech details
#                 for detail in tech_details:
#                     if isinstance(detail, str) and ("FDA" in detail or "regulatory" in detail.lower()):
#                         if market_claims["regulatory_environment"] is None:
#                             market_claims["regulatory_environment"] = []
#                         market_claims["regulatory_environment"].append(detail)
    
#     # Fallback for older format
#     else:
#         # Try to extract from problem description
#         problem_description = structured_data.get("Problem Description", "")
#         if isinstance(problem_description, str):
#             # Look for dollar figures in problem statement
#             import re
            
#             # Extract economic burden
#             dollar_matches = re.findall(r'\$\s*(\d+(?:\.\d+)?)\s*(million|billion|trillion)?', problem_description)
#             if dollar_matches:
#                 for match in dollar_matches:
#                     amount, unit = match
#                     if unit and unit.lower() == 'billion':
#                         market_claims["economic_burden"] = f"${amount} billion"
#                         break
            
#             # Extract growth rate
#             growth_matches = re.findall(r'(\d+(?:\.\d+)?)\s*%\s*(?:CAGR|growth)', problem_description)
#             if growth_matches:
#                 market_claims["growth_rate"] = f"{growth_matches[0]}% CAGR"
        
#         # Try to extract market size metrics
#         market_size_metrics = structured_data.get("Market Size Metrics", {})
#         if market_size_metrics:
#             market_claims["market_size"] = market_size_metrics
    
#     # If specific keys have no data, check in other parts of the document as fallback
#     if market_claims["growth_rate"] is None and isinstance(structured_data, dict):
#         # Search for growth rate in any text fields
#         for key, value in structured_data.items():
#             if isinstance(value, str) and "%" in value and ("CAGR" in value or "growth" in value.lower()):
#                 import re
#                 growth_matches = re.findall(r'(\d+(?:\.\d+)?)\s*%\s*(?:CAGR|growth)', value)
#                 if growth_matches:
#                     market_claims["growth_rate"] = f"{growth_matches[0]}% CAGR"
#                     break
    
#     return market_claims

# def extract_competitor_claims(structured_data):
#     """Extract competition-related claims from the structured pitch deck data."""
#     competitor_claims = {
#         "main_competitors": [],
#         "differentiation": []
#     }
    
#     # Check if the data is in the expected new format
#     if isinstance(structured_data, dict):
#         if "CompetitiveAnalysis" in structured_data:
#             competition_data = structured_data["CompetitiveAnalysis"]
            
#             # Extract main competitors
#             if "MainCompetitors" in competition_data:
#                 competitor_claims["main_competitors"] = competition_data["MainCompetitors"]
            
#             # Extract differentiators
#             if "UniqueSellingPointsDifferentiators" in competition_data:
#                 competitor_claims["differentiation"] = competition_data["UniqueSellingPointsDifferentiators"]
    
#     # Fallback for old format
#     else:
#         # Try to extract main competitors
#         main_competitors = structured_data.get("Competitive Analysis", {}).get("Main Competitors", [])
#         if main_competitors:
#             competitor_claims["main_competitors"] = main_competitors
        
#         # Try to extract differentiators
#         differentiators = structured_data.get("Competitive Analysis", {}).get("Unique Selling Points/Differentiators", [])
#         if differentiators:
#             competitor_claims["differentiation"] = differentiators
    
#     return competitor_claims

# def extract_technology_claims(structured_data):
#     """Extract technology-related claims from the structured pitch deck data."""
#     tech_claims = {
#         "core_technology": "",
#         "technology_maturity": "",
#         "ai_capabilities": None,
#         "data_strategy": None
#     }
    
#     # Check if the data is in the expected new format
#     if isinstance(structured_data, dict):
#         if "SolutionTechnologyOverview" in structured_data:
#             tech_data = structured_data["SolutionTechnologyOverview"]
            
#             # Extract solution summary as core technology
#             if "SolutionSummary" in tech_data:
#                 tech_claims["core_technology"] = tech_data["SolutionSummary"]
            
#             # Extract technology maturity
#             if "CurrentMaturity" in tech_data:
#                 tech_claims["technology_maturity"] = tech_data["CurrentMaturity"]
            
#             # Extract AI capabilities from TechnologyDetails
#             if "TechnologyDetails" in tech_data:
#                 for detail in tech_data["TechnologyDetails"]:
#                     if isinstance(detail, str) and "AI" in detail:
#                         tech_claims["ai_capabilities"] = detail
#                         break
            
#             # Look for data strategy in TechnologyDetails
#             if "TechnologyDetails" in tech_data:
#                 for detail in tech_data["TechnologyDetails"]:
#                     if isinstance(detail, str) and ("data" in detail.lower() or "learning" in detail.lower()):
#                         tech_claims["data_strategy"] = detail
#                         break
    
#     # Fallback for old format
#     else:
#         # Try to extract core technology
#         tech_claims["core_technology"] = structured_data.get("Technology Details", "")
        
#         # Try to extract technology maturity
#         tech_claims["technology_maturity"] = structured_data.get("Solution Summary", {}).get("Current Maturity", "")
        
#         # Try to extract AI capabilities
#         solution = structured_data.get("Solution Summary", "")
#         if isinstance(solution, str) and "AI" in solution:
#             import re
#             ai_matches = re.findall(r'AI[- ](?:driven|powered|enabled|based)?\s+([^.]+)', solution)
#             if ai_matches:
#                 tech_claims["ai_capabilities"] = ai_matches[0].strip()
    
#     return tech_claims

# def extract_business_model_claims(structured_data):
#     """Extract business model claims from the structured pitch deck data."""
#     business_claims = {
#         "revenue_model": "",
#         "pricing_strategy": None,
#         "go_to_market": "",
#         "funding_needs": "",
#         "use_of_funds": []
#     }
    
#     # Check if the data is in the expected new format
#     if isinstance(structured_data, dict):
#         # Extract revenue model
#         if "FinancialDataBusinessModel" in structured_data:
#             financial_data = structured_data["FinancialDataBusinessModel"]
#             if "RevenueModelDetails" in financial_data:
#                 business_claims["revenue_model"] = financial_data["RevenueModelDetails"]
        
#         # Extract go-to-market strategy
#         if "MarketResearchGoToMarketStrategy" in structured_data:
#             market_data = structured_data["MarketResearchGoToMarketStrategy"]
#             if "GoToMarketStrategy" in market_data:
#                 business_claims["go_to_market"] = market_data["GoToMarketStrategy"]
#             if "CustomerAcquisitionStrategy" in market_data:
#                 business_claims["go_to_market"] += " " + market_data["CustomerAcquisitionStrategy"]
        
#         # Extract funding needs
#         if "BasicStartupProfile" in structured_data:
#             basic_data = structured_data["BasicStartupProfile"]
#             if "FundraisingGoal" in basic_data:
#                 business_claims["funding_needs"] = basic_data["FundraisingGoal"]
#             if "UseOfFunds" in basic_data:
#                 business_claims["use_of_funds"] = basic_data["UseOfFunds"]
    
#     # Fallback for old format
#     else:
#         # Try to extract revenue model
#         business_claims["revenue_model"] = structured_data.get("Business Model", {}).get("Revenue Model Details", "")
        
#         # Try to extract go-to-market strategy
#         business_claims["go_to_market"] = structured_data.get("Market Research & Go-To-Market Strategy", {}).get("Go-to-Market Strategy", "")
        
#         # Try to extract funding needs
#         business_claims["funding_needs"] = structured_data.get("Fundraising Goal", "")
        
#         # Try to extract use of funds
#         business_claims["use_of_funds"] = structured_data.get("Use of Funds", [])
    
#     return business_claims

# def extract_team_claims(structured_data):
#     """Extract team-related claims from the structured pitch deck data."""
#     team_claims = {
#         "founders": [],
#         "experience": [],
#         "advisors": [],
#         "hiring_needs": ""
#     }
    
#     # Check if the data is in the expected new format
#     if isinstance(structured_data, dict):
#         if "FounderTeamInformation" in structured_data:
#             team_data = structured_data["FounderTeamInformation"]
            
#             # Extract team members
#             if "KeyTeamMembers" in team_data:
#                 team_claims["founders"] = team_data["KeyTeamMembers"]
                
#                 # Extract experience from team members
#                 for member in team_data["KeyTeamMembers"]:
#                     if isinstance(member, dict) and "Background" in member:
#                         team_claims["experience"].append(member["Background"])
            
#             # Extract hiring needs
#             if "HiringNeeds" in team_data:
#                 team_claims["hiring_needs"] = team_data["HiringNeeds"]
    
#     # Fallback for old format
#     else:
#         # Try to extract team members
#         team_members = structured_data.get("Founder & Team Information", {}).get("Key Team Members", [])
#         if team_members:
#             team_claims["founders"] = team_members
        
#         # Try to extract experience
#         experience = structured_data.get("Founder & Team Information", {}).get("Background/Experience", [])
#         if experience:
#             team_claims["experience"] = experience
        
#         # Try to extract hiring needs
#         team_claims["hiring_needs"] = structured_data.get("Founder & Team Information", {}).get("Hiring Needs", "")
    
#     return team_claims


# def extract_industry_sector(structured_data):
#     """Extract the industry sector from structured pitch deck data."""
#     if isinstance(structured_data, dict):
#         # Try different possible field names
#         if "Basic_Startup_Profile" in structured_data and "Industry_Sector" in structured_data["Basic_Startup_Profile"]:
#             return structured_data["Basic_Startup_Profile"]["Industry_Sector"]
#         elif "BasicStartupProfile" in structured_data and "IndustrySector" in structured_data["BasicStartupProfile"]:
#             return structured_data["BasicStartupProfile"]["IndustrySector"]
#         elif "Industry" in structured_data:
#             return structured_data["Industry"]
#         elif "Industry_Sector" in structured_data:
#             return structured_data["Industry_Sector"]
    
#     # Default response if industry can't be determined
#     return "Technology"

# def check_missing_data(structured_pitch_analysis):
#     """Check for missing data in the structured analysis and set flags accordingly."""
#     # Define nested paths to check for key data
#     key_paths = [
#         # Basic startup profile
#         ("Basic_Startup_Profile.Startup_Name", "Startup Name"),
#         ("Basic_Startup_Profile.Industry_Sector", "Industry"),
#         ("Basic_Startup_Profile.Stage", "Stage"),
#         ("Basic_Startup_Profile.Business_Model", "Business Model"),
#         ("Basic_Startup_Profile.Fundraising_Goal", "Fundraising Goal"),
        
#         # Also check original paths for backward compatibility
#         ("Startup Name", "Startup Name"),
#         ("Industry", "Industry"),
#         ("Stage", "Stage"),
#         ("Business Model", "Business Model"),
#         ("Fundraising Goal", "Fundraising Goal"),
        
#         # Problem and solution
#         ("Problem_Statement_Market_Validation.Problem_Description", "Problem Description"),
#         ("Solution_Technology_Overview.Solution_Summary", "Solution Summary"),
        
#         # Original paths for backward compatibility
#         ("Problem Description", "Problem Description"),
#         ("Solution Summary", "Solution Summary"),
        
#         # Market data
#         ("Market_Research_Go_To_Market_Strategy.Market_Size_Metrics", "Market Size Metrics"),
#         ("Market Size Metrics", "Market Size Metrics"),
        
#         # Financial data
#         ("Financial_Data_Business_Model", "Financial Data"),
#         ("Financial Data", "Financial Data"),
        
#         # Competition
#         ("Competitive_Analysis", "Competitive Analysis"),
#         ("Competitive Analysis", "Competitive Analysis"),
        
#         # Team
#         ("Founder_Team_Information", "Team Information"),
#         ("Founder & Team Information", "Team Information"),
#     ]

#     missing_flags = {}
    
#     if not structured_pitch_analysis:
#         # Mark all sections as missing if no analysis was generated
#         for _, key in key_paths:
#             missing_flags[key] = True
#         return missing_flags
    
#     # Helper function to get nested values
#     def get_nested_value(data, path):
#         parts = path.split('.')
#         current = data
#         for part in parts:
#             if isinstance(current, dict) and part in current:
#                 current = current[part]
#             else:
#                 return None
#         return current
    
#     # Check each key path
#     for path, key in key_paths:
#         if '.' in path:
#             # Nested path
#             value = get_nested_value(structured_pitch_analysis, path)
#             if value is None or value == "" or value == [] or value == {}:
#                 if key not in missing_flags:  # Only set if not already set
#                     missing_flags[key] = True
#                     logger.warning(f"⚠️ Missing data for nested path: {path} -> {key}")
#         else:
#             # Direct path
#             if path not in structured_pitch_analysis or not structured_pitch_analysis.get(path):
#                 if key not in missing_flags:  # Only set if not already set
#                     missing_flags[key] = True
#                     logger.warning(f"⚠️ Missing data for: {key}")
    
#     return missing_flags

# def get_industry_specific_system_prompt(industry_sector):
#     """Get industry-specific system prompt for better validation."""
#     # Map from industry to specialized system prompt
#     industry_prompts = {
#         "Digital Health": """You are a venture capital analyst specializing in Digital Health startup validation. 
#         Your expertise includes health technology market sizing, digital therapeutic competitive analysis, 
#         healthcare technology assessment, and healthcare business model validation. 
#         You understand FDA regulations, HIPAA compliance, clinical validation requirements, and reimbursement pathways.
#         You're familiar with emerging trends like AI in healthcare, remote patient monitoring, digital therapeutics,
#         and value-based care models.""",
        
#         "Fintech": """You are a venture capital analyst specializing in Fintech startup validation.
#         Your expertise includes financial services market sizing, banking and payment competitive analysis,
#         financial technology assessment, and fintech business model validation.
#         You understand banking regulations, compliance requirements (KYC/AML), security standards, payment infrastructure,
#         and emerging trends like embedded finance, DeFi, and banking-as-a-service.""",
        
#         "SaaS": """You are a venture capital analyst specializing in SaaS startup validation.
#         Your expertise includes software market sizing, cloud service competitive analysis,
#         software architecture assessment, and subscription business model validation.
#         You understand key SaaS metrics like CAC, LTV, churn, and are familiar with PLG models,
#         enterprise sales cycles, and typical SaaS pricing structures.""",
        
#         "AI/ML": """You are a venture capital analyst specializing in AI/ML startup validation.
#         Your expertise includes AI market sizing, machine learning competitive landscape analysis,
#         algorithm and model assessment, and AI business model validation.
#         You understand data requirements, computational needs, model evaluation methods, AI ethics considerations,
#         and the distinctions between various AI approaches and their applications across industries.""",
        
#         "E-commerce": """You are a venture capital analyst specializing in E-commerce startup validation.
#         Your expertise includes online retail market sizing, D2C and marketplace model analysis,
#         logistics and fulfillment assessment, and omnichannel business model validation.
#         You understand conversion metrics, CAC/LTV ratios, inventory management, and the importance
#         of customer acquisition strategies in competitive retail markets.""",
        
#         "Analytics": """You are a venture capital analyst specializing in Analytics startup validation.
#         Your expertise includes data analytics market sizing, business intelligence competitive landscape,
#         data architecture assessment, and analytics business model validation.
#         You understand data collection methodologies, visualization techniques, data privacy considerations,
#         and how analytics products integrate into enterprise workflows to drive decision-making."""
#     }
    
#     # Handle industry_sector as either string or list
#     if isinstance(industry_sector, list):
#         # If it's a list, check each industry against our dictionary
#         for industry in industry_sector:
#             for key in industry_prompts.keys():
#                 if key.lower() in industry.lower() or industry.lower() in key.lower():
#                     return industry_prompts[key]
        
#         # If no exact match in the list, use the first industry as fallback
#         if industry_sector:
#             first_industry = industry_sector[0]
#             # Try to find a partial match
#             for key in industry_prompts.keys():
#                 if key.lower() in first_industry.lower() or first_industry.lower() in key.lower():
#                     return industry_prompts[key]
#     else:
#         # Original logic for string input
#         for key in industry_prompts.keys():
#             if key.lower() in industry_sector.lower() or industry_sector.lower() in key.lower():
#                 return industry_prompts[key]
    
#     # Default prompt if no match found
#     return """You are a venture capital analyst specializing in startup validation. 
#     Your expertise includes market sizing, competitive analysis, technology assessment, and business model validation. 
#     Provide specific, data-driven validation based on factual industry knowledge and current industry standards."""

# def calculate_confidence_metrics(validation_data):
#     """Calculate confidence metrics based on validation data."""
#     confidence_map = {"High": 100, "Medium": 66, "Low": 33, "": 0}
#     metrics = {}
#     total_score = 0
#     count = 0
    
#     # Check each validation section for confidence levels
#     for section_key, section_data in validation_data.items():
#         if isinstance(section_data, dict) and "confidence_level" in section_data:
#             confidence_text = section_data["confidence_level"]
#             confidence_score = confidence_map.get(confidence_text, 0)
#             metrics[section_key] = confidence_score
#             total_score += confidence_score
#             count += 1
    
#     # Calculate average confidence
#     average_confidence = total_score / count if count > 0 else 0
#     metrics["overall_confidence"] = round(average_confidence)
#     metrics["confidence_label"] = "High" if average_confidence >= 80 else "Medium" if average_confidence >= 50 else "Low"
    
#     return metrics
# def create_default_validation_response_with_data(startup_name, industry_sector, structured_data):
#     """Create a default validation response with data from the structured pitch analysis."""
    
#     # Extract key information from structured data
#     problem_description = ""
#     solution_summary = ""
#     economic_burden = ""
#     market_growth = ""
#     competitors = []
#     team_info = []
    
#     # Try to extract problem description
#     if isinstance(structured_data, dict):
#         if "Problem_Statement_Market_Validation" in structured_data:
#             problem_description = structured_data["Problem_Statement_Market_Validation"].get("Problem_Description", "")
            
#             # Get market stats
#             if "Supporting_Statistics_Data" in structured_data["Problem_Statement_Market_Validation"]:
#                 stats = structured_data["Problem_Statement_Market_Validation"]["Supporting_Statistics_Data"]
#                 economic_burden = stats.get("Economic_Burden", "")
#                 market_growth = stats.get("Market_Growth", "")
        
#         # Try solution
#         if "Solution_Technology_Overview" in structured_data:
#             solution_summary = structured_data["Solution_Technology_Overview"].get("Solution_Summary", "")
        
#         # Try competitors
#         if "Competitive_Analysis" in structured_data and "Main_Competitors" in structured_data["Competitive_Analysis"]:
#             competitors = structured_data["Competitive_Analysis"]["Main_Competitors"]
            
#         # Try team info
#         if "Founder_Team_Information" in structured_data and "Key_Team_Members" in structured_data["Founder_Team_Information"]:
#             team_info = structured_data["Founder_Team_Information"]["Key_Team_Members"]
    
#     # Create a more informative validation response
#     return {
#         "1. MARKET VALIDATION": {
#             "assessment": "Partially Validated",
#             "specific_facts_and_data_points": f"Problem: {problem_description}. Economic burden: {economic_burden}. Market growth: {market_growth}",
#             "reputable_sources": ["Industry research databases", "Market reports", "Economic analysis"],
#             "confidence_level": "Medium"
#         },
#         "2. COMPETITION VALIDATION": {
#             "assessment": "Partially Validated",
#             "specific_facts_and_data_points": f"Main competitors identified: {', '.join(competitors) if competitors else 'Not specified'}",
#             "reputable_sources": ["Competitive analysis databases", "Industry reports"],
#             "confidence_level": "Medium"
#         },
#         "3. TECHNOLOGY VALIDATION": {
#             "assessment": "Partially Validated",
#             "specific_facts_and_data_points": f"Solution approach: {solution_summary}",
#             "reputable_sources": ["Technology research reports", "Industry benchmarks"],
#             "confidence_level": "Medium"
#         },
#         "4. BUSINESS MODEL VALIDATION": {
#             "assessment": "Partially Validated",
#             "specific_facts_and_data_points": f"Business model details available in the startup profile",
#             "reputable_sources": ["Business model research", "Industry benchmarks"],
#             "confidence_level": "Medium"
#         },
#         "5. TEAM VALIDATION": {
#             "assessment": "Partially Validated",
#             "specific_facts_and_data_points": f"Team includes {len(team_info)} key members with relevant expertise",
#             "reputable_sources": ["Professional profiles", "Academic credentials"],
#             "confidence_level": "Medium"
#         },
#         "6. RISK ASSESSMENT": {
#             "assessment": "Partially Validated",
#             "specific_facts_and_data_points": f"Standard risks in {industry_sector} sector apply",
#             "reputable_sources": ["Startup failure analysis", "Industry risk assessments"],
#             "confidence_level": "Medium"
#         },
#         "7. REGULATORY COMPLIANCE": {
#             "assessment": "Partially Validated", 
#             "specific_facts_and_data_points": f"Regulatory considerations for {industry_sector} sector apply",
#             "reputable_sources": ["Regulatory databases", "Compliance frameworks"],
#             "confidence_level": "Medium"
#         },
#         "validation_metadata": {
#             "method": "Structured Data Analysis",
#             "model": "default_validation",
#             "validation_timestamp": datetime.utcnow().isoformat(),
#             "industry_context": industry_sector,
#             "startup_name": startup_name,
#             "confidence": "Based on structured pitch deck data"
#         },
#         "confidence_metrics": {
#             "overall_confidence": 50,
#             "confidence_label": "Medium"
#         }
#     }
# def create_default_validation_response(startup_name, industry_sector):
#     """Create a default validation response with basic industry context."""
#     return {
#         "market_validation": {
#             "assessment": "Insufficient Data",
#             "reasoning": f"Unable to validate market claims for {industry_sector} sector.",
#             "sources": ["Industry research databases"],
#             "confidence_level": "Low"
#         },
#         "competition_validation": {
#             "assessment": "Insufficient Data",
#             "reasoning": f"Unable to validate competitive landscape for {startup_name}.",
#             "sources": ["Competitive analysis databases"],
#             "confidence_level": "Low"
#         },
#         "technology_validation": {
#             "assessment": "Insufficient Data",
#             "reasoning": f"Unable to validate technology claims for {industry_sector} sector.",
#             "sources": ["Technology research reports"],
#             "confidence_level": "Low"
#         },
#         "business_model_validation": {
#             "assessment": "Insufficient Data",
#             "reasoning": f"Unable to validate business model claims for {industry_sector} sector.",
#             "sources": ["Business model research"],
#             "confidence_level": "Low"
#         },
#         "team_validation": {
#             "assessment": "Insufficient Data",
#             "reasoning": "Unable to validate team credentials and experience.",
#             "sources": ["Professional profiles"],
#             "confidence_level": "Low"
#         },
#         "risk_assessment": {
#             "assessment": "Insufficient Data",
#             "reasoning": f"Unable to assess risks specific to {industry_sector} sector.",
#             "sources": ["Startup failure analysis"],
#             "confidence_level": "Low"
#         },
#         "regulatory_compliance": {
#             "assessment": "Insufficient Data", 
#             "reasoning": f"Unable to assess regulatory compliance for {industry_sector} sector.",
#             "sources": ["Regulatory databases"],
#             "confidence_level": "Low"
#         },
#         "validation_metadata": {
#             "method": "Fallback Validation",
#             "model": "error_fallback",
#             "validation_timestamp": datetime.utcnow().isoformat(),
#             "industry_context": industry_sector,
#             "startup_name": startup_name,
#             "confidence": "Low - fallback validation only"
#         },
#         "confidence_metrics": {
#             "overall_confidence": 0,
#             "confidence_label": "Low"
#         }
#     }

# def validate_external_data(state):
#     """Agent that validates startup claims against external data."""
#     logger.info("🔍 Enhanced External Data Validation Agent started")

#     try:
#         # Create a new state to avoid modifying the original
#         new_state = state.model_copy(deep=True)
        
#         # Extract structured data and startup name
#         structured_data = state.structured_pitch_analysis
#         startup_name = state.startup_name
        
#         # Determine industry sector for industry-specific validation
#         industry_sector = extract_industry_sector(structured_data)
#         logger.info(f"Detected industry sector: {industry_sector}")
        
#         # Extract claims from the pitch deck for validation
#         market_claims = extract_market_claims(structured_data)
#         competitor_claims = extract_competitor_claims(structured_data)
#         technology_claims = extract_technology_claims(structured_data)
#         business_model_claims = extract_business_model_claims(structured_data)
#         team_claims = extract_team_claims(structured_data)
        
#         # Format the industry-specific validation prompt with a more comprehensive summary
#         validation_prompt = f"""
#         You are a leading venture capital analyst with deep domain expertise in {industry_sector} markets, technologies, and competitive landscapes.
        
#         I need you to fact-check and validate specific claims from a startup pitch deck for {startup_name}.
#         Your validation should be based on your knowledge of real-world data and industry standards up to your training cutoff.
        
#         # STARTUP INFORMATION SUMMARY:
#         {json.dumps(structured_data, indent=2)}
        
#         For each category, provide:
#         1. An assessment: "Validated", "Partially Validated", "Concerns Identified", or "Insufficient Data"
#         2. Specific facts and data points that support or contradict the claims
#         3. Reputable sources that would typically provide this data (e.g., specific research firms, journals, industry reports)
#         4. A confidence level in your assessment (High, Medium, Low)
        
#         # SPECIFIC CLAIMS TO VALIDATE:
        
#         ## 1. MARKET VALIDATION
#         Market Size Claims: {json.dumps(market_claims, indent=2)}
#         - Validate the market size figures and growth projections
#         - Assess if the economic burden figures are accurate
#         - Verify the regulatory/reimbursement claims
#         - Validate industry trends mentioned
        
#         ## 2. COMPETITION VALIDATION
#         Competitor Claims: {json.dumps(competitor_claims, indent=2)}
#         - Confirm if the competitive landscape analysis is complete
#         - Identify major competitors that might be missing
#         - Validate competitive advantage claims
#         - Assess market positioning accuracy
        
#         ## 3. TECHNOLOGY VALIDATION
#         Technology Claims: {json.dumps(technology_claims, indent=2)}
#         - Assess if the technology approach aligns with current best practices in {industry_sector}
#         - Identify technical barriers or challenges not addressed
#         - Validate claims about AI capabilities and data strategies
#         - Evaluate feasibility of technical implementation
        
#         ## 4. BUSINESS MODEL VALIDATION
#         Business Model Claims: {json.dumps(business_model_claims, indent=2)}
#         - Validate revenue model assumptions for {industry_sector}
#         - Assess pricing strategy against industry benchmarks 
#         - Evaluate go-to-market approach feasibility
#         - Identify scaling challenges specific to this business
        
#         ## 5. TEAM VALIDATION
#         Team Claims: {json.dumps(team_claims, indent=2)}
#         - Verify credentials and experience claims
#         - Assess if the team has appropriate domain expertise for {industry_sector}
#         - Identify potential gaps in the team composition
        
#         ## 6. RISK ASSESSMENT
#         - Identify common failure patterns in {industry_sector} startups
#         - Reference examples of similar startups that failed and why
#         - Highlight critical success factors based on industry data
        
#         ## 7. REGULATORY COMPLIANCE
#         - Identify key regulatory requirements for {industry_sector}
#         - Assess potential compliance challenges
#         - Evaluate the startup's preparedness for regulatory hurdles
        
#         Format your response as a structured JSON object with detailed validations across all categories.
#         Include specific figures, data points, and industry benchmarks whenever possible.
#         Do not include nested JSON objects inside string fields.
#         """
        
#         # Get industry-specific system prompt based on detected industry
#         system_prompt = get_industry_specific_system_prompt(industry_sector)
        
#         # Call the LLM with domain-specific instructions
#         client = openai.OpenAI()
#         response = client.chat.completions.create(
#             model="gpt-4o",  # Use the most capable model for factual knowledge
#             messages=[
#                 {
#                     "role": "system", 
#                     "content": system_prompt
#                 },
#                 {
#                     "role": "user", 
#                     "content": validation_prompt
#                 }
#             ],
#             temperature=0.1,  # Lower temperature for more factual responses
#             response_format={"type": "json_object"},  # Request JSON format explicitly
#         )
        
#         validation_result = response.choices[0].message.content.strip()
        
#         try:
#             # Parse the JSON response directly
#             parsed_json = json.loads(validation_result)
            
#             # Add metadata about the validation
#             parsed_json["validation_metadata"] = {
#                 "method": "Industry-Specific Validation",
#                 "model": "gpt-4o",
#                 "validation_timestamp": datetime.utcnow().isoformat(),
#                 "knowledge_cutoff": "October 2024",
#                 "industry_context": industry_sector,
#                 "confidence": "Based on industry knowledge and factual data up to training cutoff"
#             }
            
#             # Calculate overall confidence score based on individual confidences
#             confidence_scores = calculate_confidence_metrics(parsed_json)
#             parsed_json["confidence_metrics"] = confidence_scores
            
#             new_state.external_validation_data = parsed_json
#             logger.info(f"✅ Comprehensive external validation generated: {len(str(parsed_json))} characters")
            
#         except json.JSONDecodeError as e:
#             logger.error(f"❌ Failed to parse validation response as JSON: {str(e)}")
#             # Fallback to extract_json_from_text if direct parsing fails
#             parsed_json = extract_json_from_text(validation_result)
            
#             if parsed_json:
#                 new_state.external_validation_data = parsed_json
#                 logger.info(f"✅ External validation extracted from text: {len(str(parsed_json))} characters")
#             else:
#                 logger.error("❌ Failed to parse external validation from text")
#                 new_state.external_validation_data = create_default_validation_response(startup_name, industry_sector)
        
#         # Mark this agent as completed
#         if not new_state.completed_agents:
#             new_state.completed_agents = {}
#         new_state.completed_agents["external_validation_data"] = True
        
#         return new_state
    
#     except Exception as e:
#         logger.error(f"❌ Error in external data validation: {str(e)}", exc_info=True)
        
#         # Create minimal updated state for error case
#         new_state = state.model_copy(deep=True)
        
#         # Extract industry sector for fallback
#         try:
#             industry_sector = extract_industry_sector(state.structured_pitch_analysis)
#         except:
#             industry_sector = "Technology"
            
#         # Create default validation data with the structured pitch data we have
#         validation_data = create_default_validation_response_with_data(state.startup_name, industry_sector, state.structured_pitch_analysis)
#         new_state.external_validation_data = validation_data
        
#         # Mark as completed despite error
#         if not new_state.completed_agents:
#             new_state.completed_agents = {}
#         new_state.completed_agents["external_validation_data"] = True
        
#         return new_state
# #######################################
# # Signal Strength Evaluator
# #######################################

# def evaluate_signal_strength(state):
#     """
#     Evaluates how well the startup has validated the problem they're solving.
#     """
#     logger.info("🔥 Evaluating Signal Strength")
    
#     try:
#         # Create a new state to avoid modifying the original
#         new_state = state.model_copy(deep=True)
        
#         # Format the prompt with structured data
#         formatted_prompt = SIGNAL_STRENGTH_PROMPT.format(
#             startup_info=json.dumps(state.structured_pitch_analysis, indent=2),
#             external_validation=json.dumps(state.external_validation_data, indent=2)
#         )
        
#         # Call the LLM
#         client = openai.OpenAI()
#         response = client.chat.completions.create(
#             model="gpt-4o",
#             messages=[
#                 {"role": "system", "content": "You are an investment analyst. Provide your analysis in JSON format."},
#                 {"role": "user", "content": formatted_prompt}  # Use the formatted prompt here
#             ],
#             response_format={"type": "json_object"}
#         )
                
#         signal_result = response.choices[0].message.content.strip()
        
#         # Parse the signal strength result
#         parsed_json = extract_json_from_text(signal_result)
        
#         if parsed_json:
#             new_state.signal_strength = parsed_json
#             logger.info(f"✅ Signal strength evaluation generated: {parsed_json.get('score', 'N/A')}")
#         else:
#             logger.error("❌ Failed to parse signal strength evaluation")
#             new_state.signal_strength = {
#                 "score": 50,
#                 "explanation": "Could not evaluate signal strength due to parsing error",
#                 "label": "Moderate"
#             }
        
#         # Mark this agent as completed
#         if not new_state.completed_agents:
#             new_state.completed_agents = {}
#         new_state.completed_agents["signal_strength"] = True
        
#         return new_state
    
#     except Exception as e:
#         logger.error(f"❌ Error in signal strength evaluation: {str(e)}", exc_info=True)
        
#         # Create minimal updated state for error case
#         new_state = state.model_copy(deep=True)
        
#         # Set default signal strength in case of error
#         new_state.signal_strength = {
#             "score": 50,
#             "explanation": f"Error in signal strength evaluation: {str(e)}",
#             "label": "Moderate"
#         }
        
#         # Mark as completed despite error
#         if not new_state.completed_agents:
#             new_state.completed_agents = {}
#         new_state.completed_agents["signal_strength"] = True
        
#         return new_state

# #######################################
# # Innovation Index Evaluator
# #######################################

# def evaluate_innovation_index(state):
#     """
#     Evaluates how novel and disruptive the startup's solution is.
#     """
#     logger.info("🔥 Evaluating Innovation Index")
    
#     try:
#         # Create a new state to avoid modifying the original
#         new_state = state.model_copy(deep=True)
#         try:
#         # Format the prompt with structured data
#             formatted_prompt = INNOVATION_INDEX_PROMPT.replace(
#                 "{startup_info}", json.dumps(state.structured_pitch_analysis, indent=2)
#             ).replace(
#                 "{external_validation}", json.dumps(state.external_validation_data, indent=2)
#             )
#         except KeyError as ke:
#             # Log the specific format key that's missing
#             logger.error(f"KeyError in Innovation Index prompt format: {str(ke)}")
#             # Use a simplified prompt as fallback
#             formatted_prompt = f"Please evaluate the innovation index of the startup {state.startup_name} based on this information: {json.dumps(state.structured_pitch_analysis)}"
    
#         # Call the LLM
#         client = openai.OpenAI()
#         response = client.chat.completions.create(
#             model="gpt-4o",
#             messages=[
#                 {
#                     "role": "system", 
#                     "content": "You are a technology innovation analyst. Return your analysis as a simple JSON object with numerical scores, without nested code blocks."
#                 },
#                 {
#                     "role": "user", 
#                     "content": formatted_prompt
#                 }
#             ],
#             temperature=0.3,
#         )
        
#         innovation_result = response.choices[0].message.content.strip()
#         parsed_json = None
        
#         # Parse the innovation index result
#         parsed_json = extract_json_from_text(innovation_result)
        
#         if parsed_json and (
#             (isinstance(parsed_json.get("explanation"), str) and "```json" in parsed_json.get("explanation", "")) or
#             any(isinstance(w, str) and w.startswith('"') and ('": [' in w or '",\n' in w) for w in parsed_json.get("weaknesses", []))
#         ):
#             logger.warning("[WARNING] Detected nested JSON in innovation index - attempting specialized cleanup")
            
#             # Attempt to extract the nested JSON in the explanation field
#             nested_json = None
#             if isinstance(parsed_json.get("explanation"), str) and "```json" in parsed_json.get("explanation", ""):
#                 nested_match = re.search(r'```json\s*\n(.*?)```', parsed_json["explanation"], re.DOTALL)
#                 if nested_match:
#                     try:
#                         nested_json = json.loads(nested_match.group(1))
                        
#                         # If we found a nested Innovation_Index structure, use its values
#                         if isinstance(nested_json, dict) and "Innovation_Index" in nested_json:
#                             innovation_data = nested_json["Innovation_Index"]
                            
#                             # Extract the important fields
#                             if "Score" in innovation_data:
#                                 parsed_json["score"] = innovation_data["Score"]
                            
#                             # Extract explanation from the Uniqueness description
#                             if "Evaluation" in innovation_data and "Uniqueness" in innovation_data["Evaluation"]:
#                                 uniqueness = innovation_data["Evaluation"]["Uniqueness"]
#                                 if "Explanation" in uniqueness:
#                                     parsed_json["explanation"] = uniqueness["Explanation"]
                            
#                             # Set a fixed label based on the score
#                             score = parsed_json["score"]
#                             if score >= 80:
#                                 parsed_json["label"] = "High"
#                             elif score >= 60:
#                                 parsed_json["label"] = "Moderate"
#                             else:
#                                 parsed_json["label"] = "Low"
#                     except json.JSONDecodeError:
#                         logger.error("[ERROR] Failed to parse nested JSON in explanation")
            
#             # Clean up the weaknesses array
#             if "weaknesses" in parsed_json:
#                 weaknesses = parsed_json["weaknesses"]
#                 cleaned_weaknesses = []
                
#                 for weakness in weaknesses:
#                     if isinstance(weakness, str):
#                         # Remove quote and formatting artifacts
#                         weakness = weakness.replace('": [', '')
#                         weakness = weakness.replace('",', '')
#                         weakness = weakness.replace('\n', '')
#                         weakness = weakness.replace('"', '')
#                         weakness = weakness.strip()
#                         if weakness:
#                             cleaned_weaknesses.append(weakness)
                
#                 parsed_json["weaknesses"] = cleaned_weaknesses
        
#         if parsed_json:
#             # Ensure all required fields are present
#             if "score" not in parsed_json:
#                 parsed_json["score"] = 50
#             if "label" not in parsed_json:
#                 score = parsed_json["score"]
#                 if score >= 80:
#                     parsed_json["label"] = "High"
#                 elif score >= 60:
#                     parsed_json["label"] = "Moderate"
#                 else:
#                     parsed_json["label"] = "Low"
#             if "explanation" not in parsed_json:
#                 parsed_json["explanation"] = "Innovation level assessment based on technology differentiation and market novelty."
#             if "strengths" not in parsed_json:
#                 parsed_json["strengths"] = []
#             if "weaknesses" not in parsed_json:
#                 parsed_json["weaknesses"] = []
            
#             new_state.innovation_index = parsed_json
#             logger.info(f"[SUCCESS] Innovation index evaluation generated: {parsed_json.get('score', 'N/A')}")
#         else:
#             logger.error("[ERROR] Failed to parse innovation index evaluation")
#             new_state.innovation_index = {
#                 "score": 50,
#                 "explanation": "Could not evaluate innovation index due to parsing error",
#                 "label": "Moderate",
#                 "strengths": [],
#                 "weaknesses": []
#             }
        
#         # Mark this agent as completed
#         if not new_state.completed_agents:
#             new_state.completed_agents = {}
#         new_state.completed_agents["innovation_index"] = True
        
#         return new_state
    
#     except Exception as e:
#         logger.error(f"[ERROR] Error in innovation index evaluation: {str(e)}", exc_info=True)
        
#         # Create minimal updated state for error case
#         new_state = state.model_copy(deep=True)
        
#         # Set default innovation index in case of error
#         new_state.innovation_index = {
#             "score": 50,
#             "explanation": f"Error in innovation index evaluation: {str(e)}",
#             "label": "Moderate",
#             "strengths": [],
#             "weaknesses": []
#         }
        
#         # Mark as completed despite error
#         if not new_state.completed_agents:
#             new_state.completed_agents = {}
#         new_state.completed_agents["innovation_index"] = True
        
#         return new_state

# #######################################
# # Market Pulse Evaluator
# #######################################

# def evaluate_market_pulse(state):
#     """
#     Evaluates the market attractiveness of the startup.
#     """
#     logger.info("🔥 Evaluating Market Pulse")
    
#     try:
#         # Create a new state to avoid modifying the original
#         new_state = state.model_copy(deep=True)
#         try:
#             # Use string replacement instead of format
#             formatted_prompt = MARKET_PULSE_PROMPT.replace(
#                 "{startup_info}", json.dumps(state.structured_pitch_analysis, indent=2)
#             ).replace(
#                 "{external_validation}", json.dumps(state.external_validation_data, indent=2)
#             )
#         except Exception as e:
#             logger.error(f"Error formatting Market Pulse prompt: {str(e)}")
#             formatted_prompt = f"Please evaluate the market pulse of the startup {state.startup_name} based on this information: {json.dumps(state.structured_pitch_analysis)}"
        
#         # Call the LLM
#         client = openai.OpenAI()
#         response = client.chat.completions.create(
#             model="gpt-4o",
#             messages=[
#                 {
#                     "role": "system", 
#                     "content": "You are a market research analyst."
#                 },
#                 {
#                     "role": "user", 
#                     "content": formatted_prompt
#                 }
#             ],
#             temperature=0.3,
#         )
        
#         market_result = response.choices[0].message.content.strip()
        
#         # Parse the market pulse result
#         parsed_json = extract_json_from_text(market_result)
        
#         if parsed_json:
#             new_state.market_pulse = parsed_json
#             logger.info(f"✅ Market pulse evaluation generated: {parsed_json.get('score', 'N/A')}")
#         else:
#             logger.error("❌ Failed to parse market pulse evaluation")
#             new_state.market_pulse = {
#                 "score": 50,
#                 "explanation": "Could not evaluate market pulse due to parsing error",
#                 "label": "Moderate"
#             }
        
#         # Mark this agent as completed
#         if not new_state.completed_agents:
#             new_state.completed_agents = {}
#         new_state.completed_agents["market_pulse"] = True
        
#         return new_state
    
#     except Exception as e:
#         logger.error(f"❌ Error in market pulse evaluation: {str(e)}", exc_info=True)
        
#         # Create minimal updated state for error case
#         new_state = state.model_copy(deep=True)
        
#         # Set default market pulse in case of error
#         new_state.market_pulse = {
#             "score": 50,
#             "explanation": f"Error in market pulse evaluation: {str(e)}",
#             "label": "Moderate"
#         }
        
#         # Mark as completed despite error
#         if not new_state.completed_agents:
#             new_state.completed_agents = {}
#         new_state.completed_agents["market_pulse"] = True
        
#         return new_state
    
# def evaluate_financial_viability(state):
#     """
#     Evaluates the financial viability of the startup.
#     """
#     logger.info("💰 Evaluating Financial Viability")
    
#     try:
#         # Create a new state to avoid modifying the original
#         new_state = state.model_copy(deep=True)
#         try:
#             # Use string replacement instead of format
#             formatted_prompt = FINANCIAL_VIABILITY_PROMPT.replace(
#                 "{startup_info}", json.dumps(state.structured_pitch_analysis, indent=2)
#             ).replace(
#                 "{external_validation}", json.dumps(state.external_validation_data, indent=2)
#             )
#         except Exception as e:
#             logger.error(f"Error formatting Financial Viability prompt: {str(e)}")
#             formatted_prompt = f"Please evaluate the financial viability of the startup {state.startup_name} based on this information: {json.dumps(state.structured_pitch_analysis)}"
        
#         # Call the LLM
#         client = openai.OpenAI()
#         response = client.chat.completions.create(
#             model="gpt-4o",
#             messages=[
#                 {
#                     "role": "system", 
#                     "content": "You are a financial analyst specializing in startup investment evaluation."
#                 },
#                 {
#                     "role": "user", 
#                     "content": formatted_prompt
#                 }
#             ],
#             temperature=0.3,
#         )
        
#         financial_result = response.choices[0].message.content.strip()
        
#         # Parse the financial viability result
#         parsed_json = extract_json_from_text(financial_result)
        
#         if parsed_json:
#             new_state.financial_viability_score = parsed_json
#             logger.info(f"✅ Financial viability evaluation generated: {parsed_json.get('score', 'N/A')}")
#         else:
#             logger.error("❌ Failed to parse financial viability evaluation")
#             new_state.financial_viability_score = {
#                 "score": 50,
#                 "explanation": "Could not evaluate financial viability due to parsing error",
#                 "label": "Moderate"
#             }
        
#         # Mark this agent as completed
#         if not new_state.completed_agents:
#             new_state.completed_agents = {}
#         new_state.completed_agents["financial_viability"] = True
        
#         return new_state
    
#     except Exception as e:
#         logger.error(f"❌ Error in financial viability evaluation: {str(e)}", exc_info=True)
        
#         # Create minimal updated state for error case
#         new_state = state.model_copy(deep=True)
        
#         # Set default financial viability in case of error
#         new_state.financial_viability_score = {
#             "score": 50,
#             "explanation": f"Error in financial viability evaluation: {str(e)}",
#             "label": "Moderate"
#         }
        
#         # Mark as completed despite error
#         if not new_state.completed_agents:
#             new_state.completed_agents = {}
#         new_state.completed_agents["financial_viability"] = True
        
#         return new_state
        
# #######################################
# # Thesis Matching Agent
# #######################################

# def match_thesis(state):
#     """
#     Matches the startup against the investor thesis.
#     """
#     logger.info("🔥 Thesis Matching Agent started")
    
#     try:
#         # Create a new state to avoid modifying the original
#         new_state = state.model_copy(deep=True)
        
#         # Format the prompt with all gathered data
#         formatted_prompt = THESIS_MATCHING_PROMPT.format(
#             investor_profile=json.dumps(state.investor_data, indent=2),
#             startup_info=json.dumps(state.structured_pitch_analysis, indent=2),
#             external_validation=json.dumps(state.external_validation_data, indent=2)
#         )
        
#         # Call the LLM
#         client = openai.OpenAI()
#         response = client.chat.completions.create(
#             model="gpt-4o",
#             messages=[
#                 {
#                     "role": "system", 
#                     "content": "You are an expert investment analyst who matches startup opportunities with investor criteria."
#                 },
#                 {
#                     "role": "user", 
#                     "content": formatted_prompt
#                 }
#             ],
#             temperature=0.3,
#         )
        
#         thesis_result = response.choices[0].message.content.strip()
        
#         # Parse the thesis matching result
#         parsed_json = extract_json_from_text(thesis_result)
        
#         if parsed_json:
#             new_state.thesis_matching_data = parsed_json
            
#             # Extract thesis fit score if already calculated by the agent
#             if "thesis_fit_score" in parsed_json and isinstance(parsed_json["thesis_fit_score"], (int, float)):
#                 new_state.thesis_fit_score = float(parsed_json.get("thesis_fit_score", 0))
#                 logger.info(f"✅ Using agent-provided thesis fit score: {new_state.thesis_fit_score}")
#             else:
#                 # Calculate Thesis Fit Score using the weighted scoring mechanism
#                 logger.info("⚙️ Calculating weighted Thesis Fit Score using component scores")
                
#                 # ----- COMPONENT 1: SIGNAL STRENGTH (15%) -----
#                 # Problem Statement & Credibility Check
#                 signal_strength_raw = 50  # Default score if not available
                
#                 if hasattr(state, "signal_strength") and isinstance(state.signal_strength, dict):
#                     if "score" in state.signal_strength:
#                         signal_strength_raw = float(state.signal_strength["score"])
                    
#                 signal_strength_weighted = signal_strength_raw * 0.15
#                 logger.info(f"📊 Signal Strength: {signal_strength_raw} × 0.15 = {signal_strength_weighted}")
                
#                 # ----- COMPONENT 2: MARKET FIT (25%) -----
#                 market_fit_raw = 50  # Default score if not available
                
#                 # Try to get from market_pulse or from a dedicated field
#                 if hasattr(state, "market_pulse") and isinstance(state.market_pulse, dict):
#                     if "market_fit_score" in state.market_pulse:
#                         market_fit_raw = float(state.market_pulse["market_fit_score"])
#                     elif "score" in state.market_pulse:
#                         market_fit_raw = float(state.market_pulse["score"])
                
#                 # Also check if there's a dedicated market_fit_score component
#                 if hasattr(state, "market_fit_score") and isinstance(state.market_fit_score, dict):
#                     if "score" in state.market_fit_score:
#                         market_fit_raw = float(state.market_fit_score["score"])
                
#                 market_fit_weighted = market_fit_raw * 0.25
#                 logger.info(f"📊 Market Fit: {market_fit_raw} × 0.25 = {market_fit_weighted}")
                
#                 # ----- COMPONENT 3: TRACTION (15%) -----
#                 traction_raw = 50  # Default score if not available
                
#                 # Check for dedicated traction component
#                 if hasattr(state, "traction_score") and isinstance(state.traction_score, dict):
#                     if "score" in state.traction_score:
#                         traction_raw = float(state.traction_score["score"])
                
#                 # Also check if market_pulse has traction data
#                 if hasattr(state, "market_pulse") and isinstance(state.market_pulse, dict):
#                     if "traction_score" in state.market_pulse:
#                         traction_raw = float(state.market_pulse["traction_score"])
                
#                 traction_weighted = traction_raw * 0.15
#                 logger.info(f"📊 Traction: {traction_raw} × 0.15 = {traction_weighted}")
                
#                 # ----- COMPONENT 4: TECH & PRODUCT MATURITY (20%) -----
#                 tech_maturity_raw = 50  # Default score if not available
                
#                 # Check for dedicated tech maturity component
#                 if hasattr(state, "tech_maturity_score") and isinstance(state.tech_maturity_score, dict):
#                     if "score" in state.tech_maturity_score:
#                         tech_maturity_raw = float(state.tech_maturity_score["score"])
                
#                 # Also check innovation_index for tech score
#                 if hasattr(state, "innovation_index") and isinstance(state.innovation_index, dict):
#                     if "tech_score" in state.innovation_index:
#                         tech_maturity_raw = float(state.innovation_index["tech_score"])
#                     elif "score" in state.innovation_index:
#                         tech_maturity_raw = float(state.innovation_index["score"])
                
#                 tech_maturity_weighted = tech_maturity_raw * 0.20
#                 logger.info(f"📊 Tech & Product Maturity: {tech_maturity_raw} × 0.20 = {tech_maturity_weighted}")
                
#                 # ----- COMPONENT 5: TEAM STRENGTH (15%) -----
#                 team_strength_raw = 50  # Default score if not available
                
#                 # Check for dedicated team strength component
#                 if hasattr(state, "team_strength_score") and isinstance(state.team_strength_score, dict):
#                     if "score" in state.team_strength_score:
#                         team_strength_raw = float(state.team_strength_score["score"])
                
#                 # Check if innovation_index has team score
#                 if hasattr(state, "innovation_index") and isinstance(state.innovation_index, dict):
#                     if "team_score" in state.innovation_index:
#                         team_strength_raw = float(state.innovation_index["team_score"])
                
#                 team_strength_weighted = team_strength_raw * 0.15
#                 logger.info(f"📊 Team Strength: {team_strength_raw} × 0.15 = {team_strength_weighted}")
                
#                 # ----- COMPONENT 6: FINANCIAL VIABILITY (10%) -----
#                 financial_viability_raw = 50  # Default score if not available
                
#                 # Check for dedicated financial viability component
#                 if hasattr(state, "financial_viability_score") and isinstance(state.financial_viability_score, dict):
#                     if "score" in state.financial_viability_score:
#                         financial_viability_raw = float(state.financial_viability_score["score"])
                
#                 # Check thesis matching for financial details
#                 if isinstance(parsed_json, dict) and "financial_viability" in parsed_json:
#                     if isinstance(parsed_json["financial_viability"], dict) and "score" in parsed_json["financial_viability"]:
#                         financial_viability_raw = float(parsed_json["financial_viability"]["score"])
#                     elif isinstance(parsed_json["financial_viability"], (int, float)):
#                         financial_viability_raw = float(parsed_json["financial_viability"])
                
#                 financial_viability_weighted = financial_viability_raw * 0.10
#                 logger.info(f"📊 Financial Viability: {financial_viability_raw} × 0.10 = {financial_viability_weighted}")
                
#                 # ----- CALCULATE FINAL SCORE -----
#                 # Add all weighted components for the final thesis fit score
#                 thesis_fit_score = (
#                     signal_strength_weighted +
#                     market_fit_weighted +
#                     traction_weighted +
#                     tech_maturity_weighted +
#                     team_strength_weighted +
#                     financial_viability_weighted
#                 )
                
#                 # Round to the nearest integer
#                 new_state.thesis_fit_score = round(thesis_fit_score)
                
#                 # Log the final calculation breakdown
#                 logger.info(f"📝 THESIS FIT SCORE CALCULATION:")
#                 logger.info(f"  Signal Strength:       {signal_strength_raw} × 0.15 = {signal_strength_weighted}")
#                 logger.info(f"  Market Fit:            {market_fit_raw} × 0.25 = {market_fit_weighted}")
#                 logger.info(f"  Traction:              {traction_raw} × 0.15 = {traction_weighted}")
#                 logger.info(f"  Tech & Product:        {tech_maturity_raw} × 0.20 = {tech_maturity_weighted}")
#                 logger.info(f"  Team Strength:         {team_strength_raw} × 0.15 = {team_strength_weighted}")
#                 logger.info(f"  Financial Viability:   {financial_viability_raw} × 0.10 = {financial_viability_weighted}")
#                 logger.info(f"  TOTAL THESIS FIT SCORE: {new_state.thesis_fit_score}")
            
#             logger.info(f"✅ Thesis matching evaluation generated with score: {new_state.thesis_fit_score}")
#         else:
#             logger.error("❌ Failed to parse thesis matching evaluation")
#             new_state.thesis_matching_data = {
#                 "error": "Could not evaluate thesis matching due to parsing error",
#                 "thesis_fit_score": 50
#             }
#             new_state.thesis_fit_score = 50
        
#         # Mark this agent as completed
#         if not new_state.completed_agents:
#             new_state.completed_agents = {}
#         new_state.completed_agents["thesis_matching_analysis"] = True
        
#         return new_state
    
#     except Exception as e:
#         logger.error(f"❌ Error in thesis matching: {str(e)}", exc_info=True)
        
#         # Create minimal updated state for error case
#         new_state = state.model_copy(deep=True)
        
#         # Set default thesis matching in case of error
#         new_state.thesis_matching_data = {
#             "error": f"Error in thesis matching: {str(e)}",
#             "thesis_fit_score": 50
#         }
#         new_state.thesis_fit_score = 50
        
#         # Mark as completed despite error
#         if not new_state.completed_agents:
#             new_state.completed_agents = {}
#         new_state.completed_agents["thesis_matching_analysis"] = True
        
#         return new_state        
# #######################################
# # Investment Summary Agent
# #######################################

# def generate_investment_summary(state):
#     """
#     Generates a concise investment summary and structures it for easy frontend mapping.
#     """
#     logger.info("🔥 Investment Summary Agent started")
    
#     try:
#         # Create a new state to avoid modifying the original
#         new_state = state.model_copy(deep=True)
        
#         # Format the prompt with all gathered data
#         formatted_prompt = f"""
#         Create a concise executive summary for {state.startup_name} following this brief structure:

#         Executive Summary: {state.startup_name}
#         ________________________________________
        
#         Problem & Solution
#         [2-3 sentences about the core problem and solution. Include key metrics if available.]
        
#         Market & Business Model
#         [2-3 sentences about market size, business model, and key differentiators.]
        
#         Key Strengths
#         [3 bullet points highlighting main advantages.]
        
#         Key Risks
#         [3 bullet points highlighting main risks.]
        
#         Investment Thesis
#         [2-3 sentences about why this is a compelling investment opportunity.]

#         ### Startup Information
#         {json.dumps(state.structured_pitch_analysis, indent=2)}

#         ### Investor Profile
#         {json.dumps(state.investor_data, indent=2)}

#         ### Component Scores
#         Signal Strength: {json.dumps(state.signal_strength, indent=2)}
#         Innovation Index: {json.dumps(state.innovation_index, indent=2)}
#         Market Pulse: {json.dumps(state.market_pulse, indent=2)}
#         Financial Viability: {json.dumps(state.financial_viability_score, indent=2)}

#         Keep the summary concise and focused on the most important points. Use specific numbers and metrics where available.
#         """
        
#         # Call the LLM
#         client = openai.OpenAI()
#         response = client.chat.completions.create(
#             model="gpt-4",
#             messages=[
#                 {
#                     "role": "system", 
#                     "content": "You are an expert investment analyst creating concise executive summaries. Focus on key points and use specific data where available."
#                 },
#                 {
#                     "role": "user", 
#                     "content": formatted_prompt
#                 }
#             ],
#             temperature=0.3,
#         )
        
#         summary_result = response.choices[0].message.content.strip()
        
#         # Store the executive summary in both formats - as full text and structured format
#         structured_format = {
#             "title": f"Executive Summary: {state.startup_name}",
#             "problem_solution": extract_and_validate_section(summary_result, "Problem & Solution", "Market & Business Model"),
#             "market_business": extract_and_validate_section(summary_result, "Market & Business Model", "Key Strengths"),
#             "strengths": extract_and_validate_section(summary_result, "Key Strengths", "Key Risks"),
#             "risks": extract_and_validate_section(summary_result, "Key Risks", "Investment Thesis"),
#             "investment_thesis": extract_and_validate_section(summary_result, "Investment Thesis", "")
#         }
        
#         # Set both formats in the state
#         new_state.executive_summary = {
#             "full_text": summary_result,
#             "structured_format": structured_format
#         }
#         logger.info(f"✅ Concise investment summary generated: {len(summary_result)} characters")
        
#         # Mark this agent as completed
#         if not new_state.completed_agents:
#             new_state.completed_agents = {}
#         new_state.completed_agents["investment_summary"] = True
        
#         return new_state
    
#     except Exception as e:
#         logger.error(f"❌ Error in investment summary generation: {str(e)}", exc_info=True)
        
#         # Create minimal updated state for error case
#         new_state = state.model_copy(deep=True)
        
#         # Set default investment summary in case of error
#         new_state.executive_summary = {
#             "full_text": f"Error generating investment summary: {str(e)}",
#             "structured_format": {
#                 "title": f"Executive Summary: {state.startup_name}",
#                 "problem_solution": {"content": "Error in generating problem and solution overview", "status": "error"},
#                 "market_business": {"content": "Error in generating market and business model overview", "status": "error"},
#                 "strengths": {"content": "Error in generating key strengths", "status": "error"},
#                 "risks": {"content": "Error in generating key risks", "status": "error"},
#                 "investment_thesis": {"content": "Error in generating investment thesis", "status": "error"}
#             }
#         }
        
#         # Mark as completed despite error
#         if not new_state.completed_agents:
#             new_state.completed_agents = {}
#         new_state.completed_agents["investment_summary"] = True
        
#         return new_state
    
# # Add helper function that was referenced but not defined
# def extract_and_validate_section(text, section_start, section_end=""):
#     """
#     Extract content between two section markers in the summary text.
#     Returns a dict with content and status.
#     """
#     try:
#         # Find the starting position
#         start_marker = f"🔍 {section_start}" if "🔍" in section_start else section_start
#         end_marker = f"🔍 {section_end}" if section_end and "🔍" in section_end else section_end
        
#         start_pos = text.find(start_marker)
#         if start_pos == -1:
#             # Try without emoji
#             clean_start = section_start.replace("🔍 ", "")
#             start_pos = text.find(clean_start)
#             if start_pos == -1:
#                 return {"content": f"Section '{section_start}' not found", "status": "missing"}
            
#             # Adjust position to start of the section name
#             start_pos += len(clean_start)
#         else:
#             # Adjust position to end of the section name
#             start_pos += len(start_marker)
        
#         # Find the ending position
#         if section_end:
#             end_pos = text.find(end_marker, start_pos)
#             if end_pos == -1:
#                 # Try without emoji
#                 clean_end = section_end.replace("🔍 ", "")
#                 end_pos = text.find(clean_end, start_pos)
#                 if end_pos == -1:
#                     # If end marker not found, take everything until the end
#                     content = text[start_pos:].strip()
#                 else:
#                     content = text[start_pos:end_pos].strip()
#             else:
#                 content = text[start_pos:end_pos].strip()
#         else:
#             # If no end section specified, take everything until the end
#             content = text[start_pos:].strip()
        
#         return {"content": content, "status": "valid"}
        
#     except Exception as e:
#         return {"content": f"Error extracting section: {str(e)}", "status": "error"}

# #######################################
# # Main Workflow Function
# #######################################

# def run_investment_analysis(s3_url, investor_data, extracted_text, startup_name=None):
#     """Main function to run the investment analysis workflow with thread-based parallel processing."""
#     logger.info("Starting Enhanced Investment Analysis Workflow with Thread-based Parallelization")
    
#     start_time = datetime.utcnow()
    
#     try:
#         # Initialize the state
#         initial_state = InvestmentAnalysisState(
#             s3_url=s3_url,
#             investor_data=investor_data,
#             extracted_text=extracted_text,
#             startup_name=startup_name if startup_name else "Unknown Startup"
#         )
        
#         logger.info(f"Starting analysis for startup: {initial_state.startup_name}")
        
#         # Step 1: Process pitch deck (must be sequential)
#         logger.info("Step 1: Processing pitch deck")
#         pitch_state = process_pitch_deck(initial_state)
        
#         # Step 2: External validation (must be sequential after pitch processing)
#         logger.info("Step 2: Validating with external data")
#         validation_state = validate_external_data(pitch_state)
        
#         # Step 3: Run parallel evaluations using ThreadPoolExecutor
#         logger.info("Step 3: Running parallel evaluations")
#         with ThreadPoolExecutor(max_workers=4) as executor:
#             # Submit all evaluation tasks
#             signal_future = executor.submit(evaluate_signal_strength, validation_state.model_copy(deep=True))
#             innovation_future = executor.submit(evaluate_innovation_index, validation_state.model_copy(deep=True))
#             market_future = executor.submit(evaluate_market_pulse, validation_state.model_copy(deep=True))
#             financial_future = executor.submit(evaluate_financial_viability, validation_state.model_copy(deep=True))
            
#             # Wait for all futures to complete
#             signal_result = signal_future.result()
#             innovation_result = innovation_future.result()
#             market_result = market_future.result()
#             financial_result = financial_future.result()
        
#         # Step 4: Merge results into a single state
#         logger.info("Step 4: Merging parallel evaluation results")
#         merged_state = validation_state.model_copy(deep=True)
        
#         # Copy evaluation results
#         merged_state.signal_strength = signal_result.signal_strength
#         merged_state.innovation_index = innovation_result.innovation_index
#         merged_state.market_pulse = market_result.market_pulse
#         merged_state.financial_viability_score = financial_result.financial_viability_score
        
#         # Copy component scores if they exist in the results
#         if hasattr(signal_result, 'market_fit_score') and signal_result.market_fit_score:
#             merged_state.market_fit_score = signal_result.market_fit_score
            
#         if hasattr(market_result, 'traction_score') and market_result.traction_score:
#             merged_state.traction_score = market_result.traction_score
            
#         if hasattr(innovation_result, 'tech_maturity_score') and innovation_result.tech_maturity_score:
#             merged_state.tech_maturity_score = innovation_result.tech_maturity_score
            
#         if hasattr(innovation_result, 'team_strength_score') and innovation_result.team_strength_score:
#             merged_state.team_strength_score = innovation_result.team_strength_score
        
#         # Merge all completed_agents flags
#         if not merged_state.completed_agents:
#             merged_state.completed_agents = {}
            
#         if signal_result.completed_agents:
#             merged_state.completed_agents.update(signal_result.completed_agents)
#         if innovation_result.completed_agents:
#             merged_state.completed_agents.update(innovation_result.completed_agents)
#         if market_result.completed_agents:
#             merged_state.completed_agents.update(market_result.completed_agents)
#         if financial_result.completed_agents:
#             merged_state.completed_agents.update(financial_result.completed_agents)
        
#         # Merge missing data flags
#         if hasattr(signal_result, 'missing_data_flags') and signal_result.missing_data_flags:
#             if not merged_state.missing_data_flags:
#                 merged_state.missing_data_flags = {}
#             merged_state.missing_data_flags.update(signal_result.missing_data_flags)
        
#         # Step 5: Complete the remaining sequential steps
#         logger.info("Step 5: Performing thesis matching")
#         thesis_state = match_thesis(merged_state)
        
#         logger.info("Step 6: Generating investment summary")
#         final_state = generate_investment_summary(thesis_state)
       

#         # Calculate processing time
#         end_time = datetime.utcnow()
#         processing_time = (end_time - start_time).total_seconds()
#         logger.info(f"Analysis completed in {processing_time:.2f} seconds")
        
#         # Format the result for API response
#         formatted_result = format_analysis_result(final_state)
#         print(f"formatted_result : {formatted_result} \n" )
#         logger.info(f"✅ Parallel investment analysis workflow completed successfully")
#         return formatted_result
    
#     except Exception as e:
#         end_time = datetime.utcnow()
#         processing_time = (end_time - start_time).total_seconds()
#         logger.error(f"❌ Parallel workflow failed after {processing_time:.2f} seconds: {str(e)}", exc_info=True)
        
#         # Create a basic result with error information
#         error_result = {
#             "error": f"Analysis failed: {str(e)}",
#             "startup_name": initial_state.startup_name if 'initial_state' in locals() else "Unknown Startup",
#             "thesis_fit_score": 0,
#             "executive_summary": f"Error during analysis: {str(e)}",
#             "detailed_analysis": {}
#         }
        
#         return error_result

# #parallel
# # def run_investment_analysis(s3_url, investor_data, extracted_text, startup_name=None):
# #     """Main function to run the investment analysis workflow with parallel processing."""
# #     logger.info("🚀 Starting Enhanced Investment Analysis Workflow with Parallel Processing")
    
# #     # Initialize the state
# #     initial_state = InvestmentAnalysisState(
# #         s3_url=s3_url,
# #         investor_data=investor_data,
# #         extracted_text=extracted_text,
# #         startup_name=startup_name if startup_name else "Unknown Startup"
# #     )
    
# #     # Create the workflow graph
# #     workflow = StateGraph(InvestmentAnalysisState)
    
# #     # Add all the agent nodes
# #     workflow.add_node("pitch_deck_processing", process_pitch_deck)
# #     workflow.add_node("external_data_validation", validate_external_data)
# #     workflow.add_node("signal_strength_evaluation", evaluate_signal_strength)
# #     workflow.add_node("innovation_index_evaluation", evaluate_innovation_index)
# #     workflow.add_node("market_pulse_evaluation", evaluate_market_pulse)
# #     workflow.add_node("financial_viability_evaluation", evaluate_financial_viability)
# #     workflow.add_node("thesis_matching_analysis", match_thesis)
# #     workflow.add_node("investment_summary", generate_investment_summary)
    
# #     # Define branching and merging nodes for parallelization
# #     # Conditional for handling branch completion
# #     def all_evaluations_complete(state):
# #         completed = state.completed_agents
# #         required = ["signal_strength", "innovation_index", "market_pulse", "financial_viability"]
# #         return all(completed.get(r, False) for r in required)
    
# #     # Define the workflow execution order
# #     workflow.add_edge("pitch_deck_processing", "external_data_validation")
    
# #     # Create parallel branches after external validation
# #     workflow.add_edge("external_data_validation", "signal_strength_evaluation")
# #     workflow.add_edge("external_data_validation", "innovation_index_evaluation")
# #     workflow.add_edge("external_data_validation", "market_pulse_evaluation")
# #     workflow.add_edge("external_data_validation", "financial_viability_evaluation")
    
# #     # Conditional merging - only proceed when all evaluations are complete
# #     workflow.add_conditional_edges(
# #         "signal_strength_evaluation",
# #         all_evaluations_complete,
# #         {
# #             True: "thesis_matching_analysis",
# #             False: END  # END here means stop this branch, not the whole graph
# #         }
# #     )
    
# #     workflow.add_conditional_edges(
# #         "innovation_index_evaluation",
# #         all_evaluations_complete,
# #         {
# #             True: "thesis_matching_analysis",
# #             False: END
# #         }
# #     )
    
# #     workflow.add_conditional_edges(
# #         "market_pulse_evaluation",
# #         all_evaluations_complete,
# #         {
# #             True: "thesis_matching_analysis",
# #             False: END
# #         }
# #     )
    
# #     workflow.add_conditional_edges(
# #         "financial_viability_evaluation",
# #         all_evaluations_complete,
# #         {
# #             True: "thesis_matching_analysis",
# #             False: END
# #         }
# #     )
    
# #     # Final steps remain sequential
# #     workflow.add_edge("thesis_matching_analysis", "investment_summary")
# #     workflow.add_edge("investment_summary", END)
    
# #     # Set entry point
# #     workflow.set_entry_point("pitch_deck_processing")
    
# #     # Compile and run the workflow
# #     try:
# #         app = workflow.compile()
# #         result = app.invoke(initial_state)
        
# #         # Format the result for API response
# #         formatted_result = format_analysis_result(result)
# #         logger.info("✅ Investment analysis workflow completed successfully")
# #         return formatted_result
# #     except Exception as e:
# #         logger.error(f"❌ LangGraph workflow failed: {str(e)}", exc_info=True)
# #         return {
# #             "error": f"Analysis failed: {str(e)}",
# #             "startup_name": initial_state.startup_name or "Unknown Startup",
# #             "thesis_fit_score": 0,
# #             "executive_summary": f"Error during analysis: {str(e)}",
# #             "detailed_analysis": {}
# #         }
# #OG
# # def run_investment_analysis(s3_url, investor_data, extracted_text, startup_name=None):
# #     """Main function to run the complete investment analysis workflow."""
# #     logger.info("🚀 Starting Enhanced Investment Analysis Workflow")
    
# #     # Initialize the state
# #     initial_state = InvestmentAnalysisState(
# #         s3_url=s3_url,
# #         investor_data=investor_data,
# #         extracted_text=extracted_text,
# #         startup_name=startup_name if startup_name else "Unknown Startup"
# #     )
    
# #     # Create the workflow graph
# #     workflow = StateGraph(InvestmentAnalysisState)
    
# #     # Add all the agent nodes
# #     workflow.add_node("pitch_deck_processing", process_pitch_deck)
# #     workflow.add_node("external_data_validation", validate_external_data)
# #     workflow.add_node("signal_strength_evaluation", evaluate_signal_strength)
# #     workflow.add_node("innovation_index_evaluation", evaluate_innovation_index)
# #     workflow.add_node("market_pulse_evaluation", evaluate_market_pulse)
# #     workflow.add_node("financial_viability_evaluation", evaluate_financial_viability)
# #     workflow.add_node("thesis_matching_analysis", match_thesis)
# #     workflow.add_node("investment_summary", generate_investment_summary)
    
# #     # Define the workflow execution order
# #     workflow.set_entry_point("pitch_deck_processing")
    
# #     # Ensure external validation happens before signal strength
# #     workflow.add_edge("pitch_deck_processing", "external_data_validation")
# #     workflow.add_edge("external_data_validation", "signal_strength_evaluation")
# #     workflow.add_edge("signal_strength_evaluation", "innovation_index_evaluation")
# #     workflow.add_edge("innovation_index_evaluation", "market_pulse_evaluation")
# #     workflow.add_edge("market_pulse_evaluation", "financial_viability_evaluation")
# #     workflow.add_edge("financial_viability_evaluation", "thesis_matching_analysis")
# #     workflow.add_edge("thesis_matching_analysis", "investment_summary")
# #     workflow.add_edge("investment_summary", END)
    
# #     # Compile and run the workflow
# #     try:
# #         app = workflow.compile()
# #         result = app.invoke(initial_state)
        
# #         # Format the result for API response
# #         formatted_result = format_analysis_result(result)
# #         logger.info("✅ Investment analysis workflow completed successfully")
# #         return formatted_result
# #     except Exception as e:
# #         logger.error(f"❌ LangGraph workflow failed: {str(e)}", exc_info=True)
# #         return {
# #             "error": f"Analysis failed: {str(e)}",
# #             "startup_name": initial_state.startup_name or "Unknown Startup",
# #             "thesis_fit_score": 0,
# #             "executive_summary": f"Error during analysis: {str(e)}",
# #             "detailed_analysis": {}
# #         }

# def format_analysis_result(result):
#     """Format the analysis result for API response with consistent detailed_analysis structure."""
#     try:
#         # Convert result to dictionary if needed
#         if isinstance(result, dict):
#             state_dict = result
#         else:
#             state_dict = result.dict()
        
#         # Extract startup name
#         startup_name = state_dict.get('startup_name', 'Unknown Startup')
        
#         # Get executive summary
#         executive_summary = {
#             "full_text": state_dict.get("executive_summary", {}).get("full_text", ""),
#             "structured_data": state_dict.get("executive_summary", {}).get("structured_format", {})
#         }
        
#         # Format detailed analysis with consistent structure
#         detailed_analysis = {
#             "Signal Strength": state_dict.get("signal_strength", {}),
#             "Innovation Index": state_dict.get("innovation_index", {}),
#             "Market Pulse": state_dict.get("market_pulse", {}),
#             "Thesis Fit": {}
#         }
        
#         # Properly format thesis_fit data
#         thesis_fit_data = state_dict.get("thesis_matching_data", {})
#         if isinstance(thesis_fit_data, str):
#             try:
#                 thesis_fit_data = json.loads(thesis_fit_data)
#             except:
#                 thesis_fit_data = {
#                     "thesis_fit_score": state_dict.get("thesis_fit_score", 0),
#                     "overall_recommendation": "Error in Processing"
#                 }
        
#         # Ensure thesis_fit has all required fields
#         detailed_analysis["Thesis Fit"] = {
#             "thesis_fit_score": thesis_fit_data.get("thesis_fit_score", state_dict.get("thesis_fit_score", 0)),
#             "overall_recommendation": thesis_fit_data.get("overall_recommendation", "Partially Aligned"),
#             "category_scores": thesis_fit_data.get("category_scores", {}),
#             "strongest_alignment_points": thesis_fit_data.get("strongest_alignment_points", []),
#             "concerning_misalignment_points": thesis_fit_data.get("concerning_misalignment_points", []),
#             "detailed_recommendation": thesis_fit_data.get("detailed_recommendation", "")
#         }
        
#         # Ensure other analysis components have consistent structure
#         for key in ["Signal Strength", "Innovation Index", "Market Pulse"]:
#             if not detailed_analysis[key]:
#                 detailed_analysis[key] = {
#                     "score": 0,
#                     "label": "Not Evaluated",
#                     "explanation": f"{key} could not be evaluated.",
#                     "strengths": [],
#                     "weaknesses": []
#                 }
#             else:
#                 # Ensure each component has basic fields
#                 component = detailed_analysis[key]
#                 if "score" not in component:
#                     component["score"] = 0
#                 if "label" not in component:
#                     component["label"] = "Not Labeled"
#                 if "explanation" not in component:
#                     component["explanation"] = ""
#                 if "strengths" not in component:
#                     component["strengths"] = []
#                 if "weaknesses" not in component:
#                     component["weaknesses"] = []
        
#         # Format the structured output for API response
#         return {
#             "id": str(id(result)),
#             "startup_name": startup_name,
#             "investor_data": state_dict.get("investor_data", {}),
#             "thesis_fit_score": state_dict.get("thesis_fit_score", 0),
#             "executive_summary": executive_summary,
#             "detailed_analysis": detailed_analysis,
#             "missing_data_flags": state_dict.get("missing_data_flags", {}),
#             "structured_pitch_analysis": state_dict.get("structured_pitch_analysis", {}),
#             "external_validation": state_dict.get("external_validation_data", {})
#         }
#     except Exception as e:
#         logger.error(f"❌ Error formatting analysis result: {str(e)}", exc_info=True)
#         return {
#             "error": f"Error formatting analysis result: {str(e)}",
#             "startup_name": "Unknown",
#             "thesis_fit_score": 0,
#             "detailed_analysis": {
#                 "Signal Strength": {"score": 0, "label": "Error", "explanation": "Processing error"},
#                 "Innovation Index": {"score": 0, "label": "Error", "explanation": "Processing error"},
#                 "Market Pulse": {"score": 0, "label": "Error", "explanation": "Processing error"},
#                 "Thesis Fit": {"thesis_fit_score": 0, "overall_recommendation": "Error in Processing"}
#             }
#         }



import os
import logging
from typing import Dict, Any, Optional

# Import the orchestrator
from orchestrator import AgentOrchestrator

# Configure logging
logger = logging.getLogger(__name__)

def run_investment_analysis(
    s3_url: str,
    investor_data: Dict[str, Any],
    extracted_text: str,
    startup_name: Optional[str] = None
) -> Dict[str, Any]:
    try:
        # First, try to get the pitch_id from the database or generate one
        pitch_id = get_or_create_pitch_id(s3_url, extracted_text)
        
        # Get the investor_id from the investor_data
        investor_id = investor_data.get('investor_id', 0)
        
        logger.info(f"Starting investment analysis for pitch_id: {pitch_id}")
        
        # Initialize the AgentOrchestrator
        orchestrator = AgentOrchestrator()
        
        # Run the orchestration workflow
        success, final_result = orchestrator.orchestrate(
            pitch_id=pitch_id,
            investor_id=investor_id
        )
        
        # Check if orchestration was successful
        if not success:
            logger.error("Orchestration workflow failed")
            return {
                "error": "Investment analysis failed",
                "startup_name": startup_name or "Unknown Startup"
            }
        
        # Extract startup name from pitch_deck_data if available
        if "pitch_deck_data" in final_result and final_result["pitch_deck_data"] and "Startup Name" in final_result["pitch_deck_data"]:
            startup_name = final_result["pitch_deck_data"]["Startup Name"]
            logger.info(f"Extracted startup name from pitch_deck_data: {startup_name}")
        elif "Executive Summary" in final_result and final_result["Executive Summary"]:
            startup_name = final_result["Executive Summary"]
            logger.info(f"Using Executive Summary as startup name: {startup_name}")
        
        # Enhance the result with additional context
        final_result['s3_url'] = s3_url
        final_result['pitch_id'] = pitch_id
        final_result['investor_id'] = investor_id
        # Update the startup_name with the extracted value
        final_result['startup_name'] = startup_name or "Unknown Startup"
        
        logger.info(f"Final startup name set to: {final_result['startup_name']}")
        logger.info("Investment analysis completed successfully")
        return final_result
        
    except Exception as e:
        logger.error(f"Unexpected error in investment analysis: {str(e)}", exc_info=True)
        return {
            "error": f"Comprehensive analysis failed: {str(e)}",
            "startup_name": startup_name or "Unknown Startup"
        }
    
    
def get_or_create_pitch_id(s3_url: str, extracted_text: str) -> int:
    """
    Retrieve or create a pitch_id for the given S3 URL and extracted text
    
    Args:
        s3_url (str): S3 URL of the pitch deck
        extracted_text (str): Text extracted from the pitch deck
    
    Returns:
        int: Pitch ID
    """
    try:
        # Import database utility (adjust import as needed)
        from database_utils import get_db_connection
        
        with get_db_connection() as conn:
            with conn.cursor() as cursor:
                # Check if pitch deck already exists
                cursor.execute("""
                    SELECT pitch_id FROM pitch_decks 
                    WHERE s3_url = %s
                """, (s3_url,))
                
                existing_pitch = cursor.fetchone()
                
                if existing_pitch:
                    return existing_pitch[0]
                
                # If not exists, create a new pitch deck entry
                cursor.execute("""
                    INSERT INTO pitch_decks (s3_url, extracted_text, upload_date)
                    VALUES (%s, %s, CURRENT_TIMESTAMP)
                    RETURNING pitch_id
                """, (s3_url, extracted_text))
                
                new_pitch = cursor.fetchone()
                conn.commit()
                
                return new_pitch[0]
    
    except Exception as e:
        logger.error(f"Error getting/creating pitch ID: {str(e)}")
        # Fallback to generating a temporary ID
        return hash(s3_url) % 10000

# Placeholder for get_industry_specific_system_prompt
def get_industry_specific_system_prompt(industry: str) -> str:
    """
    Generate a system prompt based on the industry
    
    Args:
        industry (str): Industry of the startup
    
    Returns:
        str: Customized system prompt
    """
    return f"""
    You are an AI analyst specializing in {industry} startup investments. 
    Provide a comprehensive, data-driven analysis of the startup's potential.
    Focus on industry-specific insights, market trends, and investment viability.
    """

# Placeholder for create_default_validation_response_with_data
def create_default_validation_response_with_data(data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Create a default validation response with the given data
    
    Args:
        data (dict): Input data for validation
    
    Returns:
        dict: Validated response
    """
    return {
        "validated": True,
        "data": data,
        "message": "Default validation successful"
    }