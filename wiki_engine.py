from json.decoder import JSONDecodeError
import re
import requests

HEADERS = {
    "User-Agent": "EVA-Assistant/1.0 (contact@example.com)"
}

WIKI_API_URL = "https://en.wikipedia.org/w/api.php"


def clean_query(query: str) -> str:
    """Strips voice assistant conversational filler (e.g. 'who is', 'tell me about')."""
    patterns = [
        r"^(who is|who was|who were)\b",
        r"^(what is|what are|what was|what were)\b",
        r"^(tell me about|tell me something about)\b",
        r"^(explain|define|search for|information on|info on)\b",
        r"^(can you tell me about|do you know about)\b",
    ]

    cleaned = query.strip()
    for pattern in patterns:
        cleaned = re.sub(pattern, "", cleaned, flags=re.IGNORECASE).strip()

    return cleaned if cleaned else query.strip()


def fetch_wikipedia_summary(query: str, max_sentences: int = 3) -> str:
    """Searches Wikipedia and fetches a concise summary for voice assistants.

    - Cleans filler words ('who is', 'tell me about') first.
    - Limits speech response to `max_sentences`.
    """
    if not query or not query.strip():
        return "Please provide a valid topic to search."

    search_term = clean_query(query)

    try:
        search_params = {
            "action": "query",
            "format": "json",
            "list": "search",
            "srsearch": search_term,
            "srlimit": 1,
        }

        search_resp = requests.get(
            WIKI_API_URL, headers=HEADERS, params=search_params, timeout=5
        )
        search_resp.raise_for_status()
        search_data = search_resp.json()

        search_results = search_data.get("query", {}).get("search", [])
        if not search_results:
            return f"I couldn't find a Wikipedia article matching '{query}'."

        best_title = search_results[0]["title"]

        extract_params = {
            "action": "query",
            "format": "json",
            "titles": best_title,
            "prop": "extracts",
            "exintro": True,
            "explaintext": True,
            "redirects": 1,
        }

        extract_resp = requests.get(
            WIKI_API_URL, headers=HEADERS, params=extract_params, timeout=5
        )
        extract_resp.raise_for_status()
        extract_data = extract_resp.json()

        pages = extract_data.get("query", {}).get("pages", {})

        for page_id, page_info in pages.items():
            if page_id != "-1":
                extract = page_info.get("extract", "").strip()
                if extract:
                    # Truncate to top N sentences for speech output
                    sentences = extract.split(". ")
                    if len(sentences) > max_sentences:
                        extract = ". ".join(sentences[:max_sentences])
                        if not extract.endswith("."):
                            extract += "."
                    return extract
                return f"Found Wikipedia information for '{best_title}', but no text summary was available."

        return f"I couldn't retrieve detailed information for '{query}'."

    except (JSONDecodeError, ValueError):
        print("[WIKI ENGINE] Error: Received unparseable response from Wikipedia.")
        return "I'm sorry, Wikipedia returned an unreadable response."

    except requests.exceptions.Timeout:
        print("[WIKI ENGINE] Error: Request timed out.")
        return "The search request timed out. Please try again."

    except requests.exceptions.RequestException as e:
        print(f"[WIKI ENGINE] Request failed: {e}")
        return "I couldn't connect to Wikipedia right now."


if __name__ == "__main__":
    test_queries = [
        "who is Albert Einstein",
        "tell me about python programming",
        "black holes",
    ]

    for q in test_queries:
        print(f"Query: '{q}'")
        summary = fetch_wikipedia_summary(q, max_sentences=2)
        print("EVA Speaking:\n", summary)
        print("-" * 50)