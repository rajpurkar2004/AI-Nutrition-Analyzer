# agents.py
from llama_index import SimpleDirectoryReader, GPTVectorStoreIndex
from dotenv import load_dotenv
import google.generativeai as genai
import os

# Load .env and configure Gemini
load_dotenv()
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

def build_index_from_docs(doc_dir: str):
    # Load documents and build a simple vector index
    docs = SimpleDirectoryReader(doc_dir).load_data()
    index = GPTVectorStoreIndex.from_documents(docs)
    index.save_to_disk('data/index.json')
    return index

def semantic_query(query: str, index_path='data/index.json'):
    # Load index and perform a semantic query using Gemini
    index = GPTVectorStoreIndex.load_from_disk(index_path)
    model = genai.GenerativeModel("gemini-2.5-flash")
    response = model.generate_content(f"Answer this based on nutrition context: {query}")
    return response.text
