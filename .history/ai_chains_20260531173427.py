import os
from typing import List
from dotenv import load_dotenv
from pydantic import BaseModel, Field

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import PydanticOutputParser, StrOutputParser


import streamlit as st
import os

try:
    GOOGLE_API_KEY = st.secrets["GOOGLE_API_KEY"]
except:
    GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")


class ResumeAnalysis(BaseModel):
    candidate_name: str = Field(description="Candidate name if found")
    eligibility_status: str = Field(description="Eligible, Partially Eligible, or Not Eligible")
    eligibility_score: int = Field(description="Eligibility score out of 100")
    ats_score: int = Field(description="ATS score out of 100")

    short_summary: str = Field(description="Short summary")
    resume_summary: str = Field(description="Detailed resume summary")
    job_match_explanation: str = Field(description="Job match explanation")

    strengths: List[str] = Field(description="Strengths")
    weaknesses: List[str] = Field(description="Weaknesses")
    matched_skills: List[str] = Field(description="Matched skills")
    missing_skills: List[str] = Field(description="Missing skills")
    extracted_skills: List[str] = Field(description="All extracted skills")

    improvement_plan: List[str] = Field(description="Improvement plan")
    suggested_courses: List[str] = Field(description="Suggested courses")
    interview_questions: List[str] = Field(description="Interview questions")

    improved_resume_points: List[str] = Field(description="Improved resume bullet points")
    cover_letter: str = Field(description="Cover letter")
    final_recommendation: str = Field(description="Final recommendation")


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

Analyze the resume for the given job role.

Job Position:
{job_position}

Job Description:
{job_description}

Resume:
{resume_text}

Generate:
1. Eligibility result
2. Eligibility score out of 100
3. ATS score out of 100
4. Short summary
5. Resume summary
6. Job match explanation
7. Strengths
8. Weaknesses
9. Matched skills
10. Missing skills
11. Extracted skills
12. Improvement plan
13. Suggested courses/topics
14. Interview questions
15. Improved resume bullet points
16. Cover letter
17. Final HR recommendation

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


def generate_roadmap_ai(job_position, weaknesses, missing_skills):
    llm = get_llm()

    prompt = PromptTemplate(
        template="""
Create a detailed 30-day roadmap for this candidate.

Job Position:
{job_position}

Weaknesses:
{weaknesses}

Missing Skills:
{missing_skills}

Give:
Week 1
Week 2
Week 3
Week 4
Daily practice plan
Mini project idea
Resume improvement task
Interview preparation task
""",
        input_variables=["job_position", "weaknesses", "missing_skills"]
    )

    chain = prompt | llm | StrOutputParser()

    return chain.invoke({
        "job_position": job_position,
        "weaknesses": weaknesses,
        "missing_skills": missing_skills
    })


def generate_more_questions_ai(job_position, matched_skills, weaknesses, missing_skills):
    llm = get_llm()

    prompt = PromptTemplate(
        template="""
Generate more interview questions.

Job Position:
{job_position}

Matched Skills:
{matched_skills}

Weaknesses:
{weaknesses}

Missing Skills:
{missing_skills}

Generate:
1. HR questions
2. Technical questions
3. Project-based questions
4. Scenario-based questions
5. Questions on missing skills
6. Short answer hints
""",
        input_variables=["job_position", "matched_skills", "weaknesses", "missing_skills"]
    )

    chain = prompt | llm | StrOutputParser()

    return chain.invoke({
        "job_position": job_position,
        "matched_skills": matched_skills,
        "weaknesses": weaknesses,
        "missing_skills": missing_skills
    })


def ask_resume_question_ai(resume_text, analysis, question):
    llm = get_llm()

    prompt = PromptTemplate(
        template="""
You are an AI resume assistant.

Answer the user's question using only the resume and analysis.

Resume:
{resume_text}

Analysis:
{analysis}

Question:
{question}

Give clear and simple answer.
""",
        input_variables=["resume_text", "analysis", "question"]
    )

    chain = prompt | llm | StrOutputParser()

    return chain.invoke({
        "resume_text": resume_text[:10000],
        "analysis": analysis,
        "question": question
    })