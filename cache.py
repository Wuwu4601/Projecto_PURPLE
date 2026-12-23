"Every pre-recorded voice is generated here, and stored in the cache folder."

import os

from voice import generate
from apps import COMMANDS
from datetime import datetime
from voice import generate

frases = [
    "So, what are we doing today? Make it fun.",
        "The voice service isn't responding. Even I can't fix that.",
        "Alright, no worries. I'm still the strongest anyway.",
    "Huh? Never heard of that command.",
    "Searching your disk. This may take a moment.",
    "Which app do you want to add?",
    "Alright, I'm out of candidates.",
    "I couldn't find that app. Even I have limits.",
    "Got it. I'll remember that.",
    "Later. Try not to miss me.",
    
]

frases += [f"Leave it to me. Opening {name}." for name in COMMANDS]
frases += [f"I found {os.path.basename(path)}. Is that the one?" for _, (_, paths) in COMMANDS.items() for path in paths]
frases += [f"Done. {name} added." for name in COMMANDS]

for f in frases:
    
    print("Generating:", f)
    generate(f)
    
    
for hour in range(24):
    for minute in range(60):
        now = datetime(2000, 1, 1, hour, minute).strftime("%I:%M %p").lstrip("0")
        generate(f"It's {now}.")
    print(f"Listas: {hour + 1}/24 horas")