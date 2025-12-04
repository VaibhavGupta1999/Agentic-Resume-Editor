from typing import Dict, Any

def json_to_text_resume(json_data: Dict[str, Any]) -> str:
    """Convert JSON resume structure back to plain text."""
    
    text_parts = []
    
    # Personal Info
    if "personal_info" in json_data:
        info = json_data["personal_info"]
        if "name" in info:
            text_parts.append(info["name"])
        if "email" in info:
            text_parts.append(f"Email: {info['email']}")
        if "phone" in info:
            text_parts.append(f"Phone: {info['phone']}")
        text_parts.append("")
    
    # Summary
    if "summary" in json_data and json_data["summary"]:
        text_parts.append("SUMMARY")
        text_parts.append(json_data["summary"])
        text_parts.append("")
    
    # Experience
    if "experience" in json_data and json_data["experience"]:
        text_parts.append("EXPERIENCE")
        for exp in json_data["experience"]:
            if isinstance(exp, dict):
                title = exp.get("title", "")
                company = exp.get("company", "")
                text_parts.append(f"{title} at {company}")
                if "description" in exp:
                    text_parts.append(exp["description"])
            else:
                text_parts.append(str(exp))
        text_parts.append("")
    
    # Education
    if "education" in json_data and json_data["education"]:
        text_parts.append("EDUCATION")
        for edu in json_data["education"]:
            if isinstance(edu, dict):
                degree = edu.get("degree", "")
                school = edu.get("school", "")
                text_parts.append(f"{degree} - {school}")
            else:
                text_parts.append(str(edu))
        text_parts.append("")
    
    # Skills
    if "skills" in json_data and json_data["skills"]:
        text_parts.append("SKILLS")
        if isinstance(json_data["skills"], list):
            text_parts.append(", ".join(json_data["skills"]))
        else:
            text_parts.append(str(json_data["skills"]))
        text_parts.append("")
    
    # Fallback to raw_text if available
    if not text_parts and "raw_text" in json_data:
        return json_data["raw_text"]
    
    return "\n".join(text_parts)

def update_resume_section(resume_json: Dict[str, Any], section: str, content: Any) -> Dict[str, Any]:
    """Update a specific section of the resume JSON."""
    
    valid_sections = ["personal_info", "summary", "experience", "education", "skills"]
    
    if section not in valid_sections:
        raise ValueError(f"Invalid section: {section}. Must be one of {valid_sections}")
    
    resume_json[section] = content
    return resume_json
