import pymongo
from sentence_transformers import SentenceTransformer

class MongoRagPipeline:
    def __init__(self, mongo_uri, mongo_db):
        self.mongo_uri = mongo_uri
        self.mongo_db = mongo_db
        # Load the AI model (This downloads ~80MB the first time)
        print("--> Loading AI Model (this takes a moment)...")
        self.model = SentenceTransformer('all-MiniLM-L6-v2')

    @classmethod
    def from_crawler(cls, crawler):
        return cls(
            mongo_uri=crawler.settings.get('MONGO_URI'),
            mongo_db=crawler.settings.get('MONGO_DATABASE', 'uoc_data')
        )

    def open_spider(self, spider):
        self.client = pymongo.MongoClient(self.mongo_uri)
        self.db = self.client[self.mongo_db]
        # Clean the database before starting (optional, keeps it clean for testing)
        self.db['news_articles'].delete_many({})

    def close_spider(self, spider):
        self.client.close()

    def process_item(self, item, spider):
        # 1. Create Vector (The "Brain" part)
        # We only embed the first 500 characters to keep it fast
        text_to_embed = item['title'] + ": " + item['content'][:500]
        vector = self.model.encode(text_to_embed).tolist()

        # 2. Prepare Data
        document = {
            "title": item['title'],
            "url": item['url'],
            "text": item['content'], # Store full text for reading
            "embedding": vector      # Store vector for searching
        }

        # 3. Upload to MongoDB
        self.db['news_articles'].insert_one(document)
        print(f"--> UPLOADED to MongoDB: {item['title']}")
        return item