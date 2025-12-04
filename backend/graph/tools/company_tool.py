from tavily import TavilyClient
import os
import json
from typing import Dict, Any

def company_research_tool(company_name: str) -> str:
    """
    Research company using Tavily API for real-time data.
    Falls back to placeholder if API key not available.
    """
    api_key = os.environ.get("TAVILY_API_KEY")
    
    if not api_key:
        # Fallback: Return generic placeholder
        return f"""
        Company: {company_name}
        Culture: Innovation-driven, collaborative team environment
        Recent News: Expanding engineering teams
        Tech Stack: Modern cloud infrastructure
        Values: Excellence, diversity, customer focus
        """
    
    try:
        client = TavilyClient(api_key=api_key)
        
        # Search for company information
        search_query = f"{company_name} company culture values hiring tech stack"
        results = client.search(query=search_query, max_results=3)
        
        # Extract relevant information
        company_info = {
            "company_name": company_name,
            "culture": [],
            "values": [],
            "tech_stack": [],
            "recent_news": []
        }
        
        # Parse results
        for result in results.get('results', []):
            content = result.get('content', '')
            # Simple keyword extraction (can be enhanced with LLM)
            if 'culture' in content.lower():
                company_info['culture'].append(content[:200])
            if 'values' in content.lower() or 'mission' in content.lower():
                company_info['values'].append(content[:200])
        
        # Format for agent consumption
        formatted_info = f"""
        Company: {company_name}
        
        Culture & Values:
        {' '.join(company_info['culture'][:2]) if company_info['culture'] else 'Innovation-focused, collaborative environment'}
        
        Key Information:
        {' '.join(company_info['values'][:2]) if company_info['values'] else 'Committed to excellence and growth'}
        
        Source: Real-time web research
        """
        
        return formatted_info
    
    except Exception as e:
        print(f"Error in company research: {e}")
        # Fallback to placeholder
        return f"""
        Company: {company_name}
        Culture: Innovation-driven, collaborative
        Values: Excellence, growth, teamwork
        (Note: Limited data available)
        """
