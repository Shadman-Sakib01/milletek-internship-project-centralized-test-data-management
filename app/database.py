from pymongo import MongoClient
from app.config import Config

class Database:
    client = None
    db = None

    @classmethod
    def connect(cls):
        if cls.client is None:
            cls.client = MongoClient(Config.MONGODB_URI)
            # Extract database name from URI or use a default
            db_name = Config.MONGODB_URI.split("/")[-1]
            if not db_name:
                db_name = "test_data_mgmt"
            cls.db = cls.client[db_name]
            print(f"Connected to MongoDB at {Config.MONGODB_URI}")

    @classmethod
    def get_db(cls):
        if cls.db is None:
            cls.connect()
        return cls.db

db = Database.get_db()
