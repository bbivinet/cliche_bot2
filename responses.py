import os
import random

# Load all 100 scripts into memory once on startup
ALL_SCRIPTS = {}
for i in range(1, 101):
    path = f"scripts/{i}.txt"
    if os.path.exists(path):
        with open(path, mode="r", encoding="utf-8") as f:
            ALL_SCRIPTS[i] = [line.strip() for line in f if line.strip()]

# Build a pool of (line, script_num) pairs where the line only appears in ONE script
_line_to_scripts = {}
for script_num, lines in ALL_SCRIPTS.items():
    for line in lines:
        _line_to_scripts.setdefault(line, set()).add(script_num)

UNIQUE_SCRIPT_LINES = [
    (line, next(iter(scripts)))
    for line, scripts in _line_to_scripts.items()
    if len(scripts) == 1
]

def get_unique_script_line():
    if not UNIQUE_SCRIPT_LINES:
        return None
    return random.choice(UNIQUE_SCRIPT_LINES)


def handle_response(msg: str) -> str:
    message = msg.lower()
    args = message.split()

    if args[0] == "plot":
        return "WIP"
    if args[0] == "cliche":
        return get_random_line(args)
    if len(args) >= 2 and args[-1] == "mentality":
        character_name = " ".join(args[:-1])
        return get_character_line(character_name)

def get_random_line(msg: list) -> str:
    if len(msg) == 1:
        msg.append(str(random.randint(1, 100)))
    try:
        script_num = int(msg[1])
    except ValueError:
        return "Usage: cliche [1-100]"
    if not 1 <= script_num <= 100 or script_num not in ALL_SCRIPTS:
        return "We haven't written past 100 Sohail :("

    return random.choice(ALL_SCRIPTS[script_num])

import re

def normalize_name(text: str) -> str:
    # Convert curly apostrophes to straight apostrophes
    text = text.replace("’", "'").replace("‘", "'")
    # Remove punctuation except apostrophes and collapse extra spaces
    text = re.sub(r"[^\w\s']", "", text.lower())
    return " ".join(text.split())

def get_character_line(character: str) -> str:
    target = normalize_name(character)
    matching_lines = []

    for lines in ALL_SCRIPTS.values():
        for line in lines:
            if ":" in line:
                speaker = line.split(":", 1)[0]
                if normalize_name(speaker) == target:
                    matching_lines.append(line)

    if not matching_lines:
        return f"Couldn't find any lines for '{character}'."

    return random.choice(matching_lines)
    
def get_all_script_lines() -> list:
    all_lines = []
    for lines in ALL_SCRIPTS.values():
        all_lines.extend([line for line in lines if ":" in line])
    return all_lines


