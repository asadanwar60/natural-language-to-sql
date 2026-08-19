from dotenv import  load_dotenv
import os
from langchain_groq import ChatGroq

llm = ChatGroq(
model = "openai/gpt-oss-20b",
groq_api_key = os.environ.get("GROQ_API_KEY"),
temperature=0,
max_retries=2,
)