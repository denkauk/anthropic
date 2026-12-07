import os
import time
import json
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor, as_completed
from dotenv import load_dotenv
import anthropic

load_dotenv()


def main():
    """Batch processing patterns for production workloads."""

    client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

    print("=" * 80)
    print("BATCH PROCESSING PATTERNS")
    print("=" * 80)

    # Sample batch data
    batch_items = [
        {"id": 1, "text": "Excellent product, fast shipping!", "category": "review"},
        {"id": 2, "text": "Poor quality, very disappointed.", "category": "review"},
        {"id": 3, "text": "Average experience, nothing special.", "category": "review"},
        {"id": 4, "text": "Outstanding customer service!", "category": "review"},
        {"id": 5, "text": "Product broke after one week.", "category": "review"},
        {"id": 6, "text": "Great value for money!", "category": "review"},
        {"id": 7, "text": "Would not recommend to others.", "category": "review"},
        {"id": 8, "text": "Exceeded my expectations!", "category": "review"},
    ]

    # Pattern 1: Sequential Processing
    print("\nPATTERN 1: SEQUENTIAL PROCESSING")
    print("-" * 80)

    def process_item_sequential(item):
        """Process a single item."""
        prompt = f"Analyze this customer review and return sentiment (positive/negative/neutral) and a confidence score (0-1):\n\n{item['text']}"

        response = client.messages.create(
            model="claude-haiku-4-5",
            max_tokens=256,
            messages=[{"role": "user", "content": prompt}]
        )

        return {
            "id": item["id"],
            "text": item["text"],
            "analysis": response.content[0].text,
            "tokens": response.usage.output_tokens
        }

    print(f"Processing {len(batch_items)} items sequentially...")
    start_time = time.time()

    sequential_results = []
    for item in batch_items[:3]:  # Process first 3 for demo
        result = process_item_sequential(item)
        sequential_results.append(result)
        print(f"  Processed item {result['id']}: {result['tokens']} tokens")

    sequential_time = time.time() - start_time
    print(f"\n✓ Sequential processing completed in {sequential_time:.2f} seconds")

    # Pattern 2: Parallel Processing
    print("\n" + "=" * 80)
    print("PATTERN 2: PARALLEL PROCESSING (Thread Pool)")
    print("-" * 80)

    def process_item_parallel(item):
        """Process item in parallel (thread-safe)."""
        try:
            prompt = f"Analyze this review sentiment:\n\n{item['text']}\n\nReturn: sentiment (positive/negative/neutral)"

            response = client.messages.create(
                model="claude-haiku-4-5",
                max_tokens=128,
                messages=[{"role": "user", "content": prompt}]
            )

            return {
                "success": True,
                "id": item["id"],
                "analysis": response.content[0].text,
                "tokens": response.usage.output_tokens
            }
        except Exception as e:
            return {
                "success": False,
                "id": item["id"],
                "error": str(e)
            }

    print(f"Processing {len(batch_items)} items in parallel (max 3 workers)...")
    start_time = time.time()

    parallel_results = []
    with ThreadPoolExecutor(max_workers=3) as executor:
        future_to_item = {executor.submit(process_item_parallel, item): item for item in batch_items[:6]}

        for future in as_completed(future_to_item):
            result = future.result()
            parallel_results.append(result)

            if result["success"]:
                print(f"  ✓ Completed item {result['id']}: {result['tokens']} tokens")
            else:
                print(f"  ✗ Failed item {result['id']}: {result['error']}")

    parallel_time = time.time() - start_time
    print(f"\n✓ Parallel processing completed in {parallel_time:.2f} seconds")
    print(f"  Speedup: {sequential_time / parallel_time:.2f}x faster")

    # Pattern 3: Batch with Error Handling and Retry
    print("\n" + "=" * 80)
    print("PATTERN 3: BATCH WITH ERROR HANDLING & RETRY")
    print("-" * 80)

    class BatchProcessor:
        """Robust batch processor with error handling."""

        def __init__(self, client, max_retries=2, retry_delay=1):
            self.client = client
            self.max_retries = max_retries
            self.retry_delay = retry_delay
            self.results = []
            self.errors = []

        def process_with_retry(self, item):
            """Process item with retry logic."""
            for attempt in range(self.max_retries + 1):
                try:
                    response = self.client.messages.create(
                        model="claude-haiku-4-5",
                        max_tokens=128,
                        messages=[{
                            "role": "user",
                            "content": f"Sentiment of: {item['text']}"
                        }]
                    )

                    return {
                        "success": True,
                        "id": item["id"],
                        "result": response.content[0].text,
                        "attempts": attempt + 1
                    }

                except anthropic.RateLimitError as e:
                    if attempt < self.max_retries:
                        time.sleep(self.retry_delay * (2 ** attempt))
                        continue
                    return {
                        "success": False,
                        "id": item["id"],
                        "error": "Rate limit exceeded",
                        "attempts": attempt + 1
                    }
                except Exception as e:
                    return {
                        "success": False,
                        "id": item["id"],
                        "error": str(e),
                        "attempts": attempt + 1
                    }

        def process_batch(self, items, parallel=True, max_workers=3):
            """Process a batch of items."""
            if parallel:
                with ThreadPoolExecutor(max_workers=max_workers) as executor:
                    futures = {executor.submit(self.process_with_retry, item): item for item in items}

                    for future in as_completed(futures):
                        result = future.result()
                        if result["success"]:
                            self.results.append(result)
                        else:
                            self.errors.append(result)
            else:
                for item in items:
                    result = self.process_with_retry(item)
                    if result["success"]:
                        self.results.append(result)
                    else:
                        self.errors.append(result)

        def get_summary(self):
            """Get processing summary."""
            return {
                "total_processed": len(self.results) + len(self.errors),
                "successful": len(self.results),
                "failed": len(self.errors),
                "success_rate": len(self.results) / (len(self.results) + len(self.errors)) * 100 if (
                                                                                                                len(self.results) + len(
                                                                                                            self.errors)) > 0 else 0,
                "average_attempts": sum(r["attempts"] for r in self.results + self.errors) / (
                            len(self.results) + len(self.errors)) if (len(self.results) + len(self.errors)) > 0 else 0
            }

    processor = BatchProcessor(client, max_retries=2, retry_delay=1)

    print(f"Processing batch with error handling...")
    processor.process_batch(batch_items[:5], parallel=True, max_workers=2)

    summary = processor.get_summary()
    print(f"\n✓ Batch processing complete:")
    print(f"  Total Items: {summary['total_processed']}")
    print(f"  Successful: {summary['successful']}")
    print(f"  Failed: {summary['failed']}")
    print(f"  Success Rate: {summary['success_rate']:.1f}%")
    print(f"  Average Attempts: {summary['average_attempts']:.2f}")

    # Pattern 4: Progress Tracking
    print("\n" + "=" * 80)
    print("PATTERN 4: BATCH WITH PROGRESS TRACKING")
    print("-" * 80)

    class ProgressTracker:
        """Track batch processing progress."""

        def __init__(self, total_items):
            self.total_items = total_items
            self.completed = 0
            self.start_time = time.time()

        def update(self, increment=1):
            """Update progress."""
            self.completed += increment
            progress = (self.completed / self.total_items) * 100
            elapsed = time.time() - self.start_time
            rate = self.completed / elapsed if elapsed > 0 else 0
            eta = (self.total_items - self.completed) / rate if rate > 0 else 0

            print(
                f"\r  Progress: {self.completed}/{self.total_items} ({progress:.1f}%) | Rate: {rate:.1f} items/sec | ETA: {eta:.1f}s",
                end="", flush=True)

        def finish(self):
            """Mark as finished."""
            print("\n")

    print(f"Processing {len(batch_items)} items with progress tracking...")

    tracker = ProgressTracker(len(batch_items))

    def process_with_progress(item):
        """Process item and update progress."""
        response = client.messages.create(
            model="claude-haiku-4-5",
            max_tokens=64,
            messages=[{"role": "user", "content": f"Sentiment: {item['text'][:50]}"}]
        )
        tracker.update()
        return {"id": item["id"], "done": True}

    with ThreadPoolExecutor(max_workers=3) as executor:
        futures = [executor.submit(process_with_progress, item) for item in batch_items]
        results = [future.result() for future in as_completed(futures)]

    tracker.finish()
    print(f"✓ All items processed")

    # Pattern 5: Export Results
    print("\n" + "=" * 80)
    print("PATTERN 5: EXPORT RESULTS")
    print("-" * 80)

    def export_batch_results(results, filename="batch_results.json"):
        """Export batch results to JSON."""
        export_data = {
            "generated_at": datetime.now().isoformat(),
            "total_items": len(results),
            "results": results
        }

        with open(filename, 'w') as f:
            json.dump(export_data, f, indent=2)

        return filename

    if parallel_results:
        export_file = export_batch_results(parallel_results[:5])
        print(f"✓ Results exported to: {export_file}")
        print(f"  Sample result:")
        print(f"  {json.dumps(parallel_results[0], indent=4)}")

    print("\n" + "=" * 80)
    print("BATCH PROCESSING PATTERNS DEMONSTRATED")
    print("=" * 80)


if __name__ == "__main__":
    main()