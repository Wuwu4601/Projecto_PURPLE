"The skills of PURPLE: instant commands that don't need the LLM."

import json
import os
import re
import threading
import time

from datetime import datetime, timedelta, timezone
from voice import speak
from apps import add_command, find_command, find_executables
from ear import listen_once
from urllib.parse import urlencode
from urllib.request import urlopen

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


# ---------------- Weather (works offline with the last forecast) ----------------

HOME_CITY = ""
WEATHER_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "weather.json")
NOT_A_CITY = {"of", "in", "on", "for", "at", "owned", "usa", "the", "like", "today", "tomorrow",
              "right", "now", "please", "going", "to", "be", "will", "there", "here", "my", "city",
              "is", "it", "me", "currently", "outside", "and", "tonight"}
CLOCK = r"\b(?:at )?(\d{1,2})(?: (\d\d))? ?(a ?m|p ?m)\b"


def fetch(url, params):
    with urlopen(f"{url}?{urlencode(params)}", timeout=8) as response:
        return json.load(response)


def load_forecasts():
    if not os.path.exists(WEATHER_FILE):
        return {}
    with open(WEATHER_FILE, encoding="utf-8") as file:
        return json.load(file)


def download_forecast(city):
    "Save 7 days of hourly forecast. Raises OSError without internet."
    places = fetch("https://geocoding-api.open-meteo.com/v1/search",
                   {"name": city, "count": 1}).get("results")
    if not places:
        return None

    data = fetch("https://api.open-meteo.com/v1/forecast", {
        "latitude": places[0]["latitude"], "longitude": places[0]["longitude"],
        "hourly": "temperature_2m,precipitation_probability,weather_code",
        "forecast_days": 7, "timezone": "auto"})
    data["saved"] = datetime.now().isoformat()

    forecasts = load_forecasts()
    forecasts[city] = data
    with open(WEATHER_FILE, "w", encoding="utf-8") as file:
        json.dump(forecasts, file)
    return data


def keep_weather_fresh():
    "Refresh the home forecast every hour, so there is data when the internet drops."
    def loop():
        while True:
            try:
                download_forecast(HOME_CITY)
            except OSError:
                pass
            time.sleep(3600)

    threading.Thread(target=loop, daemon=True).start()


def sky(code):
    if code == 0:
        return "clear"
    if code <= 3:
        return "partly cloudy"
    if code <= 48:
        return "foggy"
    if code <= 67 or 80 <= code <= 82:
        return "rainy"
    if code <= 86:
        return "snowy"
    return "stormy"


def handle_weather(goal):

    if "weather" not in goal:
        return False

    after = re.sub(CLOCK, " ", goal.partition("weather")[2])
    city = " ".join(w for w in after.split() if w not in NOT_A_CITY) or HOME_CITY

    offline = False
    try:
        data = download_forecast(city)
    except OSError:
        data, offline = load_forecasts().get(city), True

    if not data:
        speak(f"I have no forecast saved for {city}." if offline else f"I couldn't find {city}.")
        return True

    # Current time in THAT city
    now = datetime.now(timezone.utc) + timedelta(seconds=data["utc_offset_seconds"])
    when = now + timedelta(days=1 if "tomorrow" in goal else 0)

    clock = re.search(CLOCK, goal)
    if clock:
        hour = int(clock.group(1)) % 12 + (12 if clock.group(3).startswith("p") else 0)
        when = when.replace(hour=hour)

    hourly = data["hourly"]
    target = when.strftime("%Y-%m-%dT%H:00")

    if target not in hourly["time"]:
        speak("My saved forecast is too old. I need internet.")
        return True

    i = hourly["time"].index(target)
    answer = (f"{city.title()}, {when.strftime('%I %p').lstrip('0')}: "
              f"{sky(hourly['weather_code'][i])}, "
              f"{round(hourly['temperature_2m'][i])} degrees Celsius, "
              f"{hourly['precipitation_probability'][i]} percent chance of rain.")

    if offline:
        saved = datetime.fromisoformat(data["saved"])
        answer += f" That's my forecast from {saved:%A at %I %p}, since we're offline."

    speak(answer)
    return True
