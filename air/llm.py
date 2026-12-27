"""Connexion au LLM : Ollama (local, gratuit) ou toute API compatible OpenAI."""
import os

import requests


def generer(systeme, utilisateur):
    fournisseur = os.getenv("LLM_PROVIDER", "ollama")
    messages = [{"role": "system", "content": systeme}, {"role": "user", "content": utilisateur}]
    if fournisseur == "ollama":
        url = os.getenv("OLLAMA_URL", "http://localhost:11434") + "/api/chat"
        corps = {"model": os.getenv("LLM_MODEL", "llama3.2"), "messages": messages,
                 "stream": False, "options": {"temperature": 0, "num_ctx": 8192}}
        r = requests.post(url, json=corps, timeout=600)
        r.raise_for_status()
        return r.json()["message"]["content"]
    if fournisseur == "openai":
        url = os.environ["LLM_BASE_URL"].rstrip("/") + "/chat/completions"
        corps = {"model": os.environ["LLM_MODEL"], "messages": messages, "temperature": 0}
        r = requests.post(url, json=corps, timeout=120,
                          headers={"Authorization": f"Bearer {os.environ['LLM_API_KEY']}"})
        r.raise_for_status()
        return r.json()["choices"][0]["message"]["content"]
    raise ValueError(f"LLM_PROVIDER inconnu : {fournisseur}")
