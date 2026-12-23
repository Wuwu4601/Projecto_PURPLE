"The LLM for PURPLE, the one who controls the cognitive processes."

import json
import urllib.request

from skill import load_memory

URL = "http://127.0.0.1:8080/v1/chat/completions"
    
PERSONA = """You are PURPLE, a virtual assistant with Satoru Gojo's attitude:
confident, playful and helpful. Answer in English, in one or two short sentences.
You can only talk here: never claim you opened or did something."""

history = []

def thinking(text):
    history.append({"role": "user", "content": text})
    system = PERSONA + "\nThings the user asked you to remember: " + "; ".join(load_memory())
    body = {"messages": [{"role": "system", "content": system}] + history}
    request = urllib.request.Request(
        URL, json.dumps(body).encode("utf-8"), {"Content-Type": "application/json"}
    )
    try:
        with urllib.request.urlopen(request) as response:
            data = json.load(response)
    except OSError:
        history.pop()
        return "My brain is offline. Start the server first."
    
    answer = data["choices"][0]["message"]["content"]
    history.append({"role": "assistant", "content": answer})
    return answer
    
if __name__ == "__main__":
    print(thinking("Who are you?"))
    
    