

# ============================================================
# 1. IMPORTS
# ============================================================

import os
import re
from io import BytesIO
import time

from dotenv import load_dotenv
from pydantic import BaseModel, Field, ValidationError

from langchain_groq import ChatGroq
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import (
    PydanticOutputParser,
    StrOutputParser
)
from langchain_core.runnables import RunnableLambda
from langchain_core.exceptions import OutputParserException

from prompts.profile_prompt import profile_summary_prompt
from prompts.skill_prompt import technical_skill_prompt
from prompts.career_prompt import career_recommendation_prompt
from prompts.gap_prompt import skill_gap_prompt
from prompts.roadmap_prompt import learning_roadmap_prompt
from prompts.interview_prompt import interview_preparation_prompt

from prompts.schemas import (
    SkillAnalysis,
    SkillGapAnalysis,
    CareerRecommendation,
    LearningRoadmap,
    InterviewPreparation
)

from reportlab.lib.pagesizes import A4
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer
)
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch


# ============================================================
# 2. LOAD ENVIRONMENT VARIABLES
# ============================================================

load_dotenv()

groq_api_key = os.getenv("GROQ_API_KEY")

if not groq_api_key:
    raise ValueError(
        "GROQ_API_KEY is missing. Please check your .env file."
    )


# ============================================================
# 3. INITIALIZE GROQ MODEL
# ============================================================

model = ChatGroq(
    model=os.getenv("GROQ_MODEL", "openai/gpt-oss-20b"),
    api_key=groq_api_key,
    temperature=0,
    max_tokens=8192
)


# ============================================================
# 4. INDIVIDUAL OUTPUT PARSERS
# ============================================================

profile_parser = StrOutputParser()

skill_parser = PydanticOutputParser(
    pydantic_object=SkillAnalysis
)

gap_parser = PydanticOutputParser(
    pydantic_object=SkillGapAnalysis
)

career_parser = PydanticOutputParser(
    pydantic_object=CareerRecommendation
)

roadmap_parser = PydanticOutputParser(
    pydantic_object=LearningRoadmap
)

interview_parser = PydanticOutputParser(
    pydantic_object=InterviewPreparation
)


# ============================================================
# 5. PROMPT FORMAT INSTRUCTIONS
# ============================================================

skill_prompt_with_format = technical_skill_prompt.partial(
    format_instructions=skill_parser.get_format_instructions()
)

gap_prompt_with_format = skill_gap_prompt.partial(
    format_instructions=gap_parser.get_format_instructions()
)

career_prompt_with_format = career_recommendation_prompt.partial(
    format_instructions=career_parser.get_format_instructions()
)

roadmap_prompt_with_format = learning_roadmap_prompt.partial(
    format_instructions=roadmap_parser.get_format_instructions()
)

interview_prompt_with_format = interview_preparation_prompt.partial(
    format_instructions=interview_parser.get_format_instructions()
)


# ============================================================
# 6. PYDANTIC MODELS
# ============================================================

class SkillGap(BaseModel):
    skill: str
    importance: str
    reason: str
    recommendation: str


class RoleRecommendation(BaseModel):
    role: str
    reason: str
    existing_skills: list[str] = Field(default_factory=list)
    missing_skills: list[str] = Field(default_factory=list)


class RoadmapItem(BaseModel):
    skill: str
    why_important: str
    learning_activity: str
    expected_outcome: str
    priority: str
    suggested_duration: str


class InterviewQuestion(BaseModel):
    question: str
    category: str
    difficulty: str


class ReadinessCategory(BaseModel):
    category: str
    weight: int
    score: int | None = Field(default=None, ge=0, le=100)
    evidence: str


class CareerAssessment(BaseModel):

    candidate: str
    career_role: str
    student_summary: str

    readiness_score: int = Field(default=0, ge=0, le=100)

    score_coverage: int = Field(default=0, ge=0, le=100)

    readiness_categories: list[ReadinessCategory] = Field(
        default_factory=list
    )

    strengths: list[str] = Field(default_factory=list)

    skill_gaps: list[SkillGap] = Field(
        default_factory=list
    )

    recommended_roles: list[RoleRecommendation] = Field(
        default_factory=list
    )

    learning_roadmap: list[RoadmapItem] = Field(
        default_factory=list
    )

    interview_questions: list[InterviewQuestion] = Field(
        default_factory=list
    )

    score_explanation: str = (
        "Assessment explanation unavailable."
    )

    limitations: list[str] = Field(
        default_factory=list
    )


# ============================================================
# 7. MAIN ASSESSMENT PARSER
# ============================================================

assessment_parser = PydanticOutputParser(
    pydantic_object=CareerAssessment
)

format_instructions = (
    assessment_parser.get_format_instructions()
)


# ============================================================
# 8. READINESS CATEGORY WEIGHTS
# ============================================================

READINESS_WEIGHTS = {
    "Technical Skills": 30,
    "Project Experience": 25,
    "Problem-Solving Skills": 15,
    "Communication and Interview Preparation": 15,
    "Resume and Portfolio Evidence": 15
}


# ============================================================
# 9. MAIN ASSESSMENT PROMPT
# ============================================================

final_prompt = PromptTemplate(
    template="""

You are an experienced student career assessment advisor.

Analyze the supplied student profile and generate a detailed,
evidence-based career and placement readiness assessment.

IMPORTANT PROFILE RULES:

- Use the exact candidate name supplied.
- Use the exact career preference supplied.
- Never replace the candidate with another person.
- Never invent education, experience, skills or achievements.
- Base every assessment on the supplied profile.
- Do not assume missing information is evidence.

STUDENT PROFILE

Candidate name: {candidate_name}

Academic details:
{academic_details}

Technical skills:
{technical_skills}

Projects:
{projects}

Preferred career:
{career}


REQUIRED ASSESSMENT SECTIONS

1. STUDENT SUMMARY

Summarize the student's education, skills, projects and career interest.

2. STRENGTHS

Identify relevant strengths supported by the profile.

Return a list of strings.

3. SKILL GAPS

Identify important missing or underdeveloped skills.

Each item must contain:
- skill
- importance
- reason
- recommendation

4. RECOMMENDED JOB ROLES

Recommend 3 to 4 suitable job roles.

Each item must contain:
- role
- reason
- existing_skills
- missing_skills

5. LEARNING ROADMAP

Provide at least 5 practical roadmap items when appropriate.

Each item must contain:
- skill
- why_important
- learning_activity
- expected_outcome
- priority
- suggested_duration

6. INTERVIEW QUESTIONS

Provide at least 8 relevant questions when appropriate.

Each item must contain:
- question
- category
- difficulty

Category must be one of:
Technical, Programming, Project or HR.

Difficulty must be one of:
Beginner, Intermediate or Advanced.

7. PLACEMENT READINESS ASSESSMENT

Evaluate exactly these five categories:

Technical Skills: 30
Project Experience: 25
Problem-Solving Skills: 15
Communication and Interview Preparation: 15
Resume and Portfolio Evidence: 15

For every category provide:
- category
- weight
- score
- evidence

Score must be between 0 and 100, or null.

SCORING RULES:

- Do not invent evidence.
- Missing evidence is not the same as zero ability.
- Use null if meaningful evidence is unavailable.
- Use the exact category names and weights.
- Do not calculate the final readiness score.

8. SCORE EXPLANATION

Explain the assessment approach.

9. LIMITATIONS

List missing information and limitations.

OUTPUT REQUIREMENTS:

- Return every required field.
- Return all five readiness categories.
- Use valid JSON only.
- Do not use Markdown code fences.
- Do not add text outside JSON.
- Do not invent personal information.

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


# ============================================================
# 10. CLEAN JSON RESPONSE
# ============================================================

def clean_json_response(text):

    if not isinstance(text, str):
        raise ValueError("The AI response is not text.")

    text = text.strip()

    text = re.sub(
        r"^```(?:json)?\s*",
        "",
        text,
        flags=re.IGNORECASE
    )

    text = re.sub(
        r"\s*```$",
        "",
        text
    )

    return text.strip()


# ============================================================
# 11. NORMALIZE READINESS CATEGORIES
# ============================================================

def normalize_readiness_categories(result):

    normalized_categories = {}

    for category in result.readiness_categories:

        name = category.category.strip().lower()

        for official_name, official_weight in READINESS_WEIGHTS.items():

            if name == official_name.lower():

                if official_name not in normalized_categories:

                    normalized_categories[official_name] = (
                        category.model_copy(
                            update={
                                "category": official_name,
                                "weight": official_weight
                            }
                        )
                    )

                break

    for name, weight in READINESS_WEIGHTS.items():

        if name not in normalized_categories:

            normalized_categories[name] = ReadinessCategory(
                category=name,
                weight=weight,
                score=None,
                evidence=(
                    "The AI response did not provide sufficient "
                    "evidence to assess this category."
                )
            )

    return result.model_copy(
        update={
            "readiness_categories": list(
                normalized_categories.values()
            )
        }
    )


# ============================================================
# 12. PARSE RESPONSE WITH RETRY
# ============================================================

def parse_with_retry(response):

    original_text = response.content

    try:

        cleaned_text = clean_json_response(original_text)

        result = assessment_parser.parse(cleaned_text)

    except (OutputParserException, ValidationError, ValueError) as error:

        print("\nInitial parsing failed:")
        print(error)

        correction_prompt = f"""
You returned invalid or incomplete JSON.

Fix the JSON response.

PARSING ERROR:
{error}

ORIGINAL RESPONSE:
{original_text}

IMPORTANT:
- Return complete valid JSON.
- Include every required field.
- Include all five readiness categories.
- Do not invent missing information.
- Do not calculate the final readiness score.
- Do not add Markdown code fences.
- Do not add explanations outside JSON.

REQUIRED SCHEMA:
{format_instructions}
"""

        corrected_response = model.invoke(correction_prompt)

        corrected_text = clean_json_response(
            corrected_response.content
        )

        result = assessment_parser.parse(corrected_text)

    return normalize_readiness_categories(result)


# ============================================================
# 13. CREATE ALL SIX LANGCHAIN CHAINS
# ============================================================

# 1. Student Profile Summary

profile_chain = (
    profile_summary_prompt
    | model
    | profile_parser
)


# 2. Technical Skill Analysis

skill_chain = (
    skill_prompt_with_format
    | model
    | skill_parser
)


# 3. Skill Gap Analysis

gap_chain = (
    gap_prompt_with_format
    | model
    | gap_parser
)


# 4. Career Recommendations

career_chain = (
    career_prompt_with_format
    | model
    | career_parser
)


# 5. Learning Roadmap

roadmap_chain = (
    roadmap_prompt_with_format
    | model
    | roadmap_parser
)


# 6. Interview Preparation

interview_chain = (
    interview_prompt_with_format
    | model
    | interview_parser
)


# ============================================================
# 14. MAIN READINESS ASSESSMENT CHAIN
# ============================================================

final_chain = (
    final_prompt
    | model
    | RunnableLambda(parse_with_retry)
)


# ============================================================
# 15. CALCULATE READINESS SCORE
# ============================================================

def calculate_readiness_score(result):

    weighted_total = 0
    available_weight = 0

    for category in result.readiness_categories:

        if category.score is None:
            continue

        weight = READINESS_WEIGHTS[category.category]

        weighted_total += category.score * weight
        available_weight += weight

    if available_weight == 0:

        return result.model_copy(
            update={
                "readiness_score": 0,
                "score_coverage": 0
            }
        )

    final_score = round(
        weighted_total / available_weight
    )

    return result.model_copy(
        update={
            "readiness_score": final_score,
            "score_coverage": available_weight
        }
    )


# ============================================================
# 16. GENERATE COMPLETE ASSESSMENT USING ALL SIX CHAINS
# ============================================================


def generate_complete_assessment(data):

    print("\nStarting complete career assessment...")

    # 1. Readiness assessment
    result = final_chain.invoke(data)

    print("\n========== READINESS DEBUG ==========")

    for category in result.readiness_categories:
        print("Category:", category.category)
        print("Weight:", category.weight)
        print("Score:", category.score)
        print("Evidence:", category.evidence)
        print("------------------------------------")

    print("====================================")
    time.sleep(10)

    # 2. Profile summary
    profile = profile_chain.invoke(data)
    time.sleep(10)

    # 3. Technical skills
    skills = skill_chain.invoke(data)
    time.sleep(10)

    # 4. Skill gaps
    gaps = gap_chain.invoke(data)
    time.sleep(10)

    # 5. Career recommendations
    careers = career_chain.invoke(data)
    time.sleep(10)

    # 6. Learning roadmap
    roadmap_data = {
        **data,
        "skill_gaps": ", ".join(
            item.skill for item in gaps.skill_gaps
        )
    }

    roadmap = roadmap_chain.invoke(roadmap_data)
    time.sleep(10)
    # 7. Interview preparation
    interview = interview_chain.invoke(data)

    # Combine results
    result = result.model_copy(
        update={
            "student_summary": profile,
            "strengths": skills.demonstrated_skills,
            "skill_gaps": gaps.skill_gaps,
            "recommended_roles": careers.recommended_roles,
            "learning_roadmap": roadmap.roadmap,
            "interview_questions": interview.interview_questions
        }
    )

    # Calculate readiness score
    result = calculate_readiness_score(result)

    print("\nAssessment completed successfully.")

    return result



# ============================================================
# 17. GENERATE PDF REPORT
# ============================================================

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

    story.append(
        Paragraph(
            f"<b>Candidate:</b> {candidate_name}",
            styles["Normal"]
        )
    )

    story.append(
        Paragraph(
            f"<b>Career Role:</b> {result.career_role}",
            styles["Normal"]
        )
    )

    if result.score_coverage == 0:

        score_text = "Insufficient evidence to calculate score"

    else:

        score_text = (
            f"{result.readiness_score}/100 "
            f"(Evidence coverage: {result.score_coverage}%)"
        )

    story.append(
        Paragraph(
            f"<b>Readiness Score:</b> {score_text}",
            styles["Normal"]
        )
    )

    def add_section(title, items):

        story.append(Spacer(1, 15))

        story.append(
            Paragraph(title, styles["Heading2"])
        )

        for item in items:

            if isinstance(item, BaseModel):
                item = item.model_dump()

            if isinstance(item, dict):

                item = " | ".join(
                    f"{key.replace('_', ' ').title()}: {value}"
                    for key, value in item.items()
                )

            safe_item = (
                str(item)
                .replace("&", "&amp;")
                .replace("<", "&lt;")
                .replace(">", "&gt;")
            )

            story.append(
                Paragraph(
                    f"• {safe_item}",
                    styles["Normal"]
                )
            )

            story.append(Spacer(1, 5))

    add_section("Student Summary", [result.student_summary])

    add_section(
        "Readiness Category Breakdown",
        result.readiness_categories
    )

    add_section("Strengths", result.strengths)

    add_section("Skill Gaps", result.skill_gaps)

    add_section("Recommended Roles", result.recommended_roles)

    add_section("Learning Roadmap", result.learning_roadmap)

    add_section("Interview Questions", result.interview_questions)

    add_section("Score Explanation", [result.score_explanation])

    add_section("Limitations", result.limitations)

    story.append(Spacer(1, 20))

    story.append(
        Paragraph(
            "Note: This is an AI-generated educational assessment, "
            "not a guarantee of employment or placement.",
            styles["Italic"]
        )
    )

    doc.build(story)

    buffer.seek(0)

    return buffer.getvalue()

# ============================================================
# 2. PYDANTIC MODELS
# ============================================================

class SkillGap(BaseModel):
    skill: str
    importance: str
    reason: str
    recommendation: str


class RoleRecommendation(BaseModel):
    role: str
    reason: str
    existing_skills: list[str] = Field(default_factory=list)
    missing_skills: list[str] = Field(default_factory=list)


class RoadmapItem(BaseModel):
    skill: str
    why_important: str
    learning_activity: str
    expected_outcome: str
    priority: str
    suggested_duration: str


class InterviewQuestion(BaseModel):
    question: str
    category: str
    difficulty: str


class ReadinessCategory(BaseModel):
    category: str
    weight: int
    score: int | None = Field(default=None, ge=0, le=100)
    evidence: str


class CareerAssessment(BaseModel):
    candidate: str
    career_role: str
    student_summary: str

    # These are calculated by Python.
    readiness_score: int = Field(default=0, ge=0, le=100)
    score_coverage: int = Field(default=0, ge=0, le=100)

    readiness_categories: list[ReadinessCategory] = Field(
        default_factory=list
    )

    strengths: list[str] = Field(default_factory=list)

    skill_gaps: list[SkillGap] = Field(
        default_factory=list
    )

    recommended_roles: list[RoleRecommendation] = Field(
        default_factory=list
    )

    learning_roadmap: list[RoadmapItem] = Field(
        default_factory=list
    )

    interview_questions: list[InterviewQuestion] = Field(
        default_factory=list
    )

    score_explanation: str = (
        "Assessment explanation unavailable."
    )

    limitations: list[str] = Field(
        default_factory=list
    )


# ============================================================
# 3. LOAD API KEY
# ============================================================

load_dotenv()

groq_api_key = os.getenv("GROQ_API_KEY")

if not groq_api_key:
    raise ValueError(
        "GROQ_API_KEY is missing. Please check your .env file."
    )


# ============================================================
# 4. INITIALIZE GROQ MODEL
# ============================================================

model = ChatGroq(
    model="openai/gpt-oss-20b",
    api_key=groq_api_key,
    temperature=0,
    max_tokens=8192
)


# ============================================================
# 5. INITIALIZE OUTPUT PARSER
# ============================================================

assessment_parser = PydanticOutputParser(
    pydantic_object=CareerAssessment
)

format_instructions = (
    assessment_parser.get_format_instructions()
)

# ============================================================
# 6. READINESS CATEGORY WEIGHTS
# ============================================================

READINESS_WEIGHTS = {
    "Technical Skills": 30,
    "Project Experience": 25,
    "Problem-Solving Skills": 15,
    "Communication and Interview Preparation": 15,
    "Resume and Portfolio Evidence": 15
}


# ============================================================
# 7. CREATE PROMPT
# ============================================================

final_prompt = PromptTemplate(
    template="""

You are an experienced student career assessment advisor.

Analyze the supplied student profile and generate a detailed,
evidence-based career and placement readiness assessment.

IMPORTANT PROFILE RULES:

- Use the exact candidate name supplied.
- Use the exact career preference supplied.
- Never replace the candidate with another person.
- Never invent education, experience, skills or achievements.
- Base every assessment on the supplied profile.
- Do not assume missing information is evidence.

STUDENT PROFILE

Candidate name: {candidate_name}

Academic details:
{academic_details}

Technical skills:
{technical_skills}

Projects:
{projects}

Preferred career:
{career}


REQUIRED ASSESSMENT SECTIONS

1. STUDENT SUMMARY

Summarize the student's education, skills, projects and career interest.


2. STRENGTHS

Identify relevant strengths supported by the profile.

Return a list of strings.


3. SKILL GAPS

Identify important missing or underdeveloped skills for the
selected career.

For each skill gap include:

- skill
- importance
- reason
- recommendation


4. RECOMMENDED JOB ROLES

Recommend 3 to 4 suitable job roles.

For every role include:

- role
- reason
- existing_skills
- missing_skills


5. LEARNING ROADMAP

Provide at least 5 practical roadmap items when appropriate.

Each item must contain:

- skill
- why_important
- learning_activity
- expected_outcome
- priority
- suggested_duration


6. INTERVIEW QUESTIONS

Provide at least 8 relevant interview questions when appropriate.

Each question must contain:

- question
- category
- difficulty

Category must be one of:
Technical, Programming, Project or HR.

Difficulty must be one of:
Beginner, Intermediate or Advanced.


7. PLACEMENT READINESS ASSESSMENT

Evaluate exactly these five categories:

Technical Skills: 30
Project Experience: 25
Problem-Solving Skills: 15
Communication and Interview Preparation: 15
Resume and Portfolio Evidence: 15

For every category provide:

- category
- weight
- score
- evidence

Score must be between 0 and 100, or null.

SCORING RULES:

Technical Skills:
Evaluate the relevance and demonstrated depth of listed skills.

Project Experience:
Evaluate the relevance, complexity and technical work
described in the supplied projects.

Problem-Solving Skills:
Use available evidence from problem-solving examples,
project decisions or coding experience.
Use null if no meaningful evidence exists.

Communication and Interview Preparation:
Use null if no relevant evidence is supplied.

Resume and Portfolio Evidence:
Use null if no resume, portfolio or project links are supplied.

IMPORTANT:
- Do not use null when meaningful evidence exists.
- Do not invent evidence.
- Missing evidence is not the same as zero ability.
- Explain the evidence supporting each score.
- Use the exact category names and weights.
- Do not calculate the final readiness score.


8. SCORE EXPLANATION

Explain the assessment approach and identify which categories
could and could not be evaluated.


9. LIMITATIONS

List the missing information and limitations of the assessment.


OUTPUT REQUIREMENTS

- Return every required field.
- Return all five readiness categories.
- Use the exact category names and weights.
- Use valid JSON only.
- Do not wrap JSON in Markdown code fences.
- Do not add text outside the JSON.
- Use empty lists only when no relevant items can be generated.
- Do not invent personal information.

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


# ============================================================
# 8. CLEAN JSON RESPONSE
# ============================================================

def clean_json_response(text):

    if not isinstance(text, str):
        raise ValueError("The AI response is not text.")

    text = text.strip()

    # Remove Markdown JSON fences if present.
    text = re.sub(
        r"^```(?:json)?\s*",
        "",
        text,
        flags=re.IGNORECASE
    )

    text = re.sub(
        r"\s*```$",
        "",
        text
    )

    return text.strip()


# ============================================================
# 9. PARSE RESPONSE WITH RETRY
# ============================================================

def parse_with_retry(response):

    original_text = response.content

    print("\n========== RAW AI RESPONSE ==========")
    print(original_text)
    print("=====================================")

    try:

        cleaned_text = clean_json_response(original_text)

        result = assessment_parser.parse(cleaned_text)

    except (OutputParserException, ValidationError, ValueError) as error:

        print("\nInitial parsing failed:")
        print(error)

        correction_prompt = f"""
You returned invalid or incomplete JSON.

Fix the JSON response.

PARSING ERROR:
{error}

ORIGINAL RESPONSE:
{original_text}

IMPORTANT:
- Return complete valid JSON.
- Include every required field.
- Include all five readiness categories.
- Do not invent missing student information.
- Do not calculate the final readiness score.
- Do not add Markdown code fences.
- Do not add explanations outside JSON.

REQUIRED SCHEMA:
{format_instructions}
"""

        corrected_response = model.invoke(correction_prompt)

        corrected_text = clean_json_response(
            corrected_response.content
        )

        print("\n========== CORRECTED AI RESPONSE ==========")
        print(corrected_text)
        print("===========================================")

        result = assessment_parser.parse(corrected_text)

    return normalize_readiness_categories(result)


# ============================================================
# 10. NORMALIZE READINESS CATEGORIES
# ============================================================

def normalize_readiness_categories(result):

    normalized_categories = {}

    for category in result.readiness_categories:

        name = category.category.strip().lower()

        for official_name, official_weight in READINESS_WEIGHTS.items():

            if name == official_name.lower():

                if official_name not in normalized_categories:

                    normalized_categories[official_name] = (
                        category.model_copy(
                            update={
                                "category": official_name,
                                "weight": official_weight
                            }
                        )
                    )

                break

    # Add missing categories as unassessed.
    for name, weight in READINESS_WEIGHTS.items():

        if name not in normalized_categories:

            normalized_categories[name] = ReadinessCategory(
                category=name,
                weight=weight,
                score=None,
                evidence=(
                    "The AI response did not provide sufficient "
                    "evidence to assess this category."
                )
            )

    return result.model_copy(
        update={
            "readiness_categories": list(
                normalized_categories.values()
            )
        }
    )


# ============================================================
# 11. CREATE LANGCHAIN CHAIN
# ============================================================
# 1. Student Profile Summary
profile_chain = (
    profile_summary_prompt
    | model
    | StrOutputParser()
)

# 2. Technical Skill Analysis
skill_chain = (
    skill_prompt_with_format
    | model
    | skill_parser
)

# 3. Skill Gap Analysis
gap_chain = (
    gap_prompt_with_format
    | model
    | gap_parser
)

# 4. Career Recommendations
career_chain = (
    career_prompt_with_format
    | model
    | career_parser
)

# 5. Learning Roadmap
roadmap_chain = (
    roadmap_prompt_with_format
    | model
    | roadmap_parser
)

# 6. Interview Preparation
interview_chain = (
    interview_prompt_with_format
    | model
    | interview_parser
)
final_chain = (
    final_prompt
    | model
    | RunnableLambda(parse_with_retry)
)



# ============================================================
# 12. CALCULATE READINESS SCORE USING PYTHON
# ============================================================

def calculate_readiness_score(result):

    weighted_total = 0
    available_weight = 0

    for category in result.readiness_categories:

        if category.score is None:
            continue

        weight = READINESS_WEIGHTS[category.category]

        weighted_total += category.score * weight
        available_weight += weight

    if available_weight == 0:

        return result.model_copy(
            update={
                "readiness_score": 0,
                "score_coverage": 0
            }
        )

    final_score = round(
        weighted_total / available_weight
    )

    return result.model_copy(
        update={
            "readiness_score": final_score,
            "score_coverage": available_weight
        }
    )



# ============================================================
# 13. GENERATE PDF REPORT
# ============================================================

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

    story.append(
        Paragraph(
            f"<b>Candidate:</b> {candidate_name}",
            styles["Normal"]
        )
    )

    story.append(
        Paragraph(
            f"<b>Career Role:</b> {result.career_role}",
            styles["Normal"]
        )
    )

    if result.score_coverage == 0:
        score_text = "Insufficient evidence to calculate score"
    else:
        score_text = (
            f"{result.readiness_score}/100 "
            f"(Evidence coverage: {result.score_coverage}%)"
        )

    story.append(
        Paragraph(
            f"<b>Readiness Score:</b> {score_text}",
            styles["Normal"]
        )
    )

    def add_section(title, items):

        story.append(Spacer(1, 15))

        story.append(
            Paragraph(title, styles["Heading2"])
        )

        for item in items:

            if isinstance(item, BaseModel):
                item = item.model_dump()

            if isinstance(item, dict):
                item = " | ".join(
                    f"{key.replace('_', ' ').title()}: {value}"
                    for key, value in item.items()
                )

            safe_item = (
                str(item)
                .replace("&", "&amp;")
                .replace("<", "&lt;")
                .replace(">", "&gt;")
            )

            story.append(
                Paragraph(
                    f"• {safe_item}",
                    styles["Normal"]
                )
            )

            story.append(Spacer(1, 5))

    add_section("Student Summary", [result.student_summary])
    add_section("Readiness Category Breakdown", result.readiness_categories)
    add_section("Strengths", result.strengths)
    add_section("Skill Gaps", result.skill_gaps)
    add_section("Recommended Roles", result.recommended_roles)
    add_section("Learning Roadmap", result.learning_roadmap)
    add_section("Interview Questions", result.interview_questions)
    add_section("Score Explanation", [result.score_explanation])
    add_section("Limitations", result.limitations)

    story.append(Spacer(1, 20))

    story.append(
        Paragraph(
            "Note: This is an AI-generated educational assessment, "
            "not a guarantee of employment or placement.",
            styles["Italic"]
        )
    )

    doc.build(story)

    buffer.seek(0)

    return buffer.getvalue()

# ============================================================
# 14. INTEGRATE ALL SIX CHAINS
# ============================================================

def generate_complete_assessment(data):

    # 1. Generate initial assessment (readiness categories)
    result = final_chain.invoke(data)

    # 2. Generate profile summary
    profile = profile_chain.invoke(data)

    # 3. Analyze technical skills
    skills = skill_chain.invoke(data)

    # 4. Identify skill gaps
    gaps = gap_chain.invoke(data)

    # 5. Recommend career roles
    careers = career_chain.invoke(data)

    # 6. Generate learning roadmap
    roadmap_data = {
        **data,
        "skill_gaps": ", ".join(
            item.skill for item in gaps.skill_gaps
        )
    }

    roadmap = roadmap_chain.invoke(roadmap_data)

    # 7. Generate interview questions
    interview = interview_chain.invoke(data)

    # Combine all outputs
    result = result.model_copy(
        update={
            "student_summary": profile,
            "strengths": skills.demonstrated_skills,
            "skill_gaps": gaps.skill_gaps,
            "recommended_roles": careers.recommended_roles,
            "learning_roadmap": roadmap.roadmap,
            "interview_questions": interview.interview_questions
        }
    )

    # Calculate readiness score
    result = calculate_readiness_score(result)

    return result
