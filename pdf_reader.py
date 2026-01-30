from pypdf import PdfReader
import requests
import os

def download_and_read_pdf(pdf_url, filename):
    os.makedirs("papers", exist_ok=True)
    path = f"papers/{filename}.pdf"

    try:
        # Add headers to mimic a browser
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
        }
        response = requests.get(pdf_url, headers=headers, timeout=10)
        response.raise_for_status()
        
        with open(path, "wb") as f:
            f.write(response.content)

        reader = PdfReader(path)
        text = ""
        for page in reader.pages:
            text += page.extract_text() or ""
            
        return text
    except Exception as e:
        print(f"Error downloading/reading PDF {pdf_url}: {e}")
        return None
