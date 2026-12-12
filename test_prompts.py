from prompts.profile_prompt import profile_summary_prompt
from prompts.skill_prompt import technical_skill_prompt
from prompts.career_prompt import career_recommendation_prompt
from prompts.gap_prompt import skill_gap_prompt
from prompts.roadmap_prompt import learning_roadmap_prompt
from prompts.interview_prompt import interview_preparation_prompt

prompts = [
    profile_summary_prompt,
    technical_skill_prompt,
    career_recommendation_prompt,
    skill_gap_prompt,
    learning_roadmap_prompt,
    interview_preparation_prompt
]

for prompt in prompts:
    print(prompt.input_variables)
from prompts.skill_prompt import technical_skill_prompt
from prompts.schemas import SkillAnalysis
from langchain_core.output_parsers import PydanticOutputParser

skill_parser = PydanticOutputParser(pydantic_object=SkillAnalysis)

skill_prompt_with_format = technical_skill_prompt.partial(
    format_instructions=skill_parser.get_format_instructions()
)

print("\nSkill prompt with format instructions:")
print(skill_prompt_with_format.input_variables)
from prompts.gap_prompt import skill_gap_prompt
from prompts.career_prompt import career_recommendation_prompt
from prompts.roadmap_prompt import learning_roadmap_prompt
from prompts.interview_prompt import interview_preparation_prompt

from prompts.schemas import (
    SkillGapAnalysis,
    CareerRecommendation,
    LearningRoadmap,
    InterviewPreparation
)

from langchain_core.output_parsers import PydanticOutputParser

gap_parser = PydanticOutputParser(pydantic_object=SkillGapAnalysis)
career_parser = PydanticOutputParser(pydantic_object=CareerRecommendation)
roadmap_parser = PydanticOutputParser(pydantic_object=LearningRoadmap)
interview_parser = PydanticOutputParser(pydantic_object=InterviewPreparation)

connections = [
    skill_prompt_with_format,
    skill_gap_prompt.partial(
        format_instructions=gap_parser.get_format_instructions()
    ),
    career_recommendation_prompt.partial(
        format_instructions=career_parser.get_format_instructions()
    ),
    learning_roadmap_prompt.partial(
        format_instructions=roadmap_parser.get_format_instructions()
    ),
    interview_preparation_prompt.partial(
        format_instructions=interview_parser.get_format_instructions()
    )
]

for i, prompt in enumerate(connections, start=1):
    print(f"Prompt {i}: {prompt.input_variables}")