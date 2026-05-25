import requests
import os
# import json


token = os.getenv("API_TOKEN")

url = "https://llm.lab.sspcloud.fr/ollama/api/embed"

headers = {
    "Authorization": f"Bearer {token}",
    "Content-type": "application/json"}


def embedding(text: str):

    data = {
        "model": "bge-m3:latest",
        "input": text
        }
    response = requests.post(url, headers=headers, json=data)
    print("Status:", response.status_code)
    print("Response text:", repr(response.text[:500]))
    json_response = response.json()
    return json_response["embeddings"][0]
