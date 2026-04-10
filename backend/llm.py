import os
import ollama

# Initialize chat history memory (store recent 5 messages)
# Simple memory format: [{"role": "user", "content": "..."}, {"role": "assistant", "content": "..."}]
chat_memory = []
MAX_MEMORY_LEN = 6 # 3 user messages, 3 bot answers

def get_llm_response(query, context="", mode="general"):
    """
    Calls the local Ollama API (llama3) to generate a response.
    mode can be "general" or "document".
    """
    
    # Construct System Prompt based on mode
    if mode == "document":
        system_prompt = (
            "You are a helpful Information Retrieval Chatbot. "
            "Use the provided context to answer the user's question clearly and concisely. "
            "If the answer is not contained in the context, say 'I cannot find the answer in the provided documents.' "
            "Do not try to make up answers outside the context.\n\n"
            f"Context Information:\n{context}"
        )
    else:
        system_prompt = (
            "You are a helpful conversational AI assistant. Answer general knowledge questions factually."
        )

    try:
        # Initialize client with explicit host to avoid localhost resolution issues
        client = ollama.Client(host='http://127.0.0.1:11434')
        
        # Prepare messages for Ollama
        messages = [{'role': 'system', 'content': system_prompt}]
        
        # Add history
        for msg in chat_memory:
            messages.append({'role': msg['role'], 'content': msg['content']})
            
        # Add new query
        messages.append({'role': 'user', 'content': query})

        # Call Ollama
        response = client.chat(
            model='llama3',
            messages=messages,
            options={
                'temperature': 0.2 if mode == "document" else 0.7,
                'num_predict': 600
            }
        )
        
        answer = response['message']['content']
        
        # Update memory
        chat_memory.append({"role": "user", "content": query})
        chat_memory.append({"role": "assistant", "content": answer})
        
        # Trim memory if too long
        if len(chat_memory) > MAX_MEMORY_LEN:
            chat_memory[:] = chat_memory[-MAX_MEMORY_LEN:]
            
        return answer
        
    except Exception as e:
        return f"Error communicating with local LLM (Ollama): {str(e)}"
        
def clear_memory():
    global chat_memory
    chat_memory = []
