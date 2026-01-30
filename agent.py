from paper_fetcher import fetch_papers
from pdf_reader import download_and_read_pdf
from summarizer import summarize_paper
from comparator import compare_papers
from concurrent.futures import ThreadPoolExecutor
import time

class SearchAgent:
    def search(self, topic, max_results=3):
        print(f"🔎 Search Agent looking for: {topic}")
        return fetch_papers(topic, max_results)

class SummarizerAgent:
    def summarize(self, args):
        i, paper = args
        print(f"📝 Summarizer Agent reading: {paper['title']}")
        text = download_and_read_pdf(paper["pdf_url"], f"paper_{i}")
        
        # FALLBACK: If PDF download fails, use the abstract
        if not text:
            print(f"⚠️ Agent switching to abstract for {paper['title']}")
            text = f"Title: {paper['title']}\nAbstract: {paper['summary']}"
            paper["source"] = "Abstract"
        else:
            paper["source"] = "Full Paper"

        # Add delay to avoid Rate Limits (Free Tier)
        time.sleep(10)
        
        try:
            return summarize_paper(text)
        except Exception as e:
            print(f"⚠️ API Limit hit for {paper['title']}: {e}")
            return f"**[Rate Limit - Showing Abstract]**\n\n{paper['summary']}"

class ComparatorAgent:
    def compare(self, summaries):
        print(f"⚖️ Comparator Agent analyzing {len(summaries)} papers...")
        return compare_papers(summaries)

def run_agent(topic):
    # Initialize the Multi-Agent System
    search_agent = SearchAgent()
    summarizer_agent = SummarizerAgent()
    comparator_agent = ComparatorAgent()

    # 1. Search Agent
    papers = search_agent.search(topic)
    
    if not papers:
        return [], [], "No papers found to analyze. Please check your internet connection or try a different topic."
    
    # 2. Parallel Summarizer Agents
    paper_args = [(i, p) for i, p in enumerate(papers)]
    
    with ThreadPoolExecutor(max_workers=1) as executor:
        # We are effectively spawning multiple instances of the Summarizer Agent
        summaries = list(executor.map(summarizer_agent.summarize, paper_args))

    # 3. Comparator Agent
    comparison = comparator_agent.compare(summaries)

    return papers, summaries, comparison

class ChatAgent:
    def __init__(self):
        from langchain_google_genai import ChatGoogleGenerativeAI
        self.llm = ChatGoogleGenerativeAI(model="gemini-2.0-flash-001", temperature=0.5)

    def ask(self, query, context):
        prompt = f"""
        You are a research assistant. Answer the user's question based strictly on the provided research paper summaries.
        
        CONTEXT (Paper Summaries):
        {context}
        
        USER QUESTION:
        {query}
        
        ANSWER:
        """
        return self.llm.invoke(prompt).content

