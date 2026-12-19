import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent 
sys.path.insert(0, str(PROJECT_ROOT))

from app.services.ingestion import load_file, chunk_documents

docs = load_file(Path("data/sample_kb/company_hr_handbook.md"))
chunk_docs = chunk_documents(docs)
print(chunk_docs)