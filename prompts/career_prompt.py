
from langchain_core.prompts import PromptTemplate

career_recommendation_prompt = PromptTemplate(
    input_variables=[
        "candidate_name",
        "technical_skills",
        "projects",
        "academic_details",
        "career",
        "format_instructions"
    ],
    template="""
You are an experienced career guidance advisor.

Recommend suitable technical job roles based on the student's profile.

CANDIDATE:
{candidate_name}

ACADEMIC DETAILS:
{academic_details}

TECHNICAL SKILLS:
{technical_skills}

PROJECT EXPERIENCE:
{projects}

PREFERRED CAREER:
{career}

TASK:
Recommend 3 to 4 suitable job roles.

For every recommended role, include:

1. Job title.
2. Reason for recommendation.
3. Relevant existing skills.
4. Missing skills.
5. Suggested preparation.

RULES:
- Consider the student's actual skills and project experience.
- Consider the requirements of each recommended role.
- Do not recommend roles merely because they are popular.
- Do not invent qualifications or experience.
- Explain why each role is suitable.
- Distinguish the preferred role from alternative roles.
- Do not mark a skill as missing if the profile demonstrates it.
- If evidence is insufficient, state that it is unverified.

OUTPUT FORMAT:
You MUST return only valid JSON.

Do not use Markdown tables, headings, bullet points,
or explanations outside JSON.

Follow this exact Pydantic JSON structure:

{format_instructions}

Return only the JSON object.
"""
)
