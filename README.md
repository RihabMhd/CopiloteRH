# Copilote RH

Assistant RH interne (RAG) pour l'entreprise fictive Atlas Digital. Il répond en français à partir des documents RH, cite ses sources et refuse quand l'information n'y est pas.

## Installation (Windows, PowerShell, Python 3.12)

```powershell
git clone https://github.com/RihabMhd/CopiloteRH.git
cd CopiloteRH
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
```

Renseignez `GROQ_API_KEY` dans `.env` (clé créée sur console.groq.com). Le fichier `.env` n'est jamais versionné.

## Utilisation

```powershell
python -m app.indexer        # reconstruit chroma_db/ sans doublons
uvicorn app.main:app
```

Le premier lancement télécharge le modèle d'embeddings.

- Chat : http://127.0.0.1:8000/chat
- Documentation de l'API : http://127.0.0.1:8000/docs
- `POST /questions` avec `{"question": "..."}` (3 à 500 caractères). Retourne `reponse`, `refus`, `sources`.
- `GET /sante` : nombre de morceaux indexés.
- Erreurs au format `{"error": {"code": ..., "message": ...}}` : 422 (question invalide), 503 (index absent ou LLM indisponible).

## Fonctionnement

1. `ingestion.py` : lecture des PDF (page par page, pied de page retiré) et des Markdown, découpage par section puis en morceaux de 1000 caractères (chevauchement 50).
2. `index.py` : embeddings `paraphrase-multilingual-MiniLM-L12-v2` normalisés, base Chroma (similarité cosinus).
3. `recherche.py` : 4 passages les plus proches, score minimal 0,35.
4. `service.py` et `llm.py` : prompt (`app/prompts/system.txt`) puis Groq `openai/gpt-oss-20b`, température 0.

Il y a deux niveaux de refus : aucun passage au-dessus du seuil (sans appel au LLM), ou refus du LLM lui-même. Dans les deux cas, aucune source n'est renvoyée.

## Tests

```powershell
python -m pytest -v
```

Les tests utilisent de faux embeddings et un faux LLM : aucun appel à Groq.

## Évaluation

```powershell
python -m evaluation.evaluer   # compare 300, 500 et 1000 sans LLM
python -m evaluation.noter     # réponses aux 32 questions dans evaluation/reponses.csv
```

Sans LLM, seuil 0,35 (26 questions avec réponse, 6 hors corpus) :

| Taille | Recall@4 | Hors corpus refusées par le seuil | Refus à tort | Score moyen |
|---|---|---|---|---|
| 300 | 26/26 | 0/6 | 0 | 0,642 |
| 500 | 25/26 | 0/6 | 0 | 0,629 |
| 1000 | 26/26 | 0/6 | 0 | 0,612 |

Avec LLM, sur les 32 questions (notation manuelle) :

| Réglage | Correctes | Partielles | Fausses |
|---|---|---|---|
| 300, seuil 0,40 | 27 | 0 | 5 |
| 1000, seuil 0,35 (retenu) | 28 | 2 | 2 |

**Choix : 1000.** Le Recall@4 mesure seulement que le bon document est retrouvé, pas le bon passage. À 300, des listes et des tableaux étaient coupés et la réponse manquait dans les passages transmis. À 1000, les sections restent entières.

**Seuil : 0,35.** Les scores des questions hors corpus (jusqu'à 0,66) recouvrent ceux des questions avec réponse (à partir de 0,37). Un seuil plus haut refuse à tort des questions légitimes. Le refus des questions hors corpus repose donc surtout sur le prompt.

## Limites connues

- Question 10 (chien au bureau) : refus à tort. La règle est à la fin d'un article long.
- Question 24 (travail un jour férié) : refus à tort, l'article 7 n'est pas retrouvé dans les 4 passages.
- Questions 18 et 19 : réponse juste mais page citée inexacte.
- Au-delà de 128 tokens, la fin d'un morceau n'est pas prise en compte par le modèle d'embeddings.
- Les réponses du LLM peuvent varier d'un essai à l'autre, même à température 0.
- Les sources affichées sont les passages transmis au LLM, pas seulement ceux cités.

Pistes d'amélioration : reranking, découpage selon le nombre de tokens, vérification automatique des citations.
