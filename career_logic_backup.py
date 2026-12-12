# 1. Imports
import os
from dotenv import load_dotenv

from pydantic import BaseModel, Field
from langchain_groq import ChatGroq
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import PydanticOutputParser


# 2. Pydantic model
class CareerAssessment(BaseModel):
    candidate: str
    career_role: str
    readiness_score: int = Field(ge=0, le=100)
    strengths: list[str]
    weaknesses: list[str]
    improvement_suggestions: list[str]
    recommended_roles: list[str]
    learning_roadmap: list[str]
    interview_questions: list[str]
    preparation_topics: list[str]


# 3. Load API key
load_dotenv()
groq_api_key = os.getenv("GROQ_API_KEY")


# 4. Initialize Groq
model = ChatGroq(
    model="openai/gpt-oss-20b",
    api_key=groq_api_key,
    temperature=0.2
)


# 5. Initialize parser
career_parser = PydanticOutputParser(
    pydantic_object=CareerAssessment
)

format_instructions = career_parser.get_format_instructions()


# 6. Create prompt
final_prompt = PromptTemplate(
    template="""
You are an experienced student career assessment advisor.

Analyze the student's profile:

Candidate name: {candidate_name}
Academic details: {academic_details}
Technical skills: {technical_skills}
Projects: {projects}
Career preference: {career}

Generate:
- Candidate name
- Selected career role
- Placement readiness score from 0 to 100
- Strengths
- Weaknesses and missing information
- Improvement suggestions
- Recommended job roles
- Learning roadmap
- Interview questions
- Preparation topics

Do not invent skills, experience, achievements, or project results.
Treat unmentioned skills as unverified.
Do not guarantee employment or placement.

{format_instructions}
""",
    input_variables=[
        "candidate_name",
        "academic_details",
        "technical_skills",
        "projects",
        "career"
    ],
    partial_variables={
        "format_instructions": format_instructions
    }
)


# 7. Create chain
final_chain = final_prompt | model | career_parser
from reportlab.lib.pagesizes import A4
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer
)
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
from reportlab.lib.units import inch
from io import BytesIO


def generate_pdf_report(result, candidate_name):

    buffer = BytesIO()

    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=0.7 * inch,
        leftMargin=0.7 * inch,
        topMargin=0.7 * inch,
        bottomMargin=0.7 * inch
    )

    styles = getSampleStyleSheet()
    story = []

    story.append(
        Paragraph(
            "Student Career & Placement Readiness Report",
            styles["Title"]
        )
    )

    story.append(Spacer(1, 20))

    story.append(Paragraph(
        f"<b>Candidate:</b> {candidate_name}",
        styles["Normal"]
    ))

    story.append(Paragraph(
        f"<b>Career Role:</b> {result.career_role}",
        styles["Normal"]
    ))

    story.append(Paragraph(
        f"<b>Readiness Score:</b> {result.readiness_score}/100",
        styles["Normal"]
    ))

    def add_section(title, items):
        story.append(Spacer(1, 15))
        story.append(Paragraph(title, styles["Heading2"]))

        for item in items:
            safe_item = str(item).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            story.append(
                Paragraph(f"• {safe_item}", styles["Normal"])
            )
            story.append(Spacer(1, 5))

    add_section("Strengths", result.strengths)
    add_section("Weaknesses", result.weaknesses)
    add_section("Improvement Suggestions", result.improvement_suggestions)
    add_section("Recommended Job Roles", result.recommended_roles)
    add_section("Learning Roadmap", result.learning_roadmap)
    add_section("Interview Questions", result.interview_questions)
    add_section("Preparation Topics", result.preparation_topics)

    story.append(Spacer(1, 20))
    story.append(Paragraph(
        "Note: This is an AI-generated educational assessment, "
        "not a guarantee of employment or placement.",
        styles["Italic"]
    ))

    doc.build(story)

    buffer.seek(0)

    return buffer.getvalue()