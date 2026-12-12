
from langchain_core.prompts import PromptTemplate

learning_roadmap_prompt = PromptTemplate(
    iinput_variables=[
    "technical_skills",
    "projects",
    "career",
    "skill_gaps",
    "format_instructions"
],
    template="""
You are an experienced technical learning mentor.

Create a personalized learning roadmap for the student.

CURRENT TECHNICAL SKILLS:
{technical_skills}

PROJECT EXPERIENCE:
{projects}

TARGET CAREER:
{career}

IDENTIFIED SKILL GAPS:
{skill_gaps}

TASK:
Create at least 5 practical learning roadmap items when
sufficient information is available.

For every item, include:

1. Skill to learn.
2. Why the skill is important.
3. Suggested learning activity.
4. Expected outcome.
5. Priority: High, Medium or Low.
6. Suggested duration.

RULES:
- Prioritize the student's identified skill gaps.
- Consider the selected career requirements.
- Suggest practical activities and projects.
- Avoid repeating the same learning activity.
- Do not assume the student has completed an activity.
- Keep the roadmap realistic for a student.

Return a structured learning roadmap.
OUTPUT FORMAT:
Return ONLY valid JSON.
Do not use Markdown tables or code fences.
Follow this exact structure:

{format_instructions}
"""
)
