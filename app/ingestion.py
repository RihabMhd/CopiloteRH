import re
from pypdf import PdfReader
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

def remove_footer(text):
    lines = [l.strip() for l in text.splitlines() if "Document interne Page" not in l]
    return "\n".join(lines)

def load_documents(docs_dir):
    documents = []
    for f in sorted(docs_dir.glob("*.pdf")):
        for i, page in enumerate(PdfReader(f).pages, start=1):
            documents.append(Document(page_content=remove_footer(page.extract_text()),
                                      metadata={"document": f.name, "page": i}))
    for f in sorted(docs_dir.glob("*.md")):
        documents.append(Document(page_content=f.read_text(encoding="utf-8"),
                                  metadata={"document": f.name}))
    return documents

def is_title(line):
    return bool(line.startswith("#") or re.match(r"Article\s\d+", line) or re.match(r"\d+\.\s", line))

def split_by_section(doc):
    sections, current = [], []
    for line in doc.page_content.splitlines():
        if is_title(line) and current:
            sections.append(Document(page_content="\n".join(current), metadata=doc.metadata))
            current = []
        current.append(line)
    if current:
        sections.append(Document(page_content="\n".join(current), metadata=doc.metadata))
    return sections

def make_chunks(docs_dir, chunk_size, chunk_overlap):
    sections = [s for d in load_documents(docs_dir) for s in split_by_section(d)]
    splitter = RecursiveCharacterTextSplitter(chunk_size=chunk_size, chunk_overlap=chunk_overlap)
    return splitter.split_documents(sections)