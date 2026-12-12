from prompts.schemas import (
    SkillAnalysis,
    SkillGapAnalysis,
    CareerRecommendation,
    LearningRoadmap,
    InterviewPreparation
)

schemas = [
    SkillAnalysis,
    SkillGapAnalysis,
    CareerRecommendation,
    LearningRoadmap,
    InterviewPreparation
]

for schema in schemas:
    print(f"\n{schema.__name__}")
    print(schema.model_json_schema())