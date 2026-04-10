import os
import faiss
import numpy as np
from pypdf import PdfReader
from sentence_transformers import SentenceTransformer
from langchain_text_splitters import RecursiveCharacterTextSplitter

from .utils import clean_text

class DocumentRetriever:
    def __init__(self, data_dir='../data'):
        self.data_dir = data_dir
        if not os.path.exists(self.data_dir):
            os.makedirs(self.data_dir)
            
        # Initialize embedding model and text splitter
        self.encoder = SentenceTransformer('all-MiniLM-L6-v2')
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=300,
            chunk_overlap=50,
            length_function=len
        )
        
        self.index = None
        self.documents = [] # list of dicts: {'text': chunk_text, 'doc_name': filename}
        self.doc_mapping = [] # stores mapping of index to chunk details
        
        # Load existing documents on startup
        self.load_all_documents()

    def process_file(self, filepath):
        """Extracts text from a single file based on extension."""
        ext = filepath.rsplit('.', 1)[-1].lower()
        extracted_text = ""
        
        try:
            if ext == 'txt':
                with open(filepath, 'r', encoding='utf-8') as f:
                    extracted_text = f.read()
            elif ext == 'pdf':
                reader = PdfReader(filepath)
                for page in reader.pages:
                    text = page.extract_text()
                    if text:
                        extracted_text += text + "\n"
        except Exception as e:
            print(f"Error reading {filepath}: {e}")
            
        return clean_text(extracted_text)

    def load_all_documents(self):
        """Loads all documents from data folder, chunks and indexes them."""
        all_chunks = []
        new_doc_mapping = []
        
        if not os.path.exists(self.data_dir):
            os.makedirs(self.data_dir)

        for filename in os.listdir(self.data_dir):
            filepath = os.path.join(self.data_dir, filename)
            if os.path.isfile(filepath):
                text = self.process_file(filepath)
                if text:
                    chunks = self.text_splitter.split_text(text)
                    for chunk in chunks:
                        all_chunks.append(chunk)
                        new_doc_mapping.append({'text': chunk, 'doc_name': filename})
                        
        self.doc_mapping = new_doc_mapping
        
        if all_chunks:
            # Create FAISS index
            embeddings = self.encoder.encode(all_chunks, convert_to_numpy=True)
            dimension = embeddings.shape[1]
            self.index = faiss.IndexFlatL2(dimension)
            self.index.add(embeddings)
        else:
            self.index = None

    def retrieve(self, query, top_k=3, selected_docs=None):
        """Retrieves top_k relevant chunks for the given query."""
        if self.index is None or not self.doc_mapping:
            return []
            
        # Ensure query is meaningful
        if not query.strip():
            return []
            
        query_embedding = self.encoder.encode([query], convert_to_numpy=True)
        distances, indices = self.index.search(query_embedding, top_k * 3) # Retrieve more to filter by doc
        
        results = []
        for i in range(len(indices[0])):
            idx = indices[0][i]
            if idx == -1: # FAISS returns -1 if there are no enough elements
                break
                
            dist = distances[0][i]
            chunk_info = self.doc_mapping[idx]
            
            # Filter by selected documents if provided
            if selected_docs and chunk_info['doc_name'] not in selected_docs:
                continue
                
            # Avoid duplicate chunks
            if any(r['text'] == chunk_info['text'] for r in results):
                continue
                
            results.append({
                'text': chunk_info['text'],
                'doc_name': chunk_info['doc_name'],
                'score': float(dist)
            })
            if len(results) >= top_k:
                break
                
        return results

    def add_document(self, filepath):
        """Process a single recently uploaded document and optimally re-index."""
        # For simplicity, reload everything. A more advanced version would append to existing index.
        self.load_all_documents()
        
    def get_document_names(self):
        if not os.path.exists(self.data_dir):
            return []
        return [f for f in os.listdir(self.data_dir) if os.path.isfile(os.path.join(self.data_dir, f))]
