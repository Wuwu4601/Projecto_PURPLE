import speech_recognition as sr
import pyttsx3
import os

engine = pyttsx3.init()
voice = engine.getProperty('voices')

engine.setProperty('voice', voice[1].id)
engine.runAndWait()
print("Processing...")

engine.say("Welcome Mr. Wu")

print("")
print("==            ==  =====  ==     =====  =====  ===  ===  =====      ")
print("  ==   ==   ==    ====   ==     ==     =   =  == == ==  ====       ")
print("    ==    ==      =====  =====  =====  =====  ==    ==  =====      ")
print("")
print("         ===  ===     ======      ==          ==  ==    ==         ")
print("         == == ==     == ==         ==  ==  ==    ==    ==         ")
print("         ==    ==  =  ==  ==          ==  ==        ====           ")
print("")  


recognizer = sr.Recognizer()

while True:
    with sr.Microphone() as microphone:
        pyttsx3.speak("What do you wanna do today?")
        print("What do you wanna do today?")
        audio = recognizer.listen(microphone)

    try:
        g = recognizer.recognize_google(audio, language="es-ES")
        pyttsx3.speak(f"Did you say... {g}")
        print("Did you say...", g)
    except sr.UnknownValueError:
        pyttsx3.speak("I didn't understand.")
        print("I didn't understand.")
        g = ""
    
    if g.lower() == "nada":
        pyttsx3.speak("OK")
        print("OK")
        break
    
    elif ("browser" in g.lower()) or ("abre browser" in g.lower()) or ("abre el navegador" in g.lower()):
        print("Openning... Zen")
        pyttsx3.speak("Openning... Zen")
        os.system(r'"C:\Program Files\Zen Browser\Zen.exe"')
    
    elif ("spotify" in g.lower()) or ("abre spotify" in g.lower()):
        print("Openning... Spotify")
        pyttsx3.speak("Openning... Spotify")
        os.system(r'"C:\Users\montr\AppData\Roaming\Spotify\Spotify.exe"')
    
    elif ("discord" in g.lower()) or ("abre discord" in g.lower()):
        print("Openning... Discord")
        pyttsx3.speak("Openning... Discord")
        os.system(r'"C:\Users\montr\AppData\Local\Discord\app-1.0.9256\Discord.exe"')
    
    elif ("vscode" in g.lower()) or ("abre vscode" in g.lower()) or ("bscode" in g.lower()) or("abre bscode" in g.lower()) or ("abre visual studio code" in g.lower()):
       print("Openning... Visual Studio Code")
       pyttsx3.speak("Openning... Visual Studio Code")
       os.system(r'"C:\Users\montr\AppData\Local\Programs\Microsoft VS Code\Code.exe"')
       
    
breakpoint