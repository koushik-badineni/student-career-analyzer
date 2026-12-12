
from typing import List, Literal
from pydantic import BaseModel, Field


# 1. Technical Skill Analysis
class SkillAnalysis(BaseModel):
    relevant_skills: List[str] = Field(
        description="Skills relevant to the student's career interest"
    )
    demonstrated_skills: List[str] = Field(
        description="Skills supported by the student's project experience"
    )
    unverified_skills: List[str] = Field(
        description="Claimed skills without supporting project evidence"
    )
    improvement_areas: List[str] = Field(
        description="Skills that need further improvement"
    )


# 2. Skill Gap Analysis
class SkillGapItem(BaseModel):
    skill: str
    importance: Literal["High", "Medium", "Low"]
    reason: str
    recommendation: str


class SkillGapAnalysis(BaseModel):
    skill_gaps: List[SkillGapItem]


# 3. Career Recommendations
class RoleItem(BaseModel):
    role: str
    reason: str
    existing_skills: List[str]
    missing_skills: List[str]


class CareerRecommendation(BaseModel):
    recommended_roles: List[RoleItem]


# 4. Learning Roadmap
class RoadmapItem(BaseModel):
    skill: str
    why_important: str
    learning_activity: str
    expected_outcome: str
    priority: Literal["High", "Medium", "Low"]
    suggested_duration: str


class LearningRoadmap(BaseModel):
    roadmap: List[RoadmapItem]


# 5. Interview Preparation
class InterviewQuestion(BaseModel):
    question: str
    category: Literal["Technical", "Programming", "Project", "HR"]
    difficulty: Literal["Beginner", "Intermediate", "Advanced"]


class InterviewPreparation(BaseModel):
    interview_questions: List[InterviewQuestion]
