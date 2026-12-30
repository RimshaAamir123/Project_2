
# ollama_client.py

import requests
import json

from config import (
    MODEL_NAME,
    OLLAMA_URL,
    TEMPERATURE
)

def ask_model(system_prompt, user_prompt):

    payload = {
        "model": MODEL_NAME,

        "messages": [
            {
                "role": "system",
                "content": system_prompt
            },
            {
                "role": "user",
                "content": user_prompt
            }
        ],

        "stream": False,

        "format": "json",

        "options": {
            "temperature": TEMPERATURE
        }
    }

    try:

        response = requests.post(
            OLLAMA_URL,
            json=payload,
            timeout=120
        )

        response.raise_for_status()

        result = response.json()

        content = result["message"]["content"]

        return content

    except requests.exceptions.RequestException as e:

        raise RuntimeError(
            f"Ollama connection error: {e}"
        )

    except (KeyError, ValueError) as e:

        raise RuntimeError(
            f"Invalid Ollama response: {e}"
        )