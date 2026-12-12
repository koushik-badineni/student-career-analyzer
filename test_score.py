from career_logic import CareerAssessment, ReadinessCategory
from career_logic import calculate_readiness_score

result = CareerAssessment(
    candidate="Test Student",
    career_role="Data Scientist",
    student_summary="Testing the readiness score.",
    score_explanation="Testing weighted calculation.",
    readiness_categories=[
        ReadinessCategory(
            category="Technical Skills",
            weight=30,
            score=80,
            evidence="Good technical skills"
        ),
        ReadinessCategory(
            category="Project Experience",
            weight=25,
            score=60,
            evidence="Some project experience"
        ),
        ReadinessCategory(
            category="Problem-Solving Skills",
            weight=15,
            score=70,
            evidence="Good problem-solving"
        )
    ]
)

result = calculate_readiness_score(result)

print("Readiness Score:", result.readiness_score)
print("Score Coverage:", result.score_coverage)