
from career_logic import (
    profile_chain,
    skill_chain,
    gap_chain,
    career_chain,
    roadmap_chain,
    interview_chain
)

data = {
    "candidate_name": "Koushik",
    "technical_skills": "Python, SQL, Pandas, NumPy, Scikit-learn, Power BI",
    "projects": "Car Price Prediction using Random Forest, Amazon Review Sentiment Analysis, Blinkit Business Dashboard",
    "academic_details": "B.Tech CSE (IoT), graduation 2026, CGPA 7.43",
    "career": "Junior Data Scientist"
}

tests = {
    "Profile": profile_chain,
    "Skills": skill_chain,
    "Skill Gap": gap_chain,
    "Career": career_chain,
    "Roadmap": roadmap_chain,
    "Interview": interview_chain
}

for name, chain in tests.items():
    try:
        if name == "Roadmap":
            roadmap_data = {
                **data,
                "skill_gaps": "Statistics, Model Deployment, Git, Cloud Platforms"
            }
            result = chain.invoke(roadmap_data)
        else:
            result = chain.invoke(data)

        print(f"\n{name}: SUCCESS")
        print(result)

    except Exception as e:
        print(f"\n{name}: FAILED")
        print(e)