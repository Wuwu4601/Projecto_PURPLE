from audioSpeech import generate
from appRegistor import COMMANDS

frases = [
    "So, what are we doing today? Make it fun.",
    "Hm? I couldn't understand that. Say it again, will ya?",
    "The voice service isn't responding. Even I can't fix that.",
    "I didn't hear a thing. Don't be shy.",
    "Alright, no worries. I'm still the strongest anyway.",
    "Huh? Never heard of that command.",
]

frases += [f"Opening {name}. Leave it to me." for name in COMMANDS]

for f in frases:
    print("Generating:", f)
    generate(f)