import pymongo
from sentence_transformers import SentenceTransformer

# --- CONFIGURATION ---
# REPLACE 'bhanu12345' with your actual password
MONGO_URI = "mongodb+srv://admin:<bhanu12345>@uoc-rag-cluster.v5nclhy.mongodb.net/?appName=UoC-RAG-Cluster"
DB_NAME = "uoc_data"
COLLECTION_NAME = "news_articles"

def search_database(query):
    print("1. Connecting to Database...")
    client = pymongo.MongoClient(MONGO_URI)
    db = client[DB_NAME]
    collection = db[COLLECTION_NAME]

    print("2. Loading AI Model...")
    model = SentenceTransformer('all-MiniLM-L6-v2')

    print(f"3. converting query to numbers: '{query}'")
    query_vector = model.encode(query).tolist()

    print("4. Searching MongoDB...")
    # This is the Pipeline that sends the vector to MongoDB
    results = collection.aggregate([
        {
            "$vectorSearch": {
                "index": "vector_index", # Must match the Index Name you created in Atlas!
                "path": "embedding",     # The field in DB containing the numbers
                "queryVector": query_vector,
                "numCandidates": 100,    # How many neighbors to look at initially
                "limit": 3               # Return top 3 matches
            }
        },
        {
            "$project": {
                "_id": 0,           # Don't return the ID
                "title": 1,         # Return the Title
                "text": 1,          # Return the Text
                "score": { "$meta": "vectorSearchScore" } # Show how confident the AI is
            }
        }
    ])

    print("\n" + "="*40)
    print(f"   AI SEARCH RESULTS FOR: '{query}'")
    print("="*40)
    
    found = False
    for doc in results:
        found = True
        print(f"Title: {doc['title']}")
        print(f"Confidence Score: {doc['score']:.4f}")
        print(f"Snippet: {doc['text'][:200]}...") # Show first 200 chars
        print("-" * 30)
    
    if not found:
        print("No results found. (Did you wait for the Index to become 'Active'?)")

# --- RUN THE SEARCH ---
if __name__ == "__main__":
    # Try asking something that ISN'T exactly in the text, but related in meaning.
    user_query = "Departments" 
    search_database(user_query)