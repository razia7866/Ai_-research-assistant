from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv
import os

load_dotenv()

# Configure LLM with auto-retry for Rate Limits
llm = ChatGoogleGenerativeAI(
    model="gemini-2.0-flash-001",
    temperature=0.3,
    max_retries=3,
    request_timeout=60
)

def summarize_paper(text):
    prompt = f"""
    You are an expert academic researcher. Summarize this research paper in a structured format:

    ### 📌 Problem Statement
    - What specific problem is this paper trying to solve?

    ### 🏗️ Methodology
    - What is the proposed approach? (Architecture, Algorithms, etc.)
    
    ### 📊 Key Results
    - Quantitative findings (metrics, improvements over SOTA).

    ### ⚠️ Limitations & Future Work
    - What are the weaknesses or missing pieces?

    TEXT:
    {text[:20000]}
    """

    return llm.invoke(prompt).content
