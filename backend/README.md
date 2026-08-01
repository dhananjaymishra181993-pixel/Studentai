# Student RAG backend - quick run

1. Create venv and install:
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements-rag.txt

2. Set OpenAI API key:
   export OPENAI_API_KEY="sk_xxx"   (Windows PowerShell: $env:OPENAI_API_KEY="sk_xxx")

3. Create index (sample):
   python ingest.py --index-dir ./indexdir --sample

4. Run server:
   uvicorn main_rag:app --host 0.0.0.0 --port 8001

5. Test:
   curl -X POST "http://127.0.0.1:8001/rag_chat" -H "Content-Type: application/json" -d '{"question":"Solve x^2+5x+6=0"}'
