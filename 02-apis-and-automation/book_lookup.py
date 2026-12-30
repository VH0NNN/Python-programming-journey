import requests


def lookup_books(title, limit=3):
    url = "https://openlibrary.org/search.json"
    params = {
        "q": title,
        "limit": limit,
        "fields": "title,author_name,first_publish_year",
    }

    print(f"Searching Open Library for '{title}'...")
    try:
        response = requests.get(url, params=params, timeout=15)
    except requests.RequestException as err:
        print(f"[!] Network error: {err}")
        return []

    if response.status_code != 200:
        print(f"[!] Request failed with status code: {response.status_code}")
        return []

    try:
        data = response.json()
    except ValueError:
        print("[!] Response was not valid JSON.")
        return []

    return data.get("docs", [])


def main():
    try:
        title = input("Enter a book title to look up: ").strip()
    except (KeyboardInterrupt, EOFError):
        print("\nGoodbye!")
        return

    if not title:
        print("[!] Book title cannot be empty.")
        return

    docs = lookup_books(title)
    if not docs:
        print("[!] No book found.")
        return

    for i, book in enumerate(docs, start=1):
        title_text = book.get("title", "Unknown")
        authors = book.get("author_name", ["Unknown"])
        year = book.get("first_publish_year", "Unknown")
        print(f"{i}. {title_text} - {authors[0]} ({year})")


if __name__ == "__main__":
    main()

