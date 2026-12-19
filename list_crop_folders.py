"""Scan sprite folders and create or update folder_crop_modes.json safely.

Rules:
- Scans game folders and character folders containing PNG or WEBP sprites.
- Ignores folders starting with "_" (such as _originals).
- Ignores generated sheet.png files when checking for sprites.
- Adds newly discovered character folders with an empty string "" (defaults to "keep").
- Preserves all existing entries ("half_body", "keep", or "") and never deletes missing ones.
- Sorts keys alphabetically and writes UTF-8 formatted JSON using forward slashes (/).
"""

import json
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CONFIG_FILENAME = "folder_crop_modes.json"
CONFIG_PATH = os.path.join(BASE_DIR, CONFIG_FILENAME)
SUPPORTED_EXTENSIONS = {".png", ".webp"}
SHEET_FILENAME = "sheet.png"
VALID_MODES = {"", "keep", "half_body"}


def load_existing_config(config_path):
    """Load existing folder_crop_modes.json, or return an empty dict if missing."""
    if not os.path.exists(config_path):
        return {}

    try:
        with open(config_path, "r", encoding="utf-8") as file:
            data = json.load(file)
    except json.JSONDecodeError as error:
        raise ValueError(
            f"Could not read {CONFIG_FILENAME}: invalid JSON at line {error.lineno}, "
            f"column {error.colno} ({error.msg}). Please fix the file before running this script."
        ) from error

    if not isinstance(data, dict):
        raise ValueError(
            f"Invalid {CONFIG_FILENAME}: expected a JSON object (dictionary) "
            f'like {{"Game/Character": "keep"}}, got {type(data).__name__}.'
        )

    for folder_key, mode in data.items():
        if not isinstance(folder_key, str) or not isinstance(mode, str):
            raise ValueError(
                f"Invalid entry in {CONFIG_FILENAME}: {folder_key!r}: {mode!r}. "
                "Both folder paths and crop modes must be strings."
            )
        if mode not in VALID_MODES:
            raise ValueError(
                f"Unsupported crop mode {mode!r} for folder {folder_key!r} in {CONFIG_FILENAME}. "
                'Use "half_body", "keep", or "" (empty string).'
            )

    return data


def discover_character_folders(base_dir):
    """Find all game/character folders containing supported sprite images."""
    discovered = []

    for game_folder in sorted(os.listdir(base_dir)):
        game_path = os.path.join(base_dir, game_folder)
        if not os.path.isdir(game_path) or game_folder.startswith("_"):
            continue

        for char_folder in sorted(os.listdir(game_path)):
            char_path = os.path.join(game_path, char_folder)
            if not os.path.isdir(char_path) or char_folder.startswith("_"):
                continue

            has_sprites = any(
                os.path.splitext(filename)[1].lower() in SUPPORTED_EXTENSIONS
                and filename.lower() != SHEET_FILENAME
                for filename in os.listdir(char_path)
            )

            if has_sprites:
                folder_key = f"{game_folder}/{char_folder}".replace("\\", "/")
                discovered.append(folder_key)

    return discovered


def main():
    """Update folder_crop_modes.json with any newly discovered character folders."""
    config = load_existing_config(CONFIG_PATH)
    discovered = discover_character_folders(BASE_DIR)

    added_count = 0
    for folder_key in discovered:
        if folder_key not in config:
            config[folder_key] = ""
            added_count += 1

    sorted_config = {key: config[key] for key in sorted(config.keys())}

    with open(CONFIG_PATH, "w", encoding="utf-8") as file:
        json.dump(sorted_config, file, indent=4, ensure_ascii=False)
        file.write("\n")

    print(f"Found {len(discovered)} character folders with sprites.")
    print(f"Added {added_count} new folder(s) with default empty mode (\"\").")
    print(f"Total entries in {CONFIG_FILENAME}: {len(sorted_config)}")
    print(f"Saved configuration to: {CONFIG_PATH}")


if __name__ == "__main__":
    main()