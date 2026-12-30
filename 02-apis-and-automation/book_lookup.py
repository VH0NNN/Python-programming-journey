import requests

title = input("Enter a book title to look up: ").strip()
if not title:
    print("[!] Book title cannot be empty.")
    raise SystemExit(1)

url = "https://openlibrary.org/search.json"
params = {
    "q": title,
    "limit": 3,
    "fields": "title,author_name,first_publish_year",
}

print(f"Searching Open Library for '{title}'...")
try:
    response = requests.get(url, params=params, timeout=15)
except requests.RequestException as err:
    print(f"[!] Network error: {err}")
    raise SystemExit(1)

if response.status_code == 200:
    data = response.json()
    docs = data.get("docs", [])

    if docs:
        for i, book in enumerate(docs, start=1):
            title_text = book.get("title", "Unknown")
            authors = book.get("author_name", ["Unknown"])
            year = book.get("first_publish_year", "Unknown")
            print(f"{i}. {title_text} — {authors[0]} ({year})")
    else:
        print("No book found.")
else:
    print("Request failed with status code:", response.status_code)
