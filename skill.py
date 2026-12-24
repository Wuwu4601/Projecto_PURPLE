"The skills of PURPLE: instant commands that don't need the LLM."

import json
import os
import re

from datetime import datetime
from voice import speak
from apps import add_command, find_command, find_executables
from ear import listen_once

YES_WORDS = {"yes", "yeah", "yep", "sure", "correct"}

MEMORY_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "memory.json")


def load_memory():
    if not os.path.exists(MEMORY_FILE):
        return []
    with open(MEMORY_FILE, encoding="utf-8") as file:
        return json.load(file)


def save_memory(facts):
    with open(MEMORY_FILE, "w", encoding="utf-8") as file:
        json.dump(facts, file, indent=2)


def handle_memory(goal):

    if re.search(r"\bwhat do you remember\b", goal):
        facts = load_memory()
        speak("You told me: " + ". ".join(facts) + "." if facts else "Nothing yet.")
        return True

    if goal == "forget that":
        save_memory(load_memory()[:-1])
        speak("Gone.")
        return True

    if "forget everything" in goal:
        save_memory([])
        speak("Done. Clean slate.")
        return True

    match = re.match(r"(?:(?:yo|hey|purple|please|can you|could you) )*"
                     r"(?:remember|save|don't forget) (?:this )?(?:that )?(.+)", goal)

    if match and len(match.group(1).split()) >= 3:
        save_memory(load_memory() + [match.group(1)])
        speak("Got it.")
        return True

    return False


def handle_time(goal):

    if re.search(r"\bwhat time\b|\bthe time\b|\btime is it\b", goal):
        now = datetime.now().strftime("%I:%M %p").lstrip("0")
        speak(f"It's {now}.")
        return True

    return False


def add_new_app():
    
    speak("Which app do you want to add?")

    app_name = listen_once(prompt=None)
    
    if not app_name:
        return

    print(f"App: {app_name}")
    
    speak("Searching your disk. This may take a moment.")

    candidates = find_executables(app_name)

    if not candidates:
        
        speak("I couldn't find that app. Even I have limits.")
        return

    for path in candidates:
        
        print(f"Candidate: {path}")
        
        speak(f"I found {os.path.basename(path)}. Is that the one?")

        answer = listen_once(prompt=None)

        if YES_WORDS & set(answer.split()):
            
            stem = os.path.splitext(os.path.basename(path))[0].lower()
            
            keywords = list({app_name, stem})
            
            add_command(app_name.title(), keywords, [path])
            
            speak(f"Done. {app_name} added.")
            return

    speak("Alright, I'm out of candidates.")
