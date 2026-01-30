import arxiv

def fetch_papers(query, max_results=3):
    search = arxiv.Search(
        query=query,
        max_results=max_results,
        sort_by=arxiv.SortCriterion.Relevance
    )

    client = arxiv.Client(
        page_size=max_results,
        delay_seconds=3.0,
        num_retries=5
    )

    papers = []
    max_retries = 3
    for attempt in range(max_retries):
        try:
            # executing the search via the client
            for result in client.results(search):
                papers.append({
                    "title": result.title,
                    "authors": [a.name for a in result.authors],
                    "summary": result.summary,
                    "pdf_url": result.pdf_url
                })
            break # Success, exit retry loop
        except Exception as e:
            print(f"Error fetching papers (Attempt {attempt+1}/{max_retries}): {e}")
            if attempt < max_retries - 1:
                import time
                time.sleep(5)
            else:
                print("❌ Failed to fetch papers after multiple attempts.")
                
    return papers
