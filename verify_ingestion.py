import weaviate
import os
from dotenv import load_dotenv

load_dotenv()

client = weaviate.connect_to_weaviate_cloud(
    cluster_url=os.getenv("WEAVIATE_URL"),
    auth_credentials=weaviate.auth.AuthApiKey(os.getenv("WEAVIATE_API_KEY"))
)

try:
    planetary_collection = client.collections.get("PlanetaryData")
    
    response = planetary_collection.query.fetch_objects(
        limit=2,
        return_properties=["content", "source"]
    )
    
    print("Retrieved documents:")
    for obj in response.objects:
        print(f"Source: {obj.properties['source']}")
        print(f"Content: {obj.properties['content'][:100]}...")
        print("---")

finally:
    client.close()