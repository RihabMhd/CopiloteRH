from pathlib import Path
from app.config import settings
from app.recherche import search, filter_by_threshold

REFUSAL = "Je ne trouve pas cette information dans les documents RH d'Atlas Digital."
SYSTEM_PROMPT = (Path(__file__).parent / "prompts" / "system.txt").read_text(encoding="utf-8")

def build_context(results):
    parts = []
    for doc, _ in results:
        label = doc.metadata["document"]
        if "page" in doc.metadata:
            label += f", page {doc.metadata['page']}"
        parts.append(f"[{label}]\n{doc.page_content}")
    return "\n\n".join(parts)

def answer(question, store, llm):
    refusal = {"reponse": REFUSAL, "refus": True, "sources": []}
    kept = filter_by_threshold(search(store, question, settings.top_k), settings.seuil)
    if not kept:
        return refusal
    text = llm.generate(SYSTEM_PROMPT, f"Passages :\n{build_context(kept)}\n\nQuestion : {question}")
    text = text.strip().replace("\u202f", " ").replace("’", "'")
    if REFUSAL in text:
        return refusal
    sources = [{"document": d.metadata["document"], "page": d.metadata.get("page"),
                "extrait": d.page_content, "score": s} for d, s in kept]
    return {"reponse": text, "refus": False, "sources": sources}