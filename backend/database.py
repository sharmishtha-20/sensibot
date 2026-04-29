import certifi
from motor.motor_asyncio import AsyncIOMotorClient
from config import get_settings

settings = get_settings()
client: AsyncIOMotorClient = None  # type: ignore

async def connect_db():
    global client
    try:
        client = AsyncIOMotorClient(
            settings.mongodb_uri,
            tls=True,
            # This bypasses the handshake check entirely
            tlsAllowInvalidCertificates=True, 
            serverSelectionTimeoutMS=5000
        )
        await client.admin.command('ping')
        print(f"✅ Connected to MongoDB: {settings.db_name}")
    except Exception as e:
        print(f"❌ Failed to connect to MongoDB: {e}")

async def close_db():
    global client
    if client:
        client.close()
        print("Closed MongoDB connection.")

def get_database():
    return client[settings.db_name]

def get_users_collection():
    return get_database()["users"]

def get_sessions_collection():
    return get_database()["chat_sessions"]

def get_assessments_collection():
    return get_database()["assessments"]

