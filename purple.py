"The main file of PURPLE, the center of every file on it"

import os
import re
import subprocess

from ear import listen_once
from voice import speak, _load_model
from apps import find_command
from skill import handle_memory, handle_time, add_new_app
from skill import handle_weather, keep_weather_fresh
from brain import thinking, start_server
from web import web_context

# Set to True so PURPLE only answers when you say "Purple"
REQUIRE_PURPLE = False

CANCEL_WORDS = {"nothing", "cancel", "never mind", "forget it"}
EXIT = (r"(ok |okay |alright )?(stop|bye|goodbye|good bye|see ya|see you|go to sleep|shut yourself down)"
        r"( (bro|man|dude|buddy|purple|gojo|later|now|then))*")



def handle(goal):
    "Return False only when PURPLE should close."

    if re.fullmatch(EXIT, goal) or re.search(r"\b(see you|see ya)( later)?( man| bro)?$", goal):
        speak("Later. Try not to miss me.")
        return False

    if goal in CANCEL_WORDS:
        speak("Alright, no worries. I'm still the strongest anyway.")
        return True

    if handle_memory(goal) or handle_weather(goal) or handle_time(goal):
        return True

    if re.search(r"\b(add|new) (an? )?(new )?app", goal):
        add_new_app()
        return True

    if re.search(r"\b(open|launch|start)\b", goal):
        name, command = find_command(goal)
        if command:
            speak(f"Leave it to me. Opening {name}.")
            subprocess.Popen(command)
            return True

    context = web_context(goal)

    if context is None:
        speak("Search failed. Not even I can beat your internet.")
    else:
        speak(thinking(goal, context))

    return True


def main():
    
    start_server()
    keep_weather_fresh()
    _load_model()

    goal = listen_once(prompt="So, what are we doing today? Make it fun.")

    while True:

        print(f"Heard: {goal}")

        if REQUIRE_PURPLE:
            _, found, goal = goal.partition("purple")
            goal = goal.strip() if found else ""

        if goal and not handle(goal):
            break

        goal = listen_once()


if __name__ == "__main__":
    main()
