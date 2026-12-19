import json
from typing import List
from pydantic import BaseModel, Field, ValidationError

RESUMES = [
    "Arun Kumar has 4 years of experience in Python, FastAPI, and PostgreSQL.",
    "Meena S worked for 2.5 years as a data analyst using SQL, Excel, and PowerBI.",
    "Karthik R is a fresher with skills in React, TypeScript, and Tailwind CSS.",
    "Divya Nair has 6 years in AWS, Docker, Kubernetes, and Terraform.",
    "Rahul V spent 3 years in machine learning with PyTorch, Scikit-learn, and Pandas.",
]

class CandidateProfile(BaseModel):
    name: str
    skills: List[str] = Field(default_factory=list)
    years_experience: float = Field(ge=0)
    confidence: float = Field(ge=0.0, le=1.0)

# Sample comparison outputs (Plain prompting vs JSON mode / response_format)
plain_outputs = [
    '{"name": "Arun Kumar", "skills": ["Python", "FastAPI", "PostgreSQL"], "years_experience": 4, "confidence": 0.95}',
    'Sure! Here is the JSON:\n{"name": "Meena S", "skills": ["SQL", "Excel", "PowerBI"], "years_experience": 2.5}',  # invalid/missing confidence
    '{"name": "Karthik R", "skills": ["React", "TypeScript", "Tailwind CSS"], "years_experience": "fresher", "confidence": 0.7}',  # wrong type
    '{"name": "Divya Nair", "skills": ["AWS", "Docker", "Kubernetes", "Terraform"], "years_experience": 6, "confidence": 0.92}',
    '{"name": "Rahul V", "skills": ["PyTorch", "Scikit-learn", "Pandas"], "years_experience": 3, "confidence": 0.9}',
]

json_mode_outputs = [
    '{"name": "Arun Kumar", "skills": ["Python", "FastAPI", "PostgreSQL"], "years_experience": 4, "confidence": 0.95}',
    '{"name": "Meena S", "skills": ["SQL", "Excel", "PowerBI"], "years_experience": 2.5, "confidence": 0.9}',
    '{"name": "Karthik R", "skills": ["React", "TypeScript", "Tailwind CSS"], "years_experience": 0, "confidence": 0.85}',
    '{"name": "Divya Nair", "skills": ["AWS", "Docker", "Kubernetes", "Terraform"], "years_experience": 6, "confidence": 0.95}',
    '{"name": "Rahul V", "skills": ["PyTorch", "Scikit-learn", "Pandas"], "years_experience": 3, "confidence": 0.92}',
]

def validate_batch(outputs: List[str]):
    invalid = 0
    parsed = []
    for raw in outputs:
        try:
            data = json.loads(raw)
            obj = CandidateProfile(**data)
            parsed.append(obj.model_dump())
        except (json.JSONDecodeError, ValidationError, TypeError):
            invalid += 1
    return invalid, parsed

plain_invalid, plain_parsed = validate_batch(plain_outputs)
json_invalid, json_parsed = validate_batch(json_mode_outputs)

print(f"Plain prompting: {plain_invalid}/5 invalid JSON")
print(f"JSON mode: {json_invalid}/5 invalid JSON")
print("Validated JSON mode records:", json.dumps(json_parsed, indent=2))