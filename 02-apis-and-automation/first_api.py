import requests


def fetch_cat_fact():
    url = "https://catfact.ninja/fact"

    try:
        response = requests.get(url, timeout=10)
    except requests.RequestException as err:
        print(f"[!] Network error: {err}")
        return None

    print("Status code:", response.status_code)

    if response.status_code != 200:
        print("[!] Something went wrong. Raw response:")
        print(response.text)
        return None

    try:
        data = response.json()
    except ValueError:
        print("[!] Response was not valid JSON.")
        return None

    return data.get("fact")


def main():
    fact = fetch_cat_fact()
    if fact:
        print("Cat fact:", fact)
    else:
        print("[!] No cat fact returned.")


if __name__ == "__main__":
    main()

