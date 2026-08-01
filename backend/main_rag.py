# main_rag.py - simple FAISS-backed RAG server (OpenAI)
import os
import json
from fastapi import FastAPI
from pydantic import BaseModel
import openai
import numpy as np
import faiss

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
OPENAI_EMBED_MODEL = os.getenv("OPENAI_EMBED_MODEL", "text-embedding-3-small")
LLM_MODEL = os.getenv("OPENAI_MODEL", "gpt-3.5-turbo")
INDEX_DIR = os.getenv("INDEX_DIR", "./indexdir")
TOP_K = 4

openai.api_key = OPENAI_API_KEY

INDEX_PATH = os.path.join(INDEX_DIR, "faiss_index.idx")
METADATA_PATH = os.path.join(INDEX_DIR, "metadatas.json")
CHUNKS_PATH = os.path.join(INDEX_DIR, "chunks.json")

if not os.path.exists(INDEX_PATH):
    raise FileNotFoundError(f"FAISS index not found at {INDEX_PATH}. Run ingest.py first.")

index = faiss.read_index(INDEX_PATH)
with open(METADATA_PATH, "r", encoding="utf-8") as f:
    metadatas = json.load(f)
with open(CHUNKS_PATH, "r", encoding="utf-8") as f:
    chunks = json.load(f)

app = FastAPI(title="Student RAG Backend")

class RAGRequest(BaseModel):
    question: str
    top_k: int = TOP_K
    max_tokens: int = 400

def embed_text(text: str):
    resp = openai.Embedding.create(model=OPENAI_EMBED_MODEL, input=text)
    return np.array(resp['data'][0]['embedding']).astype('float32')

def retrieve(query: str, top_k: int):
    q_emb = embed_text(query)
    q_emb = q_emb.reshape(1, -1)
    distances, indices = index.search(q_emb, top_k)
    results = []
    for idx in indices[0]:
        if idx < 0 or idx >= len(chunks):
            continue
        results.append({
            "chunk": chunks[idx],
            "metadata": metadatas[idx]
        })
    return results

SYSTEM_PROMPT = """
You are a helpful Student Assistant. Use the provided context from school books and notes to answer the user's question.
- Show step-by-step calculations for math problems.
- Cite sources from the context: for each sourced paragraph append [source: filename page X].
- If the context does not contain an answer, say you don't know and provide general guidance.
"""

@app.post("/rag_chat")
def rag_chat(req: RAGRequest):
    if not OPENAI_API_KEY:
        return {"answer": "Server misconfigured: OPENAI_API_KEY not set."}
    retrieved = retrieve(req.question, req.top_k)
    context_pieces = []
    for r in retrieved:
        md = r["metadata"]
        source_line = f"[source: {md.get('source')} page {md.get('page')}]"
        context_pieces.append(f"{r['chunk']}\n{source_line}")
    context = "\n\n---\n\n".join(context_pieces) if context_pieces else ""
    prompt = f"""{SYSTEM_PROMPT}

Context:
{context}

User question:
{req.question}

Instructions:
- Answer using the context where possible. Cite the relevant source tags in square brackets.
- Keep the answer focused and for school-level students.
"""
    try:
        resp = openai.ChatCompletion.create(
            model=LLM_MODEL,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": prompt}
            ],
            max_tokens=req.max_tokens,
            temperature=0.2
        )
        answer = resp["choices"][0]["message"]["content"].strip()
        return {"answer": answer, "retrieved_count": len(retrieved), "retrieved": retrieved}
    except Exception as e:
        return {"answer": f"Error from OpenAI: {str(e)}"}
