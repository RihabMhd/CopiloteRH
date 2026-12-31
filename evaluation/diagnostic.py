from app.config import settings
from app.index import open_store
from app.recherche import search
from evaluation.evaluer import questions

store = open_store()
for q in questions:
    if q["id"] in (17, 18, 19, 24):
        print("\n=====", q["id"], q["question"], "\nATTENDU:", q["reponse_attendue"])
        for doc, score in search(store, q["question"], settings.top_k):
            print(f"--- {score:.2f} {doc.metadata}\n{doc.page_content}")