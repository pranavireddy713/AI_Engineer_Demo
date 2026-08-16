def chunk_text(text, max_chars=12000):

    chunks = []

    for i in range(0, len(text), max_chars):
        chunks.append(text[i:i + max_chars])

    return chunks


if __name__ == "__main__":

    text = "A" * 50000

    chunks = chunk_text(text)

    print("Original characters:", len(text))
    print("Number of chunks:", len(chunks))

    for i, chunk in enumerate(chunks):
        print(
            f"Chunk {i + 1}: {len(chunk)} characters"
        )