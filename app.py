import streamlit as st
from agent import SearchAgent, SummarizerAgent, ComparatorAgent, ChatAgent
from concurrent.futures import ThreadPoolExecutor
import time

# -------------------------------------------------
# PAGE CONFIG
# -------------------------------------------------
st.set_page_config(
    page_title="AI Research Assistant",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)

# -------------------------------------------------
# LOAD CSS
# -------------------------------------------------
try:
    with open("style.css") as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)
except FileNotFoundError:
    pass

# -------------------------------------------------
# SESSION STATE
# -------------------------------------------------
if "papers" not in st.session_state:
    st.session_state.papers = []
if "summaries" not in st.session_state:
    st.session_state.summaries = []
if "comparison" not in st.session_state:
    st.session_state.comparison = ""
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "processing" not in st.session_state:
    st.session_state.processing = False

# -------------------------------------------------
# SIDEBAR
# -------------------------------------------------
with st.sidebar:
    st.title("🧠 AI Research Assistant")
    st.markdown("---")
    
    topic = st.text_input("Research Topic", placeholder="e.g. LLM Agents in Finance")
    max_papers = st.slider("Max Papers", 1, 5, 3)
    
    run_btn = st.button("🚀 Start Research", type="primary")
    
    st.markdown("---")
    st.markdown("### ⚙️ Settings")
    model = st.selectbox("Model", ["Gemini 2.0 Flash", "Gemini Pro (Legacy)"])
    
    if st.button("🗑️ Clear History"):
        st.session_state.papers = []
        st.session_state.summaries = []
        st.session_state.comparison = ""
        st.session_state.chat_history = []
        st.rerun()

# -------------------------------------------------
# MAIN LOGIC
# -------------------------------------------------

if run_btn and topic:
    st.session_state.processing = True
    
    # 1. Search
    with st.status("🔍 Orchestrating Research Agents...", expanded=True) as status:
        st.write("📡 Search Agent: Finding relevant papers...")
        search_agent = SearchAgent()
        # Note: We pass max_papers to ensure we get enough results
        papers = search_agent.search(topic, max_results=max_papers)
        
        if not papers:
            status.update(label="❌ No papers found!", state="error")
            st.stop()
            
        st.session_state.papers = papers
        st.write(f"✅ Found {len(st.session_state.papers)} papers.")
        
        # 2. Summarize
        st.write("📝 Summarizer Agents: Reading & analyzing...")
        summarizer_agent = SummarizerAgent()
        paper_args = [(i, p) for i, p in enumerate(st.session_state.papers)]
        
        # Limit concurrency to 2 to avoid Rate Limit errors on Free Tier
        with ThreadPoolExecutor(max_workers=min(max_papers, 2)) as executor:
            summaries = list(executor.map(summarizer_agent.summarize, paper_args))
        
        st.session_state.summaries = summaries
        st.write("✅ Detailed summaries generated.")
        
        # 3. Compare
        st.write("⚖️ Comparator Agent: Synthesizing insights...")
        comparator_agent = ComparatorAgent()
        comparison = comparator_agent.compare(summaries)
        
        st.session_state.comparison = comparison
        status.update(label="✨ Research Complete!", state="complete", expanded=False)
        
    st.session_state.processing = False

# -------------------------------------------------
# DASHBOARD
# -------------------------------------------------

if not st.session_state.papers:
    st.markdown(
        """
        <div style='text-align: center; padding: 50px;'>
            <h1>Welcome to AI Research Assistant</h1>
            <p style='font-size: 1.2em; color: #888;'>
                Your autonomous team of AI agents for deep scientific research.
                <br>Enter a topic in the sidebar to begin.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )
else:
    # TABS
    tab1, tab2, tab3 = st.tabs(["📊 Executive Report", "📂 Paper Details", "💬 Chat with Papers"])
    
    with tab1:
        st.subheader("⚖️ Comparative Analysis")
        st.markdown(st.session_state.comparison)
        
        st.divider()
        st.subheader("📥 Action")
        st.download_button(
            "Download Report", 
            data=st.session_state.comparison, 
            file_name="research_report.md"
        )

    with tab2:
        col1, col2 = st.columns([1, 2])
        
        with col1:
            st.subheader("📚 Source Papers")
            for i, p in enumerate(st.session_state.papers):
                with st.container():
                    st.markdown(f"""
                    <div class='paper-card'>
                        <h4>{i+1}. {p['title']}</h4>
                        <p style='font-size: 0.8em; color: #ccc;'>{p.get('authors', ['Unknown'])[0]} et al.</p>
                        <a href="{p['pdf_url']}" target="_blank">📄 Read PDF</a>
                    </div>
                    """, unsafe_allow_html=True)
        
        with col2:
            st.subheader("📝 AI Summaries")
            for i, s in enumerate(st.session_state.summaries):
                with st.expander(f"Summary: {st.session_state.papers[i]['title']}", expanded=True):
                    st.markdown(s)

    with tab3:
        st.subheader("💬 Ask Questions")
        
        # Display chat history
        for msg in st.session_state.chat_history:
            if msg["role"] == "user":
                st.markdown(f"<div class='user-message'>👤 {msg['content']}</div>", unsafe_allow_html=True)
            else:
                st.markdown(f"<div class='bot-message'>🤖 {msg['content']}</div>", unsafe_allow_html=True)
        
        # Chat input
        if prompt := st.chat_input("Ask something about these papers..."):
            # Add user message
            st.session_state.chat_history.append({"role": "user", "content": prompt})
            st.markdown(f"<div class='user-message'>👤 {prompt}</div>", unsafe_allow_html=True)
            
            # Generate response
            with st.spinner("Thinking..."):
                chat_agent = ChatAgent()
                # Combine all summaries as context
                context = "\n\n".join(st.session_state.summaries)
                response = chat_agent.ask(prompt, context)
            
            # Add bot message
            st.session_state.chat_history.append({"role": "bot", "content": response})
            st.markdown(f"<div class='bot-message'>🤖 {response}</div>", unsafe_allow_html=True)