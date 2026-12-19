"""Generate character sprite sheets and YAGPDB blocks safely.

Original sprite files are never intentionally cropped by this script.
Cropping is configured per character folder in folder_crop_modes.json,
not guessed from image dimensions or aspect ratio.

Folder modes in folder_crop_modes.json:
- "half_body": crop each sprite to its upper half for the contact sheet.
- "keep": preserve the complete image without cropping.
- "": empty string means default mode ("keep").

Folders not listed in folder_crop_modes.json also default to "keep".
"""

import json
import math
import os
import re
import shutil

from PIL import Image, ImageDraw, ImageFont

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = SCRIPT_DIR
COLS = 5
THUMB_SIZE = (250, 250)
PADDING = 15

CONFIG_FILENAME = "folder_crop_modes.json"
CONFIG_PATH = os.path.join(BASE_DIR, CONFIG_FILENAME)
DEFAULT_CROP_MODE = "keep"
VALID_CROP_MODES = {"", "keep", "half_body"}

# Used only for folders configured as "half_body".
CROP_RATIO = 0.50
HORIZONTAL_PADDING = 0.025
TOP_PADDING = 0.01

SUPPORTED_EXTENSIONS = {".png", ".webp"}
SHEET_FILENAME = "sheet.png"
ORIGINALS_DIR = "_originals"
# WARNING: When True, if a sprite backup exists in _originals/, the script will
# copy it back over the working sprite file with the same name. If you replace
# a sprite with a newer image of the same filename, this will overwrite your
# newer sprite with the older backup. Set to False if you update sprites often.
RESTORE_FROM_ORIGINALS = False

SHINRI_GAME_FOLDER = "dr_shinri"

# Known character first-name -> full display name mappings for dr_shinri folders.
SHINRI_CHARACTER_NAMES = {
    "angie": "Angie Yonaga",
    "chiaki": "Chiaki Nanami",
    "fuyuhiko": "Fuyuhiko Kuzuryu",
    "himiko": "Himiko Yumeno",
    "hiyoko": "Hiyoko Saionji",
    "ibuki": "Ibuki Mioda",
    "imposter": "Ultimate Imposter",
    "k1b0": "K1-B0",
    "kaede": "Kaede Akamatsu",
    "kaito": "Kaito Momota",
    "kazuichi": "Kazuichi Soda",
    "kokichi": "Kokichi Oma",
    "korekiyo": "Korekiyo Shinguji",
    "mahiru": "Mahiru Koizumi",
    "maki": "Maki Harukawa",
    "makoto": "Makoto Naegi",
    "mikan": "Mikan Tsumiki",
    "miu": "Miu Iruma",
    "mondo": "Mondo Owada",
    "mukuro": "Junko Enoshima",
    "nagito": "Nagito Komaeda",
    "peko": "Peko Pekoyama",
    "rantaro": "Rantaro Amami",
    "shuichi": "Shuichi Saihara",
    "sonia": "Sonia Nevermind",
    "tenko": "Tenko Chabashira",
    "teruteru": "Teruteru Hanamura",
}

# Explicit overrides for multi-word skins or special entries.
SHINRI_OVERRIDES = {
    "junko_mukuro": "Junko Enoshima: *Mukuro*",
    "jester_hysteria_kokichi": "Kokichi Oma: *Jester of Hysteria*",
    "jester_silence_kokichi": "Kokichi Oma: *Jester of Silence*",
    "red_baron_imposter": "Ultimate Imposter: *Red Baron*",
}


def load_folder_crop_modes(config_path=CONFIG_PATH):
    """Load and validate folder crop settings from folder_crop_modes.json."""
    if not os.path.exists(config_path):
        print(
            f"Note: {CONFIG_FILENAME} not found. Defaulting all folders to "
            f'"{DEFAULT_CROP_MODE}". Run list_crop_folders.py to create it.'
        )
        return {}

    try:
        with open(config_path, "r", encoding="utf-8") as file:
            data = json.load(file)
    except json.JSONDecodeError as error:
        raise ValueError(
            f"Error reading {CONFIG_FILENAME}: malformed JSON at line {error.lineno}, "
            f"column {error.colno} ({error.msg}). "
            "Check for missing quotes, commas, or braces."
        ) from error

    if not isinstance(data, dict):
        raise ValueError(
            f"Error in {CONFIG_FILENAME}: expected a JSON object (dictionary) "
            f'like {{"Game/Character": "half_body"}}, got {type(data).__name__}.'
        )

    validated = {}
    for folder_key, mode in data.items():
        if not isinstance(folder_key, str) or not isinstance(mode, str):
            raise ValueError(
                f"Invalid entry in {CONFIG_FILENAME}: {folder_key!r}: {mode!r}. "
                "Both folder paths and crop modes must be strings."
            )
        if mode not in VALID_CROP_MODES:
            raise ValueError(
                f"Invalid crop mode {mode!r} for {folder_key!r} in {CONFIG_FILENAME}. "
                'Use "half_body", "keep", or "" (empty string).'
            )
        normalized_key = folder_key.replace("\\", "/")
        validated[normalized_key] = DEFAULT_CROP_MODE if mode == "" else mode

    return validated


def get_sprite_num(sprite_filename):
    """Extract the sprite number from a filename, or return zero."""
    match = re.search(r"(\d+)", sprite_filename)
    return int(match.group(1)) if match else 0


def get_alpha_bbox(img):
    """Return bounds of non-transparent pixels."""
    return img.getchannel("A").getbbox()


def crop_for_sheet(img, crop_mode):
    """Apply the selected folder crop mode without changing the source image."""
    if crop_mode == "keep":
        return img.copy()

    if crop_mode != "half_body":
        raise ValueError(
            f"Unknown crop mode {crop_mode!r}. "
            "Use 'keep' or 'half_body'."
        )

    if not 0 < CROP_RATIO <= 1:
        raise ValueError("CROP_RATIO must be greater than 0 and at most 1.")

    bbox = get_alpha_bbox(img)
    if bbox is None:
        return img.copy()

    left, top, right, bottom = bbox
    visible_width = right - left
    visible_height = bottom - top
    if visible_width <= 0 or visible_height <= 0:
        return img.copy()

    pad_x = round(visible_width * HORIZONTAL_PADDING)
    pad_top = round(visible_height * TOP_PADDING)
    crop_left = max(0, left - pad_x)
    crop_right = min(img.width, right + pad_x)
    crop_top = max(0, top - pad_top)

    # Crop from the top of the visible character, not from the canvas midpoint.
    crop_bottom = min(
        img.height,
        max(crop_top + 1, top + round(visible_height * CROP_RATIO)),
    )
    return img.crop((crop_left, crop_top, crop_right, crop_bottom))


def get_folder_crop_mode(game_folder, char_folder, crop_modes):
    """Return the configured crop mode for this character folder."""
    folder_key = f"{game_folder}/{char_folder}".replace("\\", "/")
    mode = crop_modes.get(folder_key, DEFAULT_CROP_MODE)
    if mode == "":
        return DEFAULT_CROP_MODE
    return mode


def load_font():
    """Load the preferred font or fall back to Pillow's default."""
    try:
        return ImageFont.truetype("arial.ttf", 32)
    except OSError:
        return ImageFont.load_default()


def get_sprite_files(folder_path):
    """Get supported sprite image names in sprite-number order."""
    files = [
        name for name in os.listdir(folder_path)
        if os.path.splitext(name)[1].lower() in SUPPORTED_EXTENSIONS
        and name.lower() != SHEET_FILENAME
    ]
    return sorted(files, key=get_sprite_num)


def get_thumbnail(folder_path, sprite_filename, crop_mode):
    """Load a sprite, apply its folder's crop mode, and return its thumbnail."""
    image_path = os.path.join(folder_path, sprite_filename)
    backup_path = os.path.join(folder_path, ORIGINALS_DIR, sprite_filename)

    # Restore from the backup only when RESTORE_FROM_ORIGINALS is True;
    # otherwise read the current working sprite.
    if RESTORE_FROM_ORIGINALS and os.path.isfile(backup_path):
        shutil.copy2(backup_path, image_path)
        source_path = backup_path
    else:
        source_path = image_path

    with Image.open(source_path) as raw_img:
        source = raw_img.convert("RGBA")
        cropped = crop_for_sheet(source, crop_mode)

    thumbnail = cropped.copy()
    thumbnail.thumbnail(THUMB_SIZE, Image.Resampling.LANCZOS)
    return thumbnail


def get_grid_position(idx):
    """Calculate the top-left position for a sprite's grid cell."""
    column = idx % COLS
    row = idx // COLS
    x_pos = PADDING + column * (THUMB_SIZE[0] + PADDING)
    y_pos = PADDING + row * (THUMB_SIZE[1] + PADDING)
    return x_pos, y_pos


def add_sprite(sheet, draw, idx, sprite_filename, context):
    """Place one thumbnail in the contact sheet."""
    folder_path, font, crop_mode = context
    thumbnail = get_thumbnail(folder_path, sprite_filename, crop_mode)
    x_pos, y_pos = get_grid_position(idx)

    offset_x = x_pos + (THUMB_SIZE[0] - thumbnail.width) // 2
    offset_y = y_pos + (THUMB_SIZE[1] - thumbnail.height) // 2
    sheet.paste(thumbnail, (offset_x, offset_y), thumbnail)

    draw.rectangle(
        [x_pos, y_pos, x_pos + 55, y_pos + 40],
        fill=(0, 0, 0, 200),
    )
    draw.text(
        (x_pos + 8, y_pos + 3),
        str(get_sprite_num(sprite_filename)),
        fill=(255, 255, 255, 255),
        font=font,
    )


def create_originals_backup(folder_path, sprite_files):
    """Preserve first-seen source sprites and the previous sheet, if present."""
    originals_path = os.path.join(folder_path, ORIGINALS_DIR)
    os.makedirs(originals_path, exist_ok=True)

    for filename in sprite_files:
        source_path = os.path.join(folder_path, filename)
        backup_path = os.path.join(originals_path, filename)
        if os.path.isfile(source_path) and not os.path.exists(backup_path):
            shutil.copy2(source_path, backup_path)

    current_sheet = os.path.join(folder_path, SHEET_FILENAME)
    previous_sheet = os.path.join(originals_path, SHEET_FILENAME)
    if os.path.isfile(current_sheet) and not os.path.exists(previous_sheet):
        shutil.copy2(current_sheet, previous_sheet)


def build_sprite_sheet(folder_path, sprite_files, font, crop_mode):
    """Build and save a contact sheet without cropping source sprite files."""
    rows = math.ceil(len(sprite_files) / COLS)
    sheet_width = COLS * (THUMB_SIZE[0] + PADDING) + PADDING
    sheet_height = rows * (THUMB_SIZE[1] + PADDING) + PADDING
    sheet = Image.new("RGBA", (sheet_width, sheet_height), (43, 45, 49, 255))
    draw = ImageDraw.Draw(sheet)

    for idx, sprite_filename in enumerate(sprite_files):
        add_sprite(
            sheet,
            draw,
            idx,
            sprite_filename,
            (folder_path, font, crop_mode),
        )

    sheet.save(os.path.join(folder_path, SHEET_FILENAME))


def format_yagpdb_line(game_folder, char_folder, sprite_count):
    """Format a ready-to-paste YAGPDB dropdown option line."""
    display_name = char_folder.replace("_", " ").title()
    repo_path = f"{game_folder}/{char_folder}"
    value = (
        f'(joinStr "|" (cslice "{repo_path}" '
        f'"{sprite_count}" $replyID))'
    )
    return f'    (sdict "label" "{display_name}" "value" {value})'


def format_shinri_custom_name(folder_name):
    """Format a dr_shinri folder as 'First Last: *Skin*' for YAGPDB."""
    if folder_name in SHINRI_OVERRIDES:
        return SHINRI_OVERRIDES[folder_name]

    parts = folder_name.split("_")
    first_name = parts[-1].lower()
    skin_parts = parts[:-1]

    full_name = SHINRI_CHARACTER_NAMES.get(
        first_name, first_name.replace("-", " ").title()
    )
    if not skin_parts:
        return full_name

    skin_label = " ".join(skin_parts).title()
    return f"{full_name}: *{skin_label}*"


def print_shinri_custom_names(base_dir=BASE_DIR):
    """Print a copy-pasteable YAGPDB $customNames sdict for dr_shinri."""
    shinri_path = os.path.join(base_dir, SHINRI_GAME_FOLDER)
    if not os.path.isdir(shinri_path):
        return

    folders = [
        name for name in sorted(os.listdir(shinri_path))
        if os.path.isdir(os.path.join(shinri_path, name))
        and not name.startswith("_")
    ]
    if not folders:
        return

    print(f"\n--- COPY-PASTE FOR YAGPDB (#74 \\Arpsend- {SHINRI_GAME_FOLDER}) ---")
    print("{{ $customNames := sdict")
    if "junko_mukuro" not in folders:
        print(f'  "junko_mukuro" "{SHINRI_OVERRIDES["junko_mukuro"]}"')
    for folder in folders:
        label = format_shinri_custom_name(folder)
        print(f'  "{folder}" "{label}"')
    print("}}")


def process_character_folder(game_folder, char_path, char_folder, font, crop_modes):
    """Process one character folder and return its YAGPDB option line."""
    sprite_files = get_sprite_files(char_path)
    if not sprite_files:
        return None

    crop_mode = get_folder_crop_mode(game_folder, char_folder, crop_modes)
    if crop_mode not in {"keep", "half_body"}:
        raise ValueError(
            f"Invalid crop mode {crop_mode!r} for "
            f"{game_folder}/{char_folder}. Use 'keep' or 'half_body'."
        )

    create_originals_backup(char_path, sprite_files)
    build_sprite_sheet(char_path, sprite_files, font, crop_mode)
    print(
        f"Rebuilt {game_folder}/{char_folder}: "
        f"{len(sprite_files)} sprites (crop mode: {crop_mode}; "
        "source files unchanged)"
    )
    return format_yagpdb_line(game_folder, char_folder, len(sprite_files))


def process_game_folder(game_path, game_folder, font, crop_modes):
    """Process all character folders inside a game directory."""
    lines = []
    for char_folder in sorted(os.listdir(game_path)):
        char_path = os.path.join(game_path, char_folder)
        if os.path.isdir(char_path) and not char_folder.startswith("_"):
            line = process_character_folder(
                game_folder, char_path, char_folder, font, crop_modes
            )
            if line:
                lines.append(line)
    return lines


def main():
    """Create contact sheets and print grouped YAGPDB dropdown blocks."""
    crop_modes = load_folder_crop_modes(CONFIG_PATH)
    font = load_font()
    grouped_lines = {}

    for game_folder in sorted(os.listdir(BASE_DIR)):
        game_path = os.path.join(BASE_DIR, game_folder)
        if os.path.isdir(game_path) and not game_folder.startswith("_"):
            lines = process_game_folder(game_path, game_folder, font, crop_modes)
            if lines:
                grouped_lines[game_folder] = lines

    print("\n--- COPY-PASTE FOR YAGPDB (#71 \\Arpgame-) ---")
    for idx, (game_folder, lines) in enumerate(grouped_lines.items()):
        prefix = "{{ if" if idx == 0 else "{{ else if"
        print(f'{prefix} eq $game "{game_folder}" }}}}')
        print("  {{ $opts = cslice")
        for line in lines:
            print(line)
        print("  }}")
    if grouped_lines:
        print("{{ end }}")

    print_shinri_custom_names(BASE_DIR)


if __name__ == "__main__":
    main()
