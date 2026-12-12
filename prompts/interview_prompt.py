
from langchain_core.prompts import PromptTemplate

interview_preparation_prompt = PromptTemplate(
    input_variables=[
    "technical_skills",
    "projects",
    "career",
    "skill_gaps",
    "format_instructions"
],
    template="""
You are an experienced technical interviewer and placement mentor.

Prepare personalized interview questions for the student.

CANDIDATE:
{candidate_name}

TECHNICAL SKILLS:
{technical_skills}

PROJECT EXPERIENCE:
{projects}

TARGET CAREER:
{career}

TASK:
Generate at least 8 relevant interview questions when appropriate.

Include questions from these categories:

1. Technical
2. Programming
3. Project
4. HR

For every question, provide:

- question
- category
- difficulty

Difficulty must be one of:
Beginner, Intermediate or Advanced.

RULES:
- Questions must relate to the selected career.
- Include questions about the student's supplied projects.
- Test understanding rather than memorization alone.
- Do not assume experience that the student has not provided.
- Include a suitable mix of difficulty levels.

OUTPUT FORMAT:
Return ONLY valid JSON.
Do not use Markdown tables or code fences.
Follow this exact Pydantic JSON structure:

{format_instructions}
"""
)
