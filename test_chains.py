from career_logic import career_chain

result = career_chain.invoke({
    "candidate_name": "Koushik",
    "technical_skills": "Python, SQL, Pandas, NumPy, Scikit-learn, Power BI",
    "projects": "Car Price Prediction using Random Forest, Amazon Review Sentiment Analysis, Blinkit Business Dashboard",
    "academic_details": "B.Tech CSE (IoT), graduation 2026, CGPA 7.43",
    "career": "Junior Data Scientist"
})

print("\nCAREER RECOMMENDATIONS")

for role in result.recommended_roles:
    print("\nRole:", role.role)
    print("Reason:", role.reason)
    print("Existing skills:", role.existing_skills)
    print("Missing skills:", role.missing_skills)

print("\nRESULT TYPE:", type(result))