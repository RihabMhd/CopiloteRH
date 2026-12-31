import gradio as gr
from app.index import open_store, count_chunks
from app.llm import get_llm, LLMUnavailable
from app.service import answer

def reply(message, history):
    message = message.strip()
    if not 3 <= len(message) <= 500:
        return "La question doit contenir entre 3 et 500 caractères."
    if count_chunks() == 0:
        return "Index absent : lancez python -m app.indexer"
    try:
        r = answer(message, open_store(), get_llm())
    except LLMUnavailable:
        return "Le service de génération est indisponible."
    lines = [f"- {s['document']}" + (f", page {s['page']}" if s["page"] else "") + f" (score {s['score']:.2f})"
             for s in r["sources"]]
    return r["reponse"] + ("\n\n**Sources**\n" + "\n".join(lines) if lines else "")

demo = gr.ChatInterface(reply, title="Copilote RH")