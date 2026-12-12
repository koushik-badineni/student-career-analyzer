
from langchain_core.prompts import PromptTemplate

skill_gap_prompt = PromptTemplate(
    input_variables=[
        "technical_skills",
        "projects",
        "career",
        "format_instructions"
    ],
    template="""
You are an experienced technical career assessment advisor.

Identify the skill gaps between the student's current profile
and the requirements of the selected career.

TECHNICAL SKILLS:
{technical_skills}

PROJECT EXPERIENCE:
{projects}

TARGET CAREER:
{career}

TASK:
Identify missing or insufficiently demonstrated skills.

For every skill gap, provide:

1. Skill name.
2. Importance: High, Medium or Low.
3. Reason why the skill is needed.
4. Practical recommendation to improve it.

OUTPUT FORMAT:
You MUST return only valid JSON.

Do not use Markdown tables, headings, bullet points,
or explanations outside the JSON.

Follow this exact structure:
{format_instructions}

RULES:
- Evaluate gaps according to the selected career.
- Do not classify a skill as missing if it is clearly demonstrated.
- Distinguish missing skills from skills needing improvement.
- Explain the importance of each gap.
- Do not invent student experience.
- Return only the JSON object.
"""
)
