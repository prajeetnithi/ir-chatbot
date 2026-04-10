import ollama
from ollama import Client

try:
    print("Testing connection to wrong port (11435)...")
    client = Client(host='http://localhost:11435')
    response = client.chat(model='llama3', messages=[{'role': 'user', 'content': 'hi'}])
except Exception as e:
    print(f"Error message for wrong port: '{str(e)}'")

try:
    print("\nTesting connection to default port (11434)...")
    response = ollama.chat(model='llama3', messages=[{'role': 'user', 'content': 'hi'}])
    print("Default port success!")
except Exception as e:
    print(f"Error message for default port: '{str(e)}'")
