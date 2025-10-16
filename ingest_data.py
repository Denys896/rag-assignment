import weaviate
import os
from dotenv import load_dotenv

load_dotenv()

client = weaviate.connect_to_weaviate_cloud(
    cluster_url=os.getenv("WEAVIATE_URL"),
    auth_credentials=weaviate.auth.AuthApiKey(os.getenv("WEAVIATE_API_KEY")),
    headers={
        "X-OpenAI-Api-Key": os.getenv("OPENROUTER_API_KEY")
    }
)

try:
    collection_name = "PlanetaryData"
    
    if client.collections.exists(collection_name):
        client.collections.delete(collection_name)
        print("Deleted existing collection")

    client.collections.create(
        name=collection_name,
        vectorizer_config=weaviate.classes.config.Configure.Vectorizer.text2vec_openai(),
        properties=[
            weaviate.classes.config.Property(
                name="content",
                data_type=weaviate.classes.config.DataType.TEXT
            ),
            weaviate.classes.config.Property(
                name="source",
                data_type=weaviate.classes.config.DataType.TEXT
            ),
            weaviate.classes.config.Property(
                name="topic",
                data_type=weaviate.classes.config.DataType.TEXT
            )
        ]
    )
    print("Collection created successfully!")

    documents = []
    for filename in os.listdir("data"):
        if filename.endswith(".md") or filename.endswith(".txt"):
            with open(f"data/{filename}", "r", encoding="utf-8") as f:
                content = f.read()
                documents.append({
                    "content": content,
                    "source": filename,
                    "topic": "planets"
                })

    planetary_collection = client.collections.get(collection_name)
    
    with planetary_collection.batch.dynamic() as batch:
        for i, doc in enumerate(documents):
            print(f"Importing document {i+1}/{len(documents)}")
            batch.add_object(properties=doc)

    print("Data ingestion completed!")

finally:
    client.close()