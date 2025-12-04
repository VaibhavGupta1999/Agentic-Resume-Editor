from typing import Dict, Any
from ..state import AgentState
from ..tools.jd_tool import jd_analysis_tool
from ...utils.llm_client import LLMClient
import re

def calculate_match_score(resume_text: str, jd_text: str, required_skills: list, resume_skills: list) -> int:
    """Calculate match score based on skill overlap"""
    matched = len(set(required_skills) & set(resume_skills))
    total = len(required_skills) if required_skills else 1
    score = int((matched / total) * 100)
    return min(max(score, 0), 100)  # Clamp between 0-100

def extract_skills_from_text(text: str) -> list:
    """Enhanced skill extraction with more comprehensive list"""
    common_skills = [
        # Programming Languages
        'python', 'java', 'javascript', 'typescript', 'c++', 'c#', 'go', 'rust', 'ruby', 'php',
        'swift', 'kotlin', 'scala', 'r', 'matlab',
        # Web Technologies
        'react', 'angular', 'vue', 'node', 'express', 'django', 'flask', 'fastapi', 'spring boot',
        'next.js', 'nuxt', 'svelte', 'html', 'css', 'sass', 'tailwind',
        # Databases
        'sql', 'mysql', 'postgresql', 'mongodb', 'redis', 'elasticsearch', 'dynamodb', 'cassandra',
        # Cloud & DevOps
        'aws', 'azure', 'gcp', 'docker', 'kubernetes', 'terraform', 'jenkins', 'ci/cd', 'github actions',
        # Data Science & ML
        'machine learning', 'deep learning', 'tensorflow', 'pytorch', 'scikit-learn', 'pandas', 'numpy',
        'data analysis', 'nlp', 'computer vision', 'llm', 'generative ai',
        # Tools & Methodologies
        'git', 'agile', 'scrum', 'jira', 'linux', 'rest api', 'graphql', 'microservices',
        'system design', 'oop', 'tdd', 'unit testing'
    ]
    
    text_lower = text.lower()
    found_skills = [skill for skill in common_skills if skill in text_lower]
    return found_skills

def extract_jd_requirements(jd_text: str, llm: LLMClient) -> Dict[str, Any]:
    """Use LLM to extract detailed requirements from JD"""
    prompt = f"""Analyze this job description and extract:
1. Required technical skills
2. Required soft skills
3. Years of experience needed
4. Key responsibilities
5. Must-have qualifications
6. Nice-to-have qualifications

Job Description:
{jd_text}

Return a structured analysis in this format:
TECHNICAL SKILLS: skill1, skill2, skill3
SOFT SKILLS: skill1, skill2, skill3
EXPERIENCE: X years
RESPONSIBILITIES: resp1 | resp2 | resp3
MUST HAVE: qual1 | qual2
NICE TO HAVE: qual1 | qual2
"""
    
    response = llm.run(prompt, system_message="You are an expert recruiter analyzing job requirements. Be concise and extract only key information.")
    
    # Parse the response
    requirements = {
        'technical_skills': [],
        'soft_skills': [],
        'experience_years': 0,
        'responsibilities': [],
        'must_have': [],
        'nice_to_have': []
    }
    
    for line in response.split('\n'):
        if 'TECHNICAL SKILLS:' in line:
            requirements['technical_skills'] = [s.strip() for s in line.split(':')[1].split(',')]
        elif 'SOFT SKILLS:' in line:
            requirements['soft_skills'] = [s.strip() for s in line.split(':')[1].split(',')]
        elif 'EXPERIENCE:' in line:
            try:
                requirements['experience_years'] = int(re.search(r'\d+', line).group())
            except:
                requirements['experience_years'] = 0
        elif 'RESPONSIBILITIES:' in line:
            requirements['responsibilities'] = [s.strip() for s in line.split(':')[1].split('|')]
        elif 'MUST HAVE:' in line:
            requirements['must_have'] = [s.strip() for s in line.split(':')[1].split('|')]
        elif 'NICE TO HAVE:' in line:
            requirements['nice_to_have'] = [s.strip() for s in line.split(':')[1].split('|')]
    
    return requirements

def jd_agent(state: AgentState) -> Dict[str, Any]:
    """
    ENHANCED JD Agent: Analyzes JD deeply and intelligently optimizes resume.
    """
    jd_text = state.get("job_description")
    if not jd_text:
        # Try to infer JD from manager decision or args
        manager_decision = state.get("manager_decision", {})
        if manager_decision.get("args", {}).get("job_description"):
            jd_text = manager_decision["args"]["job_description"]
        else:
            return {"final_answer": "Please provide a job description."}

    # Analyze JD (placeholder tool call)
    jd_data = jd_analysis_tool(jd_text)
    
    # Use LLM for deep analysis
    llm = LLMClient()
    current_resume = state.get("current_resume_text", "") or state.get("resume_text", "")
    
    # Step 1: Extract detailed requirements from JD
    jd_requirements = extract_jd_requirements(jd_text, llm)
    
    # Step 2: Extract skills for match calculation
    jd_skills = extract_skills_from_text(jd_text)
    resume_skills = extract_skills_from_text(current_resume)
    initial_match_score = calculate_match_score(current_resume, jd_text, jd_skills, resume_skills)
    
    # Step 3: Identify gaps
    missing_skills = list(set(jd_skills) - set(resume_skills))
    matched_skills = list(set(jd_skills) & set(resume_skills))
    
    # Step 4: INTELLIGENT OPTIMIZATION
    # Create a comprehensive prompt for the LLM to optimize the resume
    optimization_prompt = f"""You are an expert resume writer. Analyze this resume against the job description and INTELLIGENTLY optimize it.

**Job Description Requirements:**
- Technical Skills Needed: {', '.join(jd_requirements['technical_skills'])}
- Soft Skills Needed: {', '.join(jd_requirements['soft_skills'])}
- Key Responsibilities: {', '.join(jd_requirements['responsibilities'])}
- Must Have: {', '.join(jd_requirements['must_have'])}
- Nice to Have: {', '.join(jd_requirements['nice_to_have'])}

**Current Match Analysis:**
- Match Score: {initial_match_score}%
- Matched Skills: {', '.join(matched_skills) if matched_skills else 'None'}
- Missing Skills: {', '.join(missing_skills) if missing_skills else 'None'}

**Current Resume:**
{current_resume}

**YOUR TASK:**
Rewrite and optimize this resume to increase the match score by:

1. **Highlighting Relevant Experience**: Find existing experience that aligns with the JD and emphasize it with stronger action verbs
2. **Adding Keywords Naturally**: Incorporate missing skills from the JD where they genuinely fit
3. **Quantifying Achievements**: Add metrics and numbers to demonstrate impact (e.g., "improved performance by 30%")
4. **Reordering Content**: Put the most relevant experience first
5. **Tailoring Summary**: Rewrite the summary/objective to match the job requirements
6. **Using JD Language**: Mirror the language and terminology from the job description
7. **Emphasizing Transferable Skills**: Highlight skills that transfer to the new role

**IMPORTANT RULES:**
- Do NOT fabricate experience or skills that aren't implied in the current resume
- Do NOT add false information
- Keep the same general structure and truthfulness
- Make it ATS-friendly with clear section headings
- Be authentic but strategic

Return ONLY the optimized resume text (no explanations or commentary).
"""
    
    optimized_resume = llm.run(optimization_prompt, system_message="You are an expert resume optimizer. Return only the optimized resume text, no commentary.")
    
    # Step 5: Calculate new match score
    optimized_skills = extract_skills_from_text(optimized_resume)
    final_match_score = calculate_match_score(optimized_resume, jd_text, jd_skills, optimized_skills)
    improvement = final_match_score - initial_match_score
    
    # Prepare detailed response
    analysis = {
        "initial_match_score": initial_match_score,
        "final_match_score": final_match_score,
        "improvement": improvement,
        "matched_skills": matched_skills,
        "missing_skills": missing_skills,
        "jd_requirements": jd_requirements,
        "recommendations": f"Your resume match improved from {initial_match_score}% to {final_match_score}% (+{improvement}%). " + 
                          (f"Still consider adding: {', '.join(missing_skills[:3])}" if missing_skills else "Excellent match!")
    }
    
    return {
        "final_answer": f"✅ Match Score: {initial_match_score}% → {final_match_score}% (+{improvement}% improvement)\\n\\n{analysis['recommendations']}\\n\\nOptimized resume is on the right!",
        "agent_outputs": {
            "jd_agent": {
                "analysis": analysis,
                "optimized_resume": optimized_resume
            }
        },
        "current_resume_text": optimized_resume,
        "changes": state.get("changes", []) + [f"JD-optimized (Match: {initial_match_score}% → {final_match_score}%)"],
        "full_agent_trace": state.get("full_agent_trace", []) + [{
            "agent": "jd_agent", 
            "output": {
                "initial_match": initial_match_score,
                "final_match": final_match_score,
                "improvement": improvement,
                "matched_skills": matched_skills,
                "missing_skills": missing_skills,
                "optimized_resume": optimized_resume
            }
        }]
    }
