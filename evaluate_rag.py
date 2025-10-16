import weaviate
import os
from dotenv import load_dotenv

load_dotenv()

class RAGEvaluator:
    def __init__(self):
        self.client = weaviate.connect_to_weaviate_cloud(
            cluster_url=os.getenv("WEAVIATE_URL"),
            auth_credentials=weaviate.auth.AuthApiKey(os.getenv("WEAVIATE_API_KEY"))
        )
        self.collection = self.client.collections.get("PlanetaryData")
    
    def test_retrieval(self, questions):
        """Test retrieval for different question types"""
        print("🧪 Testing Retrieval Performance\n")
        
        for i, question in enumerate(questions, 1):
            print(f"\n{i}. Question: {question}")
            question_type = "Lexical" if any(word in question.lower() for word in ["largest", "known as", "red planet"]) else "Semantic"
            print(f"   Type: {question_type}")
            
            semantic_response = self.collection.query.near_text(
                query=question,
                limit=2,
                return_properties=["content", "source"]
            )
            
            hybrid_response = self.collection.query.hybrid(
                query=question,
                limit=2,
                return_properties=["content", "source"]
            )
            
            print("   Semantic Results:")
            if semantic_response.objects:
                for doc in semantic_response.objects:
                    source = doc.properties.get('source', 'Unknown')
                    content_preview = doc.properties.get('content', '')[:80]
                    print(f"     - {source}: {content_preview}...")
            else:
                print("     No results")
            
            print("   Hybrid Results:")
            if hybrid_response.objects:
                for doc in hybrid_response.objects:
                    source = doc.properties.get('source', 'Unknown')
                    content_preview = doc.properties.get('content', '')[:80]
                    print(f"     - {source}: {content_preview}...")
            else:
                print("     No results")
    
    def close(self):
        self.client.close()

if __name__ == "__main__":
    evaluator = RAGEvaluator()
    
    try:
        test_questions = [
            "largest planet",
            "red planet",
            "gas giant with many moons",
            "planet with rings",
            "hot planet with thick atmosphere"
        ]
        
        evaluator.test_retrieval(test_questions)
    finally:
        evaluator.close()