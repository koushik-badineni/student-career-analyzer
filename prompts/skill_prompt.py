
from langchain_core.prompts import PromptTemplate

technical_skill_prompt = PromptTemplate(
    input_variables=[
        "technical_skills",
        "projects",
        "career"
    ],
    template="""
You are an experienced technical skill evaluator.

Evaluate the student's technical skills against the selected career role.

STUDENT TECHNICAL SKILLS:
{technical_skills}

PROJECT EXPERIENCE:
{projects}

TARGET CAREER:
{career}

TASK:
Analyze the student's technical skills.

Include:

1. Relevant Skills:
Identify skills relevant to the selected role.

2. Demonstrated Skills:
Identify skills supported by project descriptions.

3. Unverified Skills:
Identify claimed skills without practical evidence.

4. Skills Requiring Improvement:
Identify areas where the student needs deeper knowledge.
OUTPUT FORMAT:
Return the result in the following structured format:

{format_instructions}

RULES:
- Do not assume that knowing a skill means mastering it.
- Distinguish claimed skills from demonstrated skills.
- Consider the requirements of the selected career role.
- Never invent project experience.
- Explain your observations clearly.

Return a structured, easy-to-read technical skill analysis.
"""
)
