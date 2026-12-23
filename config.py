import os
from pathlib import Path

from dotenv import load_dotenv

# Load variables from a .env file (if present) into the environment
load_dotenv()

# ---------- Paths ----------
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "Data"
VECTORSTORE_DIR = BASE_DIR / "vectorstore"
FAISS_INDEX_PATH = VECTORSTORE_DIR / "index.faiss"
CHUNKS_PATH = VECTORSTORE_DIR / "chunks.json"

# ---------- Flask server (used by app.py) ----------
HOST = os.getenv("HOST", "0.0.0.0")
PORT = int(os.getenv("PORT", "5000"))
DEBUG = os.getenv("FLASK_DEBUG", "false").lower() == "true"

# ---------- Text splitting ----------
CHUNK_SIZE = 800        # characters per chunk
CHUNK_OVERLAP = 150     # characters shared between neighbouring chunks

# ---------- Embeddings / retrieval ----------
EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
TOP_K = 10               # number of chunks passed to the LLM

# ---------- LLM (src/chatbot.py) ----------
# Keep the key in .env or your shell environment, never in the code.
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")
LLM_MODEL = os.getenv("LLM_MODEL", "claude-sonnet-4-5")
MAX_TOKENS = 600
TEMPERATURE = 0.2

SYSTEM_PROMPT = (
    "You are a helpful assistant for our college. Answer the student's question "
    "using ONLY the context provided. If the answer is not in the context, say "
    "\"I don't know based on the available information\" and suggest contacting "
    "the college office. Keep answers clear and concise."
)