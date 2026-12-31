import json
from langchain_chroma import Chroma
from app.config import settings, RACINE
from app.index import get_embeddings
from app.ingestion import make_chunks
from app.recherche import search

questions = json.loads((RACINE / "evaluation" / "jeu_evaluation.json").read_text(encoding="utf-8"))

def evaluate(size):
    store = Chroma.from_documents(make_chunks(settings.documents_dir, size, settings.chunk_overlap),
                                  get_embeddings(), collection_name=f"eval_{size}",
                                  collection_metadata={"hnsw:space": "cosine"})   # in memory only
    found = refused = wrongly = 0
    best_scores = []
    for q in questions:
        results = search(store, q["question"], settings.top_k)
        best = results[0][1]
        best_scores.append(best)
        if q["doit_refuser"]:
            refused += best < settings.seuil
        else:
            wrongly += best < settings.seuil
            expected = {s["document"] for s in q["sources_attendues"]}
            found += bool(expected & {d.metadata["document"] for d, _ in results})
    n = sum(not q["doit_refuser"] for q in questions)
    print(f"| {size} | {found}/{n} | {refused}/{len(questions) - n} | {wrongly} | {sum(best_scores) / len(best_scores):.3f} |")
    for seuil in (0.35, 0.40, 0.45, 0.50, 0.55):
        no = sum(s < seuil for q, s in zip(questions, best_scores) if q["doit_refuser"])
        bad = sum(s < seuil for q, s in zip(questions, best_scores) if not q["doit_refuser"])
        print(f"   seuil {seuil}: refus {no}/6, refus à tort {bad}")

if __name__ == "__main__":
    print("| Taille | Recall@4 | Refus par seuil | Refus à tort | Score moyen |\n|---|---|---|---|---|")
    for size in (300, 500, 1000):
        evaluate(size)