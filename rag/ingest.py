import shutil
from pathlib import Path

from dotenv import load_dotenv
from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

ROOT = Path(__file__).resolve().parent.parent
DOCS_DIR = ROOT / "docs"
DB_DIR = ROOT / "chroma_db"
EMBEDDING_MODEL = "models/gemini-embedding-001"


def embeddings():
    return GoogleGenerativeAIEmbeddings(model=EMBEDDING_MODEL)


def load_store():
    return Chroma(persist_directory=str(DB_DIR), embedding_function=embeddings())


def main():
    load_dotenv()
    docs = [
        Document(page_content=p.read_text(), metadata={"source": p.name})
        for p in sorted(DOCS_DIR.glob("*.md"))
    ]
    chunks = RecursiveCharacterTextSplitter(chunk_size=400, chunk_overlap=50).split_documents(docs)
    shutil.rmtree(DB_DIR, ignore_errors=True)
    Chroma.from_documents(chunks, embeddings(), persist_directory=str(DB_DIR))
    print(f"Indexed {len(chunks)} chunks from {len(docs)} document(s) into {DB_DIR.name}/")


if __name__ == "__main__":
    main()
