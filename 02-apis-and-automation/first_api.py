import requests

url = "https://catfact.ninja/fact"
response = requests.get(url)

print("Status code:", response.status_code)

if response.status_code == 200:
    data = response.json()
    print("Cat fact:", data["fact"])
else:
    print("Something went wrong. Raw response:")
    print(response.text)