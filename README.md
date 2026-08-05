# Agentic RAG Infrastructure

Agentic RAG system on AWS using LangChain/LangGraph for retrieval and orchestration, hybrid search (BM25 + dense vector) with pgvector, and RAGAS for evaluation.

## Status

- [x] Fetch pipeline: Hacker News API (stories + top-level comments)
- [x] Chunking: recursive splitter, ~512 tokens, 10-20% overlap
- [x] Embedding (local sentence-transformers model, all-MiniLM-L6-v2)
- [x] Vector store: pgvector setup (local Docker Postgres)
- [ ] Hybrid retrieval (BM25 + dense vector)
- [ ] Generation: LLM call with retrieved context
- [ ] End-to-end baseline pipeline test (local/Docker)
- [ ] LangGraph orchestration: query routing (simple/single-hop/multi-hop)
- [ ] Cross-encoder reranking
- [ ] Reflect/retry loop on low-confidence retrieval
- [ ] RAGAS evaluation harness (faithfulness, answer relevancy, context precision, context recall)
- [ ] Containerize pipeline with Docker
- [ ] Terraform: AWS infra (EKS cluster + node groups)
- [ ] End-to-end pipeline test (on EKS)
- [ ] Benchmark/eval results documented

## Stack

LangChain · LangGraph · pgvector · RAGAS · AWS EKS · Docker · Terraform · Python