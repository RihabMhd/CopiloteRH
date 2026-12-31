def search(store, question, k):
    return store.similarity_search_with_relevance_scores(question, k=k)

def filter_by_threshold(results, seuil):
    return [(doc, score) for doc, score in results if score >= seuil]