import os
from dotenv import load_dotenv

load_dotenv()

TEST_SERVER_URL = "http://20.244.56.144/evaluation-service"
CLIENT_ID = os.getenv("CLIENT_ID")
CLIENT_SECRET = os.getenv("CLIENT_SECRET")
ACCESS_TOKEN = os.getenv("ACCESS_TOKEN")