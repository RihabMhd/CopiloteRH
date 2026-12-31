import uuid
import pytest
from fastapi.testclient import TestClient
from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_core.embeddings import Embeddings
from app.config import settings
from app.ingestion import make_chunks
from app.llm import LLM, LLMUnavailable, get_llm
from app.main import app, get_store

class FakeEmbeddings(Embeddings):
    def embed_documents(self, texts):
        return [self.embed_query(t) for t in texts]
    def embed_query(self, text):
        return [0.0, 1.0] if "Wi-Fi" in text else [1.0, 0.0]

class FakeLLM(LLM):
    def __init__(self, fail=False):
        self.calls, self.fail = 0, fail
    def generate(self, system, user):
        self.calls += 1
        if self.fail:
            raise LLMUnavailable()
        return "22 jours [conges.pdf, page 1]"

def fake_store():
    doc = Document(page_content="22 jours de congé", metadata={"document": "conges.pdf", "page": 1})
    return Chroma.from_documents([doc], FakeEmbeddings(), collection_name=f"test_{uuid.uuid4().hex}",
                                 collection_metadata={"hnsw:space": "cosine"})

@pytest.fixture
def llm():
    return FakeLLM()

@pytest.fixture
def client(llm):
    store = fake_store()
    app.dependency_overrides[get_store] = lambda: store
    app.dependency_overrides[get_llm] = lambda: llm
    yield TestClient(app)
    app.dependency_overrides.clear()

def test_chunk_metadata():
    for c in make_chunks(settings.documents_dir, 500, 50):
        name = c.metadata["document"]
        if name.endswith(".pdf"):
            assert c.metadata["page"] >= 1
        else:
            assert "page" not in c.metadata

def test_refusal_without_llm_call(client, llm):
    r = client.post("/questions", json={"question": "Code du Wi-Fi ?"})
    assert r.json()["refus"] is True
    assert r.json()["sources"] == []
    assert llm.calls == 0

def test_empty_question_422(client):
    r = client.post("/questions", json={"question": "   "})
    assert r.status_code == 422
    assert r.json()["error"]["code"] == "invalid_request"

def test_llm_failure_503(client, llm):
    llm.fail = True
    r = client.post("/questions", json={"question": "Combien de congés ?"})
    assert r.status_code == 503
    assert r.json()["error"]["code"] == "llm_unavailable"