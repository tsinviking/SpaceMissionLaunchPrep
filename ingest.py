import os
import httpx
import shutil
from dotenv import load_dotenv 
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_chroma import Chroma
# Note: The import below is fine for now, but to clear the warning, you'd install 
# 'langchain-huggingface' and change the import to 'from langchain_huggingface import HuggingFaceEmbeddings'
from langchain_community.embeddings import HuggingFaceEmbeddings 

load_dotenv() 

# --- Configuration ---
PDF_SOURCES = {
    "Rideshare_Guide": "https://storage.googleapis.com/rideshare-static/Rideshare_Payload_Users_Guide.pdf",
    "Cake_Topper_Guide": "https://storage.googleapis.com/rideshare-static/Cake_Topper_Payload_Users_Guide.pdf"
}
DB_PATH = "./falcon_db"

def download_pdfs():
    """Downloads the PDFs from the specified URLs into a local 'docs' folder."""
    if not os.path.exists("docs"):
        os.makedirs("docs")
    
    files = []
    for name, url in PDF_SOURCES.items():
        print(f"📥 Downloading {name} from {url}...")
        try:
            response = httpx.get(url, follow_redirects=True, timeout=30)
            response.raise_for_status() 
            file_path = f"docs/{name}.pdf"
            with open(file_path, "wb") as f:
                f.write(response.content)
            files.append(file_path)
            print(f"   Saved to: {file_path}")
        except httpx.HTTPError as e:
            print(f"❌ Error downloading {name}: {e}")
            
    return files

def ingest_knowledge():
    """
    Core function: Loads PDFs, splits them into semantic chunks, and creates 
    a persistent vector database using a local embedding model and ChromaDB.
    """
    pdf_files = download_pdfs()
    if not pdf_files:
        print("🛑 No PDF files were successfully downloaded. Aborting ingestion.")
        return

    all_splits = []

    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000, 
        chunk_overlap=200, 
        length_function=len
    )

    for pdf in pdf_files:
        print(f"📖 Processing and splitting {pdf}...")
        loader = PyPDFLoader(pdf)
        docs = loader.load()
        splits = text_splitter.split_documents(docs)
        all_splits.extend(splits)

    print(f"📄 Total {len(all_splits)} chunks created from the manuals.")

    embedding_model = HuggingFaceEmbeddings(
        model_name="all-MiniLM-L6-v2", 
        model_kwargs={'device': 'cpu'}
    )
    print("💾 Creating Embeddings and building ChromaDB...")
    
    try:
        if os.path.exists(DB_PATH):
            print(f"⚠️ Deleting existing database at {DB_PATH}...")
            shutil.rmtree(DB_PATH)

        # ⬅️ Persistence is now AUTOMATIC when persist_directory is set ⬅️
        vectorstore = Chroma.from_documents(
            documents=all_splits,
            embedding=embedding_model,
            persist_directory=DB_PATH
        )
        # ❌ REMOVED: vectorstore.persist() 
        
        print(f"✅ Ingestion Complete! Database saved to {DB_PATH}")
        print("\nNEXT STEP: Run 'python server.py' to start the MCP server.")
    except Exception as e:
        print(f"❌ Error during embedding/ChromaDB creation. Error: {e}")


if __name__ == "__main__":
    ingest_knowledge()