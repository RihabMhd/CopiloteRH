import csv, time
from app.config import RACINE
from app.index import open_store
from app.llm import get_llm, LLMUnavailable
from app.service import answer
from evaluation.evaluer import questions

store, llm = open_store(), get_llm()
with open(RACINE / "evaluation" / "reponses.csv", "w", newline="", encoding="utf-8-sig") as f:
    out = csv.writer(f, delimiter=";")
    out.writerow(["id", "question", "attendue", "obtenue", "note"])
    for q in questions:
        for attempt in range(3):
            try:
                text = answer(q["question"], store, llm)["reponse"]
                break
            except LLMUnavailable:
                text = "ERREUR"
                time.sleep(60)                 # rate limit: wait and retry
        out.writerow([q["id"], q["question"], q["reponse_attendue"], text, ""])
        print(q["id"], "ok")
        time.sleep(10)