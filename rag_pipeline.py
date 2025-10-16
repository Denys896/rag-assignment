import weaviate
import requests
import json
import os
from dotenv import load_dotenv

load_dotenv()

class RAGPipeline:
    def __init__(self):
        self.client = weaviate.connect_to_weaviate_cloud(
            cluster_url=os.getenv("WEAVIATE_URL"),
            auth_credentials=weaviate.auth.AuthApiKey(os.getenv("WEAVIATE_API_KEY"))
        )
        self.openrouter_api_key = os.getenv("OPENROUTER_API_KEY")
        self.collection = self.client.collections.get("PlanetaryData")
    
    def retrieve_documents(self, query, limit=3):
        """Retrieve relevant documents using semantic search"""
        try:
            response = self.collection.query.near_text(
                query=query,
                limit=limit,
                return_properties=["content", "source"]
            )
            
            return response.objects
        except Exception as e:
            print(f"Retrieval error: {e}")
            return []
    
    def get_llm_response(self, prompt, context=""):
        """Get response from OpenRouter LLM"""
        if context:
            enhanced_prompt = f"Context: {context}\n\nQuestion: {prompt}\n\nAnswer based on the context above:"
        else:
            enhanced_prompt = f"Question: {prompt}\n\nAnswer:"
        
        headers = {
            "Authorization": f"Bearer {self.openrouter_api_key}",
            "Content-Type": "application/json"
        }
        
        data = {
            "model": "anthropic/claude-3-sonnet", 
            "messages": [
                {
                    "role": "user",
                    "content": enhanced_prompt
                }
            ],
            "max_tokens": 500
        }
        
        try:
            response = requests.post(
                "https://openrouter.ai/api/v1/chat/completions",
                headers=headers,
                data=json.dumps(data)
            )
            
            if response.status_code == 200:
                return response.json()["choices"][0]["message"]["content"]
            else:
                return f"Error: {response.status_code}, {response.text}"
        except Exception as e:
            return f"API call failed: {e}"
    
    def rag_answer(self, question):
        """Generate RAG answer with retrieval"""
        print(f"\n🔍 Question: {question}")
        

        retrieved_docs = self.retrieve_documents(question)
        print(f"📚 Retrieved {len(retrieved_docs)} documents")
        

        context = ""
        for i, doc in enumerate(retrieved_docs):
            context += f"[Doc {i+1} from {doc.properties['source']}]: {doc.properties['content']}\n\n"

        rag_response = self.get_llm_response(question, context)
        print(f"🤖 RAG Answer: {rag_response}")
        
        plain_response = self.get_llm_response(question)
        print(f"🧠 Plain LLM Answer: {plain_response}")
        
        return {
            "question": question,
            "retrieved_docs": retrieved_docs,
            "rag_answer": rag_response,
            "plain_llm_answer": plain_response
        }
    
    def close(self):
        """Close the Weaviate connection"""
        self.client.close()

if __name__ == "__main__":
    rag = RAGPipeline()
    
    try:
        questions = [
            "Which planet is the largest?",
            "What is Mars known as?", 
            "Tell me about the planet with beautiful rings",
            "Which world has extremely high temperatures and pressure?",
            "What celestial body has a giant storm spot?"
        ]
        
        results = []
        for question in questions:
            result = rag.rag_answer(question)
            results.append(result)
            print("\n" + "="*50 + "\n")
            
    finally:
        rag.close()