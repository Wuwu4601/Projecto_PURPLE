# app name: (keywords, command as a list)
COMMANDS = {
    "Zen Browser": (
        ["browser", "navegador"],
        [r"C:\Program Files\Zen Browser\Zen.exe"],
    ),
    "Spotify": (
        ["spotify"],
        [r"C:\Users\montr\AppData\Roaming\Spotify\Spotify.exe"],
    ),
    "Discord": (
        ["discord"],
        [r"C:\Users\montr\AppData\Local\Discord\Update.exe",
         "--processStart", "Discord.exe"],
    ),
    "Visual Studio Code": (
        ["vscode", "bscode", "visual studio code"],
        [r"C:\Users\montr\AppData\Local\Programs\Microsoft VS Code\Code.exe"],
    ),
}