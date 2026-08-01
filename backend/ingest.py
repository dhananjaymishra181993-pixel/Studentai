# ingest.py - create index from sample or PDFs
import os
import json
import argparse
from pypdf import PdfReader
import numpy as np
import faiss
import openai

EMBED_MODEL = os.getenv("OPENAI_EMED_MODEL", "text-embedding-3-small")
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 200

SAMPLE_TEXTS = [
    ("NCERT_Math_example.txt", "Solve x^2 + 5x + 6 = 0\nSolution: Factorize (x+2)(x+3)=0 so x=-2, -3."),
    ("Commerce_GST.txt", "GST (Goods and Services Tax) is an indirect tax which replaced many indirect taxes. Types: CGST, SGST, IGST."),
    ("Physics_Newton.txt", "Newton's second law: Force = mass * acceleration. F = m*a. Unit: Newton.")
]

def chunk_text(text, chunk_size=CHUNK_SIZE, overlap=CHUNK_OVERLAP):
    chunks = []
    start = 0
    length = len(text)
    while start < length:
        end = min(start + chunk_size, length)
        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)
        if end == length:
            break
        start = max(0, end - overlap)
    return chunks

def embed_texts(texts, api_key):
    openai.api_key = api_key
    resp = openai.Embedding.create(model=EMBED_MODEL, input=texts)
    embs = [r['embedding'] for r in resp['data']]
    return np.array(embs).astype('float32')

def build_index(embeddings, index_path, n_dim):
    index = faiss.IndexFlatL2(n_dim)
    index.add(embeddings)
    faiss.write_index(index, index_path)
    return index

def ingest(pdfs, index_dir, api_key, use_sample=False):
    os.makedirs(index_dir, exist_ok=True)
    all_texts = []
    metadatas = []
    if use_sample:
        for fname, text in SAMPLE_TEXTS:
            chunks = chunk_text(text)
            for i, c in enumerate(chunks):
                all_texts.append(c)
                metadatas.append({"source": fname, "page": 1, "chunk_index": i})
    else:
        for pdf_path in pdfs:
            print("Processing:", pdf_path)
            reader = PdfReader(pdf_path)
            for i, page in enumerate(reader.pages):
                text = page.extract_text() or ""
                if not text.strip():
                    continue
                chunks = chunk_text(text)
                for j, c in enumerate(chunks):
                    all_texts.append(c)
                    metadatas.append({"source": os.path.basename(pdf_path), "page": i+1, "chunk_index": j})
    if not all_texts:
        raise ValueError("No text extracted; provide PDFs or use --sample")
    print(f"Extracted {len(all_texts)} chunks. Creating embeddings...")
    embs = embed_texts(all_texts, api_key)
    n_dim = embs.shape[1]
    index_path = os.path.join(index_dir, "faiss_index.idx")
    print("Building FAISS index...")
    build_index(embs, index_path, n_dim)
    with open(os.path.join(index_dir, "metadatas.json"), "w", encoding="utf-8") as f:
        json.dump(metadatas, f, ensure_ascii=False, indent=2)
    with open(os.path.join(index_dir, "chunks.json"), "w", encoding="utf-8") as f:
        json.dump(all_texts, f, ensure_ascii=False, indent=2)
    print("Index saved to", index_dir)

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--pdfs", type=str, help="Comma-separated PDF paths (optional)")
    parser.add_argument("--index-dir", type=str, required=True, help="Directory to store index")
    parser.add_argument("--sample", action="store_true", help="Create index from sample texts")
    args = parser.parse_args()
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise ValueError("Set OPENAI_API_KEY environment variable")
    pdf_list = []
    if args.pdfs:
        pdf_list = [p.strip() for p in args.pdfs.split(",") if p.strip()]
    ingest(pdf_list, args.index_dir, api_key, use_sample=args.sample)
