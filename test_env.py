
import os
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv("GOOGLE_API_KEY")

if not api_key:
    print("ERROR: GOOGLE_API_KEY not found in .env")
else:
    print(f"GOOGLE_API_KEY found: {api_key[:5]}...")

try:
    import arxiv
    print("arxiv imported successfully")
except ImportError:
    print("ERROR: arxiv not installed")

try:
    import pypdf
    print("pypdf imported successfully")
except ImportError:
    print("ERROR: pypdf not installed")

try:
    import langchain_google_genai
    print("langchain_google_genai imported successfully")
except ImportError:
    print("ERROR: langchain_google_genai not installed")
