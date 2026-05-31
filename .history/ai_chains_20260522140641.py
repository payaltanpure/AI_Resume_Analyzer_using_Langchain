import os
from typing import List
from dotenv import load_dotenv
from pydantic import BaseModel, Field

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import PydanticOutputParser


load_dotenv()
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")


class ResumeAnalysis(BaseModel):
    candidate_name: str = Field(description="Candidate name if found")
    eligibility_status: str = Field(description="Eligible, Partially Eligible, or Not Eligible")
    eligibility_score: int = Field(description="Eligibility score out of 100")
    ats_score: int = Field(description="ATS score out of 100")
    short_summary: str = Field(description="Candidate summary")
    strengths: List[str] = Field(description="Candidate strengths")
    weaknesses: List[str] = Field(description="Candidate weaknesses")
    matched_skills: List[str] = Field(description="Skills matching with job")
    missing_skills: List[str] = Field(description="Missing skills")
    improvement_plan: List[str] = Field(description="Improvement plan")
    suggested_courses: List[str] = Field(description="Suggested courses")
    interview_questions: List[str] = Field(description="Interview questions")
    improved_resume_points: List[str] = Field(description="Improved resume bullet points")
    cover_letter: str = Field(description="Cover letter")
    final_recommendation: str = Field(description="Final HR recommendation")


parser = PydanticOutputParser(pydantic_object=ResumeAnalysis)


def get_llm():
    return ChatGoogleGenerativeAI(
        model="gemini-2.5-flash",
        google_api_key=GOOGLE_API_KEY,
        temperature=0.3
    )


def analyze_resume_ai(resume_text, job_position, job_description):
    llm = get_llm()

    prompt = PromptTemplate(
        template="""
You are an expert HR recruiter, ATS analyzer, resume improvement expert, and interview coach.

Analyze this resume for the given job role.

Job Position:
{job_position}

Job Description:
{job_description}

Resume:
{resume_text}

Give:
1. Candidate name
2. Eligibility status
3. Eligibility score out of 100
4. ATS score out of 100
5. Short summary
6. Strengths
7. Weaknesses
8. Matched skills
9. Missing skills
10. Improvement plan
11. Suggested courses
12. Interview questions
13. Improved resume bullet points
14. Cover letter
15. Final HR recommendation

Return strictly in this format:
{format_instructions}
""",
        input_variables=["resume_text", "job_position", "job_description"],
        partial_variables={"format_instructions": parser.get_format_instructions()}
    )

    chain = prompt | llm | parser

    return chain.invoke({
        "resume_text": resume_text[:15000],
        "job_position": job_position,
        "job_description": job_description
    })