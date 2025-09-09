import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv(dotenv_path='../.env') # Assumes .env is in the parent directory

KAFKA_BOOTSTRAP_SERVERS = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "kafka:29092")
INPUT_KAFKA_TOPIC = os.getenv("INPUT_KAFKA_TOPIC", "financial_logs")
OUTPUT_KAFKA_TOPIC = os.getenv("OUTPUT_KAFKA_TOPIC", "alerts")

MODEL_PATH = '../models/model.joblib' # Path relative to this file's location inside the container
