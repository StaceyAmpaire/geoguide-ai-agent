
from src.rag.vector_store import search_knowledge


# Initial retrieval threshold.
# Lower cosine distances indicate greater similarity.
MAX_DISTANCE = 0.70


def retrieve_context(query, top_k=3):
    """
    Retrieve relevant geographical knowledge
    for a user's question.
    """

    results = search_knowledge(query, top_k=top_k)

    relevant_results = [
        result for result in results
        if result["distance"] <= MAX_DISTANCE
    ]

    return relevant_results


def format_context(results):
    """
    Convert retrieved documents into context
    that can be supplied to the LLM.
    """

    if not results:
        return ""

    context = []

    for index, result in enumerate(results, start=1):

        source = result["metadata"]["source"]

        context.append(
            f"""
SOURCE [{index}]: {source}

CONTENT:
{result["content"]}
"""
        )

    return "\n".join(context)


if __name__ == "__main__":

    question = "What facilities are found at Makerere University?"

    results = retrieve_context(question)

    print("Retrieved documents:", len(results))

    print("\nRETRIEVED CONTEXT:")

    print(format_context(results))
