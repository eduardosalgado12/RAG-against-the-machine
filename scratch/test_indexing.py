import sys
from pathlib import Path
from typing import Any


def count_matches(chunk: str, query: str) -> int:
    """Count how many query words appear in the chunk."""
    chunk_words = chunk.lower().split()
    query_words = query.lower().split()

    count = 0
    for word in query_words:
        if word in chunk_words:
            count += 1
    return count


def chunk_text(
    file_path: Path, content: str, chunk_size: int
) -> list[dict[str, Any]]:

    if chunk_size <= 0 or chunk_size > 2000:
        raise ValueError("Chunk size must be between 1 and 2000")

    chunks = []

    for start in range(0, len(content), chunk_size):
        # The last chunk must not go past the end of the text
        end = min(start + chunk_size, len(content))

        chunks.append({
            "file_path": str(file_path),
            "first_character_index": start,
            "last_character_index": end
        })
    return chunks


def main() -> int:
    """Split one file into fixed-size chunks and print them."""
    file_path = Path("data/raw/vllm-0.10.1/docs/features/lora.md")

    try:
        with open(file_path, "r", encoding="utf-8") as f:
            content = f.read()
    except (OSError, UnicodeDecodeError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1

    chunk_size = 2000

    try:
        chunks = chunk_text(file_path, content, chunk_size)
    except ValueError as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1

    print(f"Total chunks created: {len(chunks)}")
    for chunk in chunks:
        start = chunk["first_character_index"]
        end = chunk["last_character_index"]
        score = count_matches(content[start:end], "how to serve lora adapters")
        chunk["score"] = score

    scores = sorted(chunks, key=lambda item: item["score"], reverse=True)
    best_scores = scores[:3]
    for chunk in best_scores:
        start = chunk["first_character_index"]
        end = chunk["last_character_index"]
        print(chunk["score"], start, end)
        print(content[start:end][:100])

    return 0


if __name__ == "__main__":
    sys.exit(main())
