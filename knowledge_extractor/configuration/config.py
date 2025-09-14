import os
import json
import base64
import logfire as logger
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

SERVICE_NAME = os.environ.get("SERVICE_NAME")
ENVIRONMENT = os.environ.get("ENVIRONMENT")
LOGFIRE_TOKEN = os.environ.get("LOGFIRE_TOKEN")
logger.configure(token=LOGFIRE_TOKEN, service_name=SERVICE_NAME, environment=ENVIRONMENT)
TIMEZONE = os.environ.get("TIMEZONE")

OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY")
GCP_CREDS = json.loads(base64.b64decode(os.environ.get("GCP_CREDS")))

# Database Configuration
DATABASE_URL = os.environ.get("DATABASE_URL")
DB_HOST = os.environ.get("DB_HOST", "localhost")
DB_PORT = os.environ.get("DB_PORT", "5432")
DB_NAME = os.environ.get("DB_NAME", "knowledge_extractor")
DB_USER = os.environ.get("DB_USER", "postgres")
DB_PASSWORD = os.environ.get("DB_PASSWORD", "password")

BATCH_SIZE = int(os.environ.get("BATCH_SIZE", 5))