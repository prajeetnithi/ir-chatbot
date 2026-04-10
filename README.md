# Language Model-Based Conversational Chatbot with Information Retrieval

A full-stack local application demonstrating Retrieval-Augmented Generation (RAG) using Python (Flask), Sentence Transformers, FAISS, and the OpenAI API. Ideal for an Information Retrieval final-year project.

## Features
- **General Chat**: Discuss general knowledge relying on the LLM's vast foundational knowledge.
- **Document-Based Chat**: Upload `.txt` or `.pdf` files, index them efficiently via FAISS, and request context-aware specific answers.
- **Modern Responsive Frontend**: Built with pure HTML/CSS/JS (no frameworks) exhibiting a sleek, modern UI.
- **Vector Search**: Local offline-first embedding with `sentence-transformers` (`all-MiniLM-L6-v2`) and FAISS.
- **Chat Memory**: In-memory historical context maintaining a conversational flow.
- **Debug Transparency**: Easily view the actual chunks retrieved by FAISS via the UI.

## Components
- **Backend Folder**: Python API components featuring model separation (`llm.py`, `retriever.py`). 
- **Frontend Folder**: UI assets.
- **Data Folder**: Locally stored text mapping data directory.

## Prerequisites
- Windows OS (or macOS/Linux)
- Python 3.10+
- Valid OpenAI API Key (using `gpt-4o-mini`)

## Setup Instructions

### 1. Configure the Environment
Open the `.env.example` file and add your OpenAI API key, then rename the file to `.env`:
```
OPENAI_API_KEY=your_openai_api_key
```

### 2. Install Dependencies
Open a terminal (PowerShell or Command Prompt) in the project root directory and run:
```bash
pip install -r requirements.txt
```

### 3. Run the Backend API
Start the Flask server from the root directory:
```bash
python -m backend.app
```
*(If the above fails depending on PYTHONPATH, simply `cd backend` and `python app.py`)*
The API will start listening at `http://127.0.0.1:5000`.

### 4. Open the Frontend
Navigate into the `frontend` folder and double click `index.html` to open it in your web browser. 

Alternatively, if you prefer a local server for the client side:
```bash
cd frontend
python -m http.server 8000
```
Then navigate to `http://localhost:8000`.

---
**Enjoy interacting with your Documents using your newly built IR System!**
