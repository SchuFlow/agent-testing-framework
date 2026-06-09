import os
from dotenv import load_dotenv

load_dotenv()

BACKEND = (os.getenv("BACKEND") or "azure").lower()

AZURE_CONFIG = {
    "deployment": os.getenv("AZURE_OPENAI_DEPLOYMENT"),
    "api_version": os.getenv("AZURE_OPENAI_API_VERSION"),
    "api_key": os.getenv("AZURE_OPENAI_API_KEY"),
}

AWS_CONFIG = {
    "model_id": os.getenv("AWS_MODEL_ID"),
    "region": os.getenv("AWS_REGION_NAME"),
    "endpoint": os.getenv("AWS_ENDPOINT"),
    "api_key": os.getenv("AWS_BEARER_TOKEN_BEDROCK"),
}

N_RUNS = 3
TIMEOUT_LIMIT = 20.0

TEST_SETUPS = [
    {"name": "comfort", "file": "experiments/test-data/comfort-test.json"},
    {"name": "complex", "file": "experiments/test-data/complex-test.json"},
    {"name": "gva", "file": "experiments/test-data/gva-test.json"},
]

TEST_MODES = [
    {"id": "fast", "delay": 0},
    {"id": "delayed", "delay": 15},
]
