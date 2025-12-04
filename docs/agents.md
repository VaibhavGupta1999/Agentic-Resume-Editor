# Agent Designs

## Company Agent
- **Goal**: Align resume with company culture.
- **Tools**: `company_research_tool` (Tavily/SERPAPI).
- **Input**: Company Name.
- **Output**: Optimized resume text, keywords.

## JD Matching Agent
- **Goal**: Tailor resume to a specific job description.
- **Tools**: `jd_analysis_tool`, `embeddings`.
- **Input**: Job Description text/URL.
- **Output**: Skill gap analysis, rewritten sections.

## Translation Agent
- **Goal**: Translate and localize.
- **Tools**: `translation_tool`.
- **Input**: Target Language.
- **Output**: Translated text, cultural notes.

## Section Enhancement Agent
- **Goal**: Improve specific sections (e.g., "Make bullets punchier").
- **Tools**: `section_enhancement_tool`.
- **Input**: Section name, instruction.
- **Output**: Enhanced section text.
