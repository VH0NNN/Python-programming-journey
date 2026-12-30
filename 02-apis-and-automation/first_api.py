import requests

url = "https://catfact.ninja/fact"

try:
    response = requests.get(url, timeout=10)
except requests.RequestException as err:
    print(f"[!] Network error: {err}")
    raise SystemExit(1)

print("Status code:", response.status_code)

if response.status_code == 200:
    data = response.json()
    print("Cat fact:", data["fact"])
else:
    print("Something went wrong. Raw response:")
    print(response.text)
