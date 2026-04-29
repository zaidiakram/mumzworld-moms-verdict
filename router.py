import requests

API_KEY = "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"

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