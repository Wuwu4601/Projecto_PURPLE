"The file where the apps are registered, and where the search for executables is done."

import json
import os
import re
import string
import time

# ---------------------------------------------------------------
#  REGISTRO DE APPS
# ---------------------------------------------------------------

_DEFAULTS = {
    "Spotify": (
        ["spotify"],
        [r"C:\Users\montr\AppData\Roaming\Spotify\Spotify.exe"],
    ),
    "Discord": (
        ["discord"],
        [r"C:\Users\montr\AppData\Local\Discord\Update.exe",
         "--processStart", "Discord.exe"],
    ),
}

_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "appList.json")


def _read_saved():
    if not os.path.exists(_FILE):
        return {}
    try:
        with open(_FILE, encoding="utf-8") as f:
            return json.load(f)
    except json.JSONDecodeError:
        return {}


COMMANDS = {
    **_DEFAULTS,
    **{n: (v["keywords"], v["command"]) for n, v in _read_saved().items()},
}


def add_command(name, keywords, command):
    COMMANDS[name] = (keywords, command)
    saved = _read_saved()
    saved[name] = {"keywords": keywords, "command": command}
    with open(_FILE, "w", encoding="utf-8") as f:
        json.dump(saved, f, indent=2, ensure_ascii=False)


def find_command(text):
    for name, (keywords, command) in COMMANDS.items():
        if any(keyword in text for keyword in keywords):
            return name, command
    return None, None


# ---------------------------------------------------------------
#  BUSCADOR DE EJECUTABLES
# ---------------------------------------------------------------

SKIP_DIRS = {
    "windows", "$recycle.bin", "system volume information", "winsxs",
    "node_modules", ".git", "__pycache__", "programdata\\microsoft",
}
BAD_WORDS = ("unins", "uninstall", "setup", "install", "update",
             "crash", "helper", "report", "redist", "elevate")


def _norm(text):
    return re.sub(r"[^a-z0-9]", "", text.lower())


def _priority_roots():
    keys = ("ProgramFiles", "ProgramFiles(x86)", "LOCALAPPDATA", "APPDATA")
    roots = [os.environ[k] for k in keys if os.environ.get(k)]
    return [r for r in roots if os.path.isdir(r)]


def _all_drives():
    return [f"{d}:\\" for d in string.ascii_uppercase if os.path.exists(f"{d}:\\")]


def _scan(root, query, found, deadline):
    for dirpath, dirnames, filenames in os.walk(root):
        if time.time() > deadline:
            return
        dirnames[:] = [d for d in dirnames if d.lower() not in SKIP_DIRS]
        parts = dirpath.replace("/", "\\").split("\\")
        folders = _norm("".join(parts[-2:]))

        for f in filenames:
            if not f.lower().endswith(".exe"):
                continue
            stem = _norm(f[:-4])
            if any(bad in stem for bad in BAD_WORDS):
                continue

            if stem == query:
                score = 0
            elif query in stem:
                score = 1
            elif query in folders:
                score = 2
            else:
                continue
            found.append((score, os.path.join(dirpath, f)))


def find_executables(app_name, max_seconds=60, limit=5):
    query = _norm(app_name)
    if not query:
        return []

    found = []
    deadline = time.time() + max_seconds
    for root in _priority_roots():
        _scan(root, query, found, deadline)

    if not found:
        deadline = time.time() + max_seconds
        for root in _all_drives():
            _scan(root, query, found, deadline)

    found.sort(key=lambda item: (item[0], len(item[1])))

    unique = []
    for _, path in found:
        if path not in unique:
            unique.append(path)
    return unique[:limit]
