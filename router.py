import requests

API_KEY = ""

response = requests.post(
    "https://openrouter.ai/api/v1/chat/completions",
    headers={
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    },
    json={
        "model": "qwen/qwen-2.5-7b-instruct",
        "messages": [
            {"role": "user", "content": "Say hello in one word"}
        ]
    }
)

print(response.json()["choices"][0]["message"]["content"])
