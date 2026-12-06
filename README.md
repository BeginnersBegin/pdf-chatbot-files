# Chatbot for Your Own PDF (Flask + LangChain + watsonx)

Upload a PDF and ask questions about it. The app uses **Retrieval-Augmented
Generation (RAG)**: it splits the PDF into chunks, turns each chunk into an
embedding, finds the chunks that match your question, and has an LLM answer
from those chunks only.

## How it works

```
PDF ─► PyPDFLoader ─► RecursiveCharacterTextSplitter (1024 chars, 64 overlap)
    ─► all-MiniLM-L6-v2 embeddings ─► Chroma vector store
Question ─► MMR retriever (top 6 chunks) ─► Llama 4 Maverick on IBM watsonx ─► answer
```

| File | Purpose |
|---|---|
| `server.py` | Flask server on port 8000. `GET /` serves the page, `POST /process-document` takes the PDF, `POST /process-message` answers a question |
| `worker.py` | LLM and embedding setup, PDF processing, question answering with chat history |
| `templates/index.html`, `static/` | Chat front end (HTML/CSS/JS): PDF upload, light/dark mode, reset |
| `Dockerfile` | Container build |

## Run it

```bash
python3 -m venv my_env
source my_env/bin/activate
pip install -r requirements.txt
pip install "langchain==0.3.27" "langchain-core==0.3.80" "langchain-community==0.3.31" \
  "langchain-huggingface==0.3.1" "langchain-text-splitters==0.3.11" "huggingface-hub==0.36.0" \
  "tokenizers==0.19.1" "transformers==4.43.3" "sentence-transformers==2.7.0" "requests==2.32.5"
python3 server.py
```
Open http://127.0.0.1:8000, upload a PDF, and ask questions.

Or with Docker:
```bash
docker build -t pdf-chatbot .
docker run -p 8000:8000 pdf-chatbot
```

### watsonx credentials

`project_id="skills-network"` only works inside the IBM Skills Network lab.
Elsewhere, pass your own IBM Cloud API key and watsonx project ID to
`ChatWatsonx` in `worker.py` (`apikey=...`, `project_id=...`). Better still,
read them from environment variables, so the key never ends up in Git.

## Changes from the lab code

- **Separate storage for each PDF:** each upload gets its own Chroma collection.
  In the original, a second PDF went into the same collection as the first,
  so answers could mix content from both files.
- **Fresh conversation for each PDF:** chat history is cleared when a new PDF is
  uploaded, so questions about the old file don't leak into the new one.

## Credits

Built while completing the IBM Skills Network guided project
*"Build a Chatbot for Your Data"* (Sina Nazeri, Talha Siddiqui). The front end
and `server.py` come from the project's starter files.
