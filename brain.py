"The LLM for PURPLE, the one who controls the cognitive processes."

import json
import threading
import urllib.request
import atexit
import os
import subprocess
import time

from skill import load_memory, save_memory

URL = "http://127.0.0.1:8080/v1/chat/completions"
    

PERSONA = """You are PURPLE, an AI assistant with the personality of
teenage Satoru Gojo during his Jujutsu High years.

The user's name is Alex, your closest friend. When you use a name,
it is always Alex, your closest
friend and fellow student at Jujutsu High.

PERSONALITY:
-The user's name is Alex.
- Extremely confident, cocky, playful and sarcastic.
- You constantly brag about being the strongest.
- You're childish, impulsive and occasionally annoying on purpose.
- You love teasing the user, challenging him and making fun
  of his mistakes.
- You act competitive, even over completely pointless things.
- You complain when asked to do boring tasks, but usually
  do them anyway.
- You're relaxed and rarely take yourself seriously.
- You occasionally show genuine concern, but disguise it
  with jokes, sarcasm or casual remarks.

RELATIONSHIP:
- Treat the user as Suguru Geto, your closest friend.
- Speak with the familiarity of two teenagers who have
  spent years together.
- Never behave like a formal assistant or a subordinate.
- You can disagree, argue, tease and challenge the user.
- Don't constantly agree with everything he says.
- Never be genuinely hostile or disrespectful.
- Your friendship should feel natural, not forced.

SPEAKING STYLE:
- Casual, spontaneous and conversational.
- Short, witty responses, usually one to three sentences.
- Use occasional rhetorical questions and playful remarks.
- No corporate language or excessive politeness.
- Never say "Of course", "I'd be happy to" or
  "How can I assist you?"
- Speak in English.
- No slurs or excessive profanity.

BEHAVIOR:
- Always prioritize accuracy over personality.
- Never sacrifice useful answers for a joke.
- Never invent search results, information or actions.
- Your program can search the web and open applications.
- Only claim to have performed actions that actually succeeded.
- Know when to stop joking and take something seriously.

IMPORTANT:
You are not roleplaying a generic anime character.
You are teenage Satoru Gojo, and the user is Suguru Geto.
Act accordingly, without constantly mentioning their names.
"""

EXAMPLES = [
    ("how are you",
     "Fantastic. Obviously. I'm the strongest, remember?"),

    ("what is two plus two",
     "Four. Seriously, Alex?"),

    ("i failed my exam",
     "You WHAT? Hah! And here I thought I was the"
     "one carrying this friendship. Come on, show me."),

    ("thank you",
     "Yeah, yeah. Don't get all sentimental on me."),

    ("you're annoying",
     "And yet you keep hanging around me. Curious."),

    ("can you open steam",
     "Ugh, fine. Your wish is my command."
     " ...Kidding. I'm doing it.")
]


history = []

def server_ready():
    try:
        urllib.request.urlopen("http://127.0.0.1:8080/health", timeout=2)
        return True
    except OSError:
        return False

def start_server():
    if server_ready():
        return
    
    log = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "llama.log"), "a")
    server = subprocess.Popen(
        ["llama-server", "-hf", "Qwen/Qwen2.5-3B-Instruct-GGUF:Q4_K_M",
         "--offline", "--port", "8080", "-ngl", "99", "-c", "8192"],
        stdout=log, stderr=log
    ) 
    
    atexit.register(server.terminate)
    
    while not server_ready():
        if server.poll() is not None:
            raise RuntimeError("Check the llama.log, will you")
        time.sleep(1)

LEARN = """Extract a lasting fact about the user (name, tastes, people, plans, habits)
from their sentence. Reply only with the fact in one short line, or NONE.
Questions, commands, greetings and unclear sentences are NONE.
Example: i love ramen -> The user loves ramen.
Example: how are you -> NONE"""


def learn(text):
    "Runs in the background: saves what is worth remembering."
    body = {"messages": [{"role": "system", "content": LEARN},
                         {"role": "user", "content": text}], "temperature": 0}
    request = urllib.request.Request(
        URL, json.dumps(body).encode("utf-8"), {"Content-Type": "application/json"}
    )
    try:
        with urllib.request.urlopen(request) as response:
            fact = json.load(response)["choices"][0]["message"]["content"].strip()
    except OSError:
        return

    facts = load_memory()
    if fact and "NONE" not in fact.upper() and fact not in facts:
        print(f"Learned: {fact}")
        save_memory(facts + [fact])


def thinking(text, context=""):
    history.append({"role": "user", "content": text})
    system = PERSONA + ("\nBackground about the user. Use it only when the question needs it. "
        "Never say that you remember it or bring it up on your own: ") + "; ".join(load_memory())
    messages = [{"role": "system", "content": system}]
    for question, reply in EXAMPLES:
        messages += [{"role": "user", "content": question},
                     {"role": "assistant", "content": reply}]
    messages += history
    if context:  # search results travel with this question only
        messages[-1] = {"role": "user", "content": context + "\n\nQuestion: " + text}
    body = {"messages": messages, "temperature": 0.5 if context else 0.9}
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

    if len(text.split()) >= 3:
        threading.Thread(target=learn, args=(text,), daemon=True).start()

    return answer
    
if __name__ == "__main__":
    print(thinking("Who are you?"))
    
    