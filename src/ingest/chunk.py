import tiktoken

# Import path note: LangChain moved text splitters into a separate
# `langchain_text_splitters` package in more recent versions. If this
# import fails, check `pip show langchain` / `langchain-text-splitters`
# and adjust — I can't confirm which version you'll actually get installed.
try:
    from langchain_text_splitters import RecursiveCharacterTextSplitter
except ImportError:
    from langchain.text_splitter import RecursiveCharacterTextSplitter

_encoding = tiktoken.get_encoding("cl100k_base")

def _token_len(text):
    return len(_encoding.encode(text))

def get_splitter(chunk_size=512, overlap_ratio=0.15):
    return RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=int(chunk_size * overlap_ratio),
        length_function=_token_len,
    )

def chunk_documents(docs, chunk_size=512, overlap_ratio=0.15):
    splitter = get_splitter(chunk_size, overlap_ratio)
    chunks = []
    for doc in docs:
        text_chunks = splitter.split_text(doc["text"])
        for i, chunk_text in enumerate(text_chunks):
            chunks.append({
                "doc_id": doc["id"],
                "chunk_index": i,
                "title": doc["title"],
                "url": doc["url"],
                "text": chunk_text,
            })
    return chunks

if __name__ == "__main__":
    from fetch_hn import fetch_corpus
    corpus = fetch_corpus(limit=50)
    chunks = chunk_documents(corpus)
    print(f"{len(corpus)} docs → {len(chunks)} chunks")