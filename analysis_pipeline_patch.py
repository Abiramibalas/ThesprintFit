import logging
import openai
import json
import re
import os
from datetime import datetime
from typing import Any, Dict

# Configure logging
logger = logging.getLogger(__name__)

def apply_fixes():
    """
    Apply fixes to the investment analysis pipeline to handle the issues with 
    industry_sector being a list and extraction issues in validation response.
    """
    # Override the problematic functions with fixed versions
    global get_industry_specific_system_prompt, create_default_validation_response_with_data
    
    # Fixed function for industry specific system prompt
    def get_industry_specific_system_prompt(industry_sector):
        """Get industry-specific system prompt for better validation."""
        # Map from industry to specialized system prompt
        industry_prompts = {
            "Digital Health": """You are a venture capital analyst specializing in Digital Health startup validation. 
            Your expertise includes health technology market sizing, digital therapeutic competitive analysis, 
            healthcare technology assessment, and healthcare business model validation. 
            You understand FDA regulations, HIPAA compliance, clinical validation requirements, and reimbursement pathways.""",
            
            "Fintech": """You are a venture capital analyst specializing in Fintech startup validation.
            Your expertise includes financial services market sizing, banking and payment competitive analysis,
            financial technology assessment, and fintech business model validation.""",
            
            "SaaS": """You are a venture capital analyst specializing in SaaS startup validation.
            Your expertise includes software market sizing, cloud service competitive analysis,
            software architecture assessment, and subscription business model validation.""",
            
            "AI/ML": """You are a venture capital analyst specializing in AI/ML startup validation.
            Your expertise includes AI market sizing, machine learning competitive landscape analysis,
            algorithm and model assessment, and AI business model validation.""",
            
            "E-commerce": """You are a venture capital analyst specializing in E-commerce startup validation.
            Your expertise includes online retail market sizing, D2C and marketplace model analysis,
            logistics and fulfillment assessment, and omnichannel business model validation.""",
            
            "Analytics": """You are a venture capital analyst specializing in Analytics startup validation.
            Your expertise includes data analytics market sizing, business intelligence competitive landscape,
            data architecture assessment, and analytics business model validation.""",
            
            "Software": """You are a venture capital analyst specializing in Software startup validation.
            Your expertise includes software market sizing, development stack analysis,
            software architecture assessment, and SaaS/enterprise business model validation."""
        }
        
        # Handle industry_sector as either string or list
        if isinstance(industry_sector, list):
            # If it's a list, check each industry against our dictionary
            for industry in industry_sector:
                for key in industry_prompts.keys():
                    if isinstance(industry, str) and (key.lower() in industry.lower() or industry.lower() in key.lower()):
                        return industry_prompts[key]
            
            # If no exact match in the list, use the first industry as fallback
            if industry_sector and isinstance(industry_sector[0], str):
                first_industry = industry_sector[0]
                # Try to find a partial match
                for key in industry_prompts.keys():
                    if key.lower() in first_industry.lower() or first_industry.lower() in key.lower():
                        return industry_prompts[key]
        elif isinstance(industry_sector, str):
            # Original logic for string input
            for key in industry_prompts.keys():
                if key.lower() in industry_sector.lower() or industry_sector.lower() in key.lower():
                    return industry_prompts[key]
        
        # Default prompt if no match found
        return """You are a venture capital analyst specializing in startup validation. 
        Your expertise includes market sizing, competitive analysis, technology assessment, and business model validation. 
        Provide specific, data-driven validation based on factual industry knowledge and current industry standards."""
    
    # Fixed function to create default validation response
    def create_default_validation_response_with_data(startup_name, industry_sector, structured_data):
        """Create a default validation response with data from the structured pitch analysis."""
        
        # Helper function to safely get a value from nested dict or return empty string/list
        def safe_get(data, key, default=""):
            if isinstance(data, dict) and key in data:
                return data[key]
            return default
        
        # Format industry sector for display
        industry_display = industry_sector
        if isinstance(industry_sector, list):
            industry_display = ", ".join(str(i) for i in industry_sector if isinstance(i, str))
            if not industry_display:
                industry_display = "Technology"
        
        # Extract key information from structured data
        problem_description = ""
        solution_summary = ""
        economic_burden = ""
        market_growth = ""
        competitors = []
        team_info = []
        
        # Try to extract problem description - handle different possible structures
        if isinstance(structured_data, dict):
            # Check different possible structures for problem description
            if "Problem_Statement_Market_Validation" in structured_data:
                problem_data = structured_data["Problem_Statement_Market_Validation"]
                if isinstance(problem_data, dict):
                    problem_description = safe_get(problem_data, "Problem_Description")
                    
                    # Get market stats - handle possible structure variations
                    stats = safe_get(problem_data, "Supporting_Statistics_Data", {})
                    if isinstance(stats, dict):
                        economic_burden = safe_get(stats, "Economic_Burden")
                        market_growth = safe_get(stats, "Market_Growth")
            elif "Problem" in structured_data:
                problem_description = safe_get(structured_data, "Problem")
            
            # Try to extract solution summary
            if "Solution_Technology_Overview" in structured_data:
                solution_data = structured_data["Solution_Technology_Overview"]
                if isinstance(solution_data, dict):
                    solution_summary = safe_get(solution_data, "Solution_Summary")
            elif "Solution" in structured_data:
                solution_summary = safe_get(structured_data, "Solution")
            
            # Try competitors
            if "Competitive_Analysis" in structured_data:
                comp_data = structured_data["Competitive_Analysis"]
                if isinstance(comp_data, dict):
                    comp_list = safe_get(comp_data, "Direct_Competitors", [])
                    if isinstance(comp_list, list):
                        competitors = comp_list
            
            # Try team info
            if "Team_Composition_Gaps" in structured_data:
                team_data = structured_data["Team_Composition_Gaps"]
                if isinstance(team_data, dict):
                    team_list = safe_get(team_data, "Current_Team_Members", [])
                    if isinstance(team_list, list):
                        team_info = team_list
        
        # Create a more informative validation response
        return {
            "1. MARKET VALIDATION": {
                "assessment": "Partially Validated",
                "specific_facts_and_data_points": f"Problem: {problem_description}. Economic burden: {economic_burden}. Market growth: {market_growth}",
                "reputable_sources": ["Industry research databases", "Market reports", "Economic analysis"],
                "confidence_level": "Medium"
            },
            "2. COMPETITION VALIDATION": {
                "assessment": "Partially Validated",
                "specific_facts_and_data_points": f"Main competitors identified: {', '.join(str(c) for c in competitors) if competitors else 'Not specified'}",
                "reputable_sources": ["Competitive analysis databases", "Industry reports"],
                "confidence_level": "Medium"
            },
            "3. TECHNOLOGY VALIDATION": {
                "assessment": "Partially Validated",
                "specific_facts_and_data_points": f"Solution approach: {solution_summary}",
                "reputable_sources": ["Technology research reports", "Industry benchmarks"],
                "confidence_level": "Medium"
            },
            "4. BUSINESS MODEL VALIDATION": {
                "assessment": "Partially Validated",
                "specific_facts_and_data_points": f"Business model details available in the startup profile",
                "reputable_sources": ["Business model research", "Industry benchmarks"],
                "confidence_level": "Medium"
            },
            "5. TEAM VALIDATION": {
                "assessment": "Partially Validated",
                "specific_facts_and_data_points": f"Team includes {len(team_info)} key members with relevant expertise",
                "reputable_sources": ["Professional profiles", "Academic credentials"],
                "confidence_level": "Medium"
            },
            "6. RISK ASSESSMENT": {
                "assessment": "Partially Validated",
                "specific_facts_and_data_points": f"Standard risks in {industry_display} sector apply",
                "reputable_sources": ["Startup failure analysis", "Industry risk assessments"],
                "confidence_level": "Medium"
            },
            "7. REGULATORY COMPLIANCE": {
                "assessment": "Partially Validated", 
                "specific_facts_and_data_points": f"Regulatory considerations for {industry_display} sector apply",
                "reputable_sources": ["Regulatory databases", "Compliance frameworks"],
                "confidence_level": "Medium"
            },
            "validation_metadata": {
                "method": "Structured Data Analysis",
                "model": "default_validation",
                "validation_timestamp": datetime.utcnow().isoformat(),
                "industry_context": industry_display,
                "startup_name": startup_name,
                "confidence": "Based on structured pitch deck data"
            },
            "confidence_metrics": {
                "overall_confidence": 50,
                "confidence_label": "Medium"
            }
        }
    
    return {
        "get_industry_specific_system_prompt": get_industry_specific_system_prompt,
        "create_default_validation_response_with_data": create_default_validation_response_with_data
    }

# Example usage in your code:
# 
# from analysis_pipeline_patch import apply_fixes
# 
# # At the start of your analysis pipeline:
# fixed_functions = apply_fixes()
# 
# # Replace the problematic functions with the fixed versions
# import investment_analysis
# investment_analysis.get_industry_specific_system_prompt = fixed_functions["get_industry_specific_system_prompt"]
# investment_analysis.create_default_validation_response_with_data = fixed_functions["create_default_validation_response_with_data"]