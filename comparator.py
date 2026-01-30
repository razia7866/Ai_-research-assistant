from langchain_google_genai import ChatGoogleGenerativeAI

llm = ChatGoogleGenerativeAI(model="gemini-2.0-flash-001")

def compare_papers(summaries):
    prompt = f"""
    You are a Lead Research Scientist. Synthesize a comparative analysis of the following research papers.
    
    Your report should include:
    1. **Thematic Application**: How do these papers relate to each other?
    2. **Comparative Table**: A markdown table comparing Methodology, Accuracy/Results, and Pros/Cons.
    3. **Research Gaps**: What is missing across all these papers?
    4. **Conclusion**: Which paper is most promising for real-world application?

    PAPERS_DATA:
    {summaries}
    """

    try:
        return llm.invoke(prompt).content
    except Exception as e:
        print(f"⚠️ Comparator API Limit: {e}")
        return "⚠️ **Comparison not available due to high API load.** Please try again in a minute."
