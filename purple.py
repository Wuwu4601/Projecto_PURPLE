"The main file of PURPLE, the center of every file on it"

import os
import re
import subprocess

from ear import listen_once
from voice import speak, _load_model
from apps import find_command
from skill import handle_memory, handle_time
from skill import add_new_app
from brain import thinking

# Set to True so PURPLE only answers when you say "Purple"
REQUIRE_PURPLE = False

CANCEL_WORDS = {"nothing", "cancel", "never mind", "forget it"}
EXIT_WORDS = {"stop", "goodbye", "go to sleep"}
YES_WORDS = {"yes", "yeah", "yep", "sure", "correct"}



def handle(goal):
    "Return False only when PURPLE should close."

    if goal in EXIT_WORDS:
        speak("Later. Try not to miss me.")
        return False

    if goal in CANCEL_WORDS:
        speak("Alright, no worries. I'm still the strongest anyway.")
        return True

    if handle_memory(goal) or handle_time(goal):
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

    speak(thinking(goal))
    return True


def main():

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
