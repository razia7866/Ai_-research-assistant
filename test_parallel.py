
import time
from concurrent.futures import ThreadPoolExecutor

def mock_process_item(i):
    time.sleep(1) # Simulate work
    return f"Item {i} processed"

def test_concurrency():
    print("Testing concurrency...")
    start_time = time.time()
    
    items = list(range(5))
    
    with ThreadPoolExecutor(max_workers=5) as executor:
        results = list(executor.map(mock_process_item, items))
        
    end_time = time.time()
    duration = end_time - start_time
    
    print(f"Processed {len(results)} items in {duration:.2f} seconds")
    
    # If sequential, it would take ~5 seconds. Parallel should be ~1 second.
    if duration < 2.0:
        print("✅ Concurrency verified (Execution was fast)")
    else:
        print("❌ Concurrency failed (Execution was slow)")

if __name__ == "__main__":
    test_concurrency()
