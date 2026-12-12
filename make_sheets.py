"""Generate character sprite sheets, cropped half-body PNGs, and YAGPDB blocks."""

import math
import os
import re

from PIL import Image, ImageDraw, ImageFont

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = SCRIPT_DIR
COLS = 5
THUMB_SIZE = (250, 250)
PADDING = 15

# 0.50 keeps the top 50% of the character's body (head down to waist/belt)
CROP_RATIO = 0.50
OVERWRITE_SPRITES = True  # Saves cropped half-body back to ct_sprite_X.png


def get_sprite_num(sprite_filename):
    """Extract the sprite number from a filename, or return zero."""
    match = re.search(r'(\d+)', sprite_filename)
    return int(match.group(1)) if match else 0


def crop_halfbody(img, ratio=0.50):
    """Trim transparent padding and crop the top portion of a sprite."""
    bbox = img.getbbox()
    if bbox:
        img = img.crop(bbox)

    width, height = img.size
    new_height = int(height * ratio)
    return img.crop((0, 0, width, new_height))


def load_font():
    """Load the preferred font or fall back to Pillow's default."""
    try:
        return ImageFont.truetype("arial.ttf", 32)
    except OSError:
        return ImageFont.load_default()


def get_sprite_files(folder_path):
    """Get sprite PNG names from a character folder in sprite-number order."""
    sprite_files = [
        name for name in os.listdir(folder_path)
        if name.lower().endswith(".png") and name != "sheet.png"
    ]
    sprite_files.sort(key=get_sprite_num)
    return sprite_files


def get_thumbnail(folder_path, sprite_filename):
    """Load and crop one sprite, returning a thumbnail sized for the sheet."""
    image_path = os.path.join(folder_path, sprite_filename)
    with Image.open(image_path) as raw_img:
        image = crop_halfbody(raw_img.convert("RGBA"), CROP_RATIO)

    if OVERWRITE_SPRITES:
        image.save(image_path)

    thumbnail = image.copy()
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
    """Crop, optionally overwrite, and place one sprite in the sheet."""
    folder_path, font = context
    thumbnail = get_thumbnail(folder_path, sprite_filename)
    x_pos, y_pos = get_grid_position(idx)

    offset_x = x_pos + (THUMB_SIZE[0] - thumbnail.width) // 2
    offset_y = y_pos + (THUMB_SIZE[1] - thumbnail.height) // 2
    sheet.paste(thumbnail, (offset_x, offset_y), thumbnail)

    draw.rectangle([x_pos, y_pos, x_pos + 55, y_pos + 40], fill=(0, 0, 0, 200))
    label = str(get_sprite_num(sprite_filename))
    draw.text((x_pos + 8, y_pos + 3), label, fill=(255, 255, 255, 255), font=font)


def build_sprite_sheet(folder_path, sprite_files, font):
    """Build and save a contact sheet for the supplied sprite files."""
    rows = math.ceil(len(sprite_files) / COLS)
    sheet_width = COLS * (THUMB_SIZE[0] + PADDING) + PADDING
    sheet_height = rows * (THUMB_SIZE[1] + PADDING) + PADDING
    sheet = Image.new("RGBA", (sheet_width, sheet_height), (43, 45, 49, 255))
    draw = ImageDraw.Draw(sheet)

    for idx, sprite_filename in enumerate(sprite_files):
        add_sprite(sheet, draw, idx, sprite_filename, (folder_path, font))

    sheet.save(os.path.join(folder_path, "sheet.png"))


def format_yagpdb_line(game_folder, char_folder, sprite_count):
    """Format a ready-to-paste YAGPDB dropdown option line with game/char path."""
    display_name = char_folder.replace("_", " ").title()
    repo_path = f"{game_folder}/{char_folder}"
    value = (
        f'(joinStr "|" (cslice "{repo_path}" '
        f'"{display_name}" "{sprite_count}" $replyID))'
    )
    return f'    (sdict "label" "{display_name}" "value" {value})'


def process_character_folder(game_folder, char_path, char_folder, font):
    """Process one character folder and return its YAGPDB option line."""
    sprite_files = get_sprite_files(char_path)
    if not sprite_files:
        return None

    label = f"{game_folder}/{char_folder}"
    if os.path.exists(os.path.join(char_path, "sheet.png")):
        print(f"Skipping {label}: already processed ({len(sprite_files)} sprites)")
    else:
        build_sprite_sheet(char_path, sprite_files, font)
        print(f"Processed {label}: cropped & built sheet ({len(sprite_files)} sprites)")

    return format_yagpdb_line(game_folder, char_folder, len(sprite_files))


def process_game_folder(game_path, game_folder, font):
    """Process all character folders inside a game directory."""
    lines = []
    for char_folder in sorted(os.listdir(game_path)):
        char_path = os.path.join(game_path, char_folder)
        if os.path.isdir(char_path):
            line = process_character_folder(game_folder, char_path, char_folder, font)
            if line:
                lines.append(line)
    return lines


def main():
    """Create contact sheets and print grouped YAGPDB dropdown blocks."""
    font = load_font()
    grouped_lines = {}

    for game_folder in sorted(os.listdir(BASE_DIR)):
        game_path = os.path.join(BASE_DIR, game_folder)
        if os.path.isdir(game_path):
            lines = process_game_folder(game_path, game_folder, font)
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


if __name__ == "__main__":
    main()
