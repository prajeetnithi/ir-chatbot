from flask import Flask, request, jsonify
from flask_cors import CORS
from werkzeug.utils import secure_filename
import os
from dotenv import load_dotenv

from .retriever import DocumentRetriever
from .llm import get_llm_response, clear_memory
from .utils import allowed_file

# Load environment variables
load_dotenv()

app = Flask(__name__)
# Enable CORS for all routes so frontend fetch works
CORS(app)

# Initialize retriever
current_dir = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(current_dir, '..', 'data')
print(f"Initializing DocumentRetriever with data dir: {DATA_DIR}...")
retriever = DocumentRetriever(data_dir=DATA_DIR)
print("DocumentRetriever initialized successfully.")

@app.route('/api/chat', methods=['POST'])
def chat():
    data = request.get_json()
    if not data or 'query' not in data:
        return jsonify({"error": "No query provided"}), 400
        
    query = data['query']
    mode = data.get('mode', 'general') # "general" or "document"
    selected_docs = data.get('selected_docs', [])
    
    context = ""
    # Retrieve documents if mode is document
    if mode == "document":
        retrieved_chunks = retriever.retrieve(query, top_k=3, selected_docs=selected_docs)
        if retrieved_chunks:
            context = "\n\n---\n\n".join([f"Source: {c['doc_name']}\n{c['text']}" for c in retrieved_chunks])
            
    # Generate response
    response_text = get_llm_response(query, context, mode)
    
    return jsonify({
        "response": response_text,
        "context_used": bool(context),
        "debug_context": context if context else None
    })

@app.route('/api/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return jsonify({"error": "No file part"}), 400
        
    file = request.files['file']
    if file.filename == '':
        return jsonify({"error": "No selected file"}), 400
        
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        if not os.path.exists(DATA_DIR):
            os.makedirs(DATA_DIR)
            
        filepath = os.path.join(DATA_DIR, filename)
        file.save(filepath)
        
        # Add to retriever
        retriever.add_document(filepath)
        
        return jsonify({"message": f"Successfully uploaded and indexed {filename}", "filename": filename}), 200
        
    return jsonify({"error": "File type not allowed (only .txt, .pdf)"}), 400

@app.route('/api/documents', methods=['GET'])
def get_documents():
    docs = retriever.get_document_names()
    return jsonify({"documents": docs}), 200

@app.route('/api/clear-memory', methods=['POST'])
def reset_memory():
    clear_memory()
    return jsonify({"message": "Memory cleared"}), 200

if __name__ == '__main__':
    app.run(debug=True, port=5000)
