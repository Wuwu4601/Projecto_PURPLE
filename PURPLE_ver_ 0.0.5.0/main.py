import subprocess
from audioRecognizer import listen_once
from audioSpeech import speak
from appRegistor import COMMANDS

def find_command(text):
    for name, (keywords, command) in COMMANDS.items():
        if any(keyword in text for keyword in keywords):
            return name, command
    return None, None

def main():
    goal = listen_once()
    if not goal:
        return

    print(f"You said: {goal}")

    if goal == "nada" or goal == "nothing":
        speak("Alright, no worries. I'm still the strongest anyway.")
        return

    name, command = find_command(goal)
    if command:
        speak(f"Opening {name}. Leave it to me.")
        subprocess.Popen(command)
    else:
        speak("Huh? Never heard of that command.")

if __name__ == "__main__":
    main()