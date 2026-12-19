"""Interactively restore sprite files and sheet.png from _originals backups.

Run from the dr-sprites repository root:
    python restore_sprites.py

Supported selections:
    all
    dr_1
    dr_1 > chihiro_fujisaki
    dr_1 and dr_2
    dr_1 and dr_2 > nagito_komaeda
    dr_1 > chihiro_fujisaki and makoto_naegi

The script previews every selected character folder and asks for confirmation
before copying anything. It never modifies or deletes the _originals backups.
"""

from __future__ import annotations

import shutil
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
ORIGINALS_DIR = "_originals"


def visible_game_folders() -> list[str]:
    """Return repository-level game folders, excluding hidden/backup folders."""
    return sorted(
        path.name
        for path in BASE_DIR.iterdir()
        if path.is_dir()
        and not path.name.startswith(".")
        and not path.name.startswith("_")
        and path.name.lower() != "backups"
        and path.name != ORIGINALS_DIR
    )


def character_folders(game_name: str) -> list[str]:
    """Return character directories within a game folder."""
    game_path = BASE_DIR / game_name
    if not game_path.is_dir():
        return []
    return sorted(
        path.name
        for path in game_path.iterdir()
        if path.is_dir()
        and not path.name.startswith(".")
        and not path.name.startswith("_")
    )


def split_names(value: str) -> list[str]:
    """Split names separated by 'and' or commas."""
    normalized = value.replace(",", " ")
    return [
        part.strip()
        for part in __import__("re").split(r"\s+and\s+|\s{2,}", normalized)
        if part.strip()
    ]


def parse_selection(raw: str) -> list[tuple[str, str]]:
    """Parse 'all', game names, or game > character selections."""
    raw = raw.strip()
    if not raw:
        raise ValueError("Please enter a folder selection.")

    games_available = visible_game_folders()
    if raw.lower() == "all":
        return [
            (game, character)
            for game in games_available
            for character in character_folders(game)
        ]

    if ">" in raw:
        if raw.count(">") != 1:
            raise ValueError("Use one '>' separator: game folders > character folders.")
        game_part, character_part = (part.strip() for part in raw.split(">", 1))
        games = split_names(game_part)
        characters = split_names(character_part)
        if not games or not characters:
            raise ValueError("Enter at least one game folder and one character folder.")

        selections: list[tuple[str, str]] = []
        for game in games:
            if game not in games_available:
                raise ValueError(f"Game folder not found: {game}")
            available_chars = character_folders(game)
            for character in characters:
                if character not in available_chars:
                    raise ValueError(
                        f"Character folder '{character}' was not found inside '{game}'."
                    )
                selections.append((game, character))
        return selections

    games = split_names(raw)
    selections = []
    for game in games:
        if game not in games_available:
            raise ValueError(f"Game folder not found: {game}")
        selections.extend(
            (game, character) for character in character_folders(game)
        )
    return selections


def backup_files_for(folder: Path) -> list[Path]:
    """Return files available to restore from a character's _originals folder."""
    originals = folder / ORIGINALS_DIR
    if not originals.is_dir():
        return []
    return sorted(path for path in originals.iterdir() if path.is_file())


def build_preview(
    selections: list[tuple[str, str]],
) -> list[tuple[str, str, Path, list[Path]]]:
    """Filter selections to folders that actually contain backups."""
    preview = []
    seen = set()
    for game, character in selections:
        key = (game, character)
        if key in seen:
            continue
        seen.add(key)
        folder = BASE_DIR / game / character
        files = backup_files_for(folder)
        preview.append((game, character, folder, files))
    return preview


def show_preview(preview: list[tuple[str, str, Path, list[Path]]]) -> None:
    """Display the exact folders and backup files that will be restored."""
    print("\n" + "=" * 68)
    print("RESTORE PREVIEW")
    print("=" * 68)
    if not preview:
        print("No selected character folders contain an _originals backup.")
        return

    total_files = 0
    for game, character, _folder, files in preview:
        print(f"\n{game} > {character}")
        if not files:
            print("  [SKIP] No _originals folder or no backup files.")
            continue
        for file_path in files:
            print(f"  - {file_path.name}")
        total_files += len(files)
    print("\n" + "-" * 68)
    print(f"Folders selected: {len(preview)}")
    print(f"Files available to restore: {total_files}")
    print("Existing files with the same names will be overwritten.")
    print("The _originals backups themselves will NOT be changed.")
    print("=" * 68)


def restore(preview: list[tuple[str, str, Path, list[Path]]]) -> None:
    """Copy each selected backup file into its character folder."""
    restored = 0
    skipped = 0

    for game, character, folder, files in preview:
        if not files:
            print(f"[SKIP] {game} > {character}: no backups found.")
            skipped += 1
            continue

        for source in files:
            destination = folder / source.name
            shutil.copy2(source, destination)
            print(f"[RESTORED] {game}/{character}/{source.name}")
            restored += 1

    print("\nRestore finished.")
    print(f"Files restored: {restored}")
    print(f"Folders skipped: {skipped}")
    print("Your _originals folders were left untouched.")


def prompt_selection() -> list[tuple[str, str]] | None:
    """Prompt for a selection; return None to cancel."""
    available = visible_game_folders()
    print("\nAvailable game folders:")
    for game in available:
        print(f"  - {game}")

    print(
        "\nEnter 'all', one or more game folders, or game > character.\n"
        "Examples:\n"
        "  all\n"
        "  dr_1\n"
        "  dr_1 and dr_2\n"
        "  dr_1 > chihiro_fujisaki\n"
        "  dr_1 and dr_2 > nagito_komaeda\n"
        "  dr_1 > chihiro_fujisaki and makoto_naegi"
    )

    while True:
        raw = input("\nFolders to restore (or 'cancel'): ").strip()
        if raw.lower() in {"cancel", "q", "quit", "exit"}:
            return None
        try:
            return parse_selection(raw)
        except ValueError as error:
            print(f"[INPUT ERROR] {error}")
            print("Please check the folder names and try again.")


def main() -> int:
    """Run the interactive restore workflow."""
    print("=" * 68)
    print("SPRITE RESTORE UTILITY")
    print(f"Repository: {BASE_DIR}")
    print("=" * 68)

    while True:
        selections = prompt_selection()
        if selections is None:
            print("Cancelled. No files were changed.")
            return 0

        preview = build_preview(selections)
        show_preview(preview)

        if not preview or not any(files for *_rest, files in preview):
            answer = input(
                "\nNo backups found in that selection. "
                "Enter 'edit' to choose again or 'cancel' to exit: "
            ).strip().lower()
            if answer == "cancel":
                print("Cancelled. No files were changed.")
                return 0
            continue

        while True:
            answer = input(
                "\nAre these folders correct? [yes / no-edit / cancel]: "
            ).strip().lower()

            if answer in {"yes", "y"}:
                restore(preview)
                return 0
            if answer in {"no", "n", "edit", "e"}:
                break
            if answer in {"cancel", "c", "q"}:
                print("Cancelled. No files were changed.")
                return 0
            print("Please enter yes, no/edit, or cancel.")


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except KeyboardInterrupt as exc:
        print("\nCancelled. No files were changed.")
        raise SystemExit(130) from exc
