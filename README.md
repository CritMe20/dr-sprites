# 🎭 Danganronpa & ♠DICE Sprite Repository (`dr-sprites`)

A collection of Danganronpa character sprites and auto-generated numbered contact sheets, structured for direct URL fetching in Discord visual-novel style roleplay bots (such as **YAGPDB**).

---

## 📁 Repository Structure

Sprites are organized into category folders by game or origin. Inside each category, every character has a dedicated lowercase folder containing their individual sprites (`ct_sprite_X.png` or `.webp`) alongside a numbered reference contact sheet (`sheet.png`):

```text
dr-sprites/
├── make_sheets.py
├── list_crop_folders.py
├── folder_crop_modes.json
├── restore_sprites.py
├── dr_1/
│   ├── makoto/
│   │   ├── ct_sprite_1.png
│   │   ├── ct_sprite_2.png
│   │   ├── ...
│   │   └── sheet.png
│   └── ...
├── dr_2/
├── dr_3/
├── dr_ae/
├── dr_monokumas/
├── dr_shinri/
├── rd_dice/          # (work in progress)
└── rd_custom/        # (work in progress)
```

> **Note:** Local backup folders starting with `_` (such as `_originals/`) are ignored by Git via `.gitignore` and are not tracked in the repository.

### 📂 Subfolder Guide

| Folder | Description | Status |
| :--- | :--- | :--- |
| **`dr_1`** | *Danganronpa: Trigger Happy Havoc* default character sprites. | Active |
| **`dr_2`** | *Danganronpa 2: Goodbye Despair* default character sprites. | Active |
| **`dr_3`** | *Danganronpa V3: Killing Harmony* default character sprites. | Active |
| **`dr_ae`** | *Danganronpa Another Episode: Ultra Despair Girls* character sprites. | Active |
| **`dr_monokumas`** | Monokuma, the Monokubs, and Monomi / Usami sprites. | Active |
| **`dr_shinri`** | Ryoko Otonashi (*Danganronpa Zero*) and Shinri Trial custom skin sprites. | Active |
| **`rd_dice`** | *Rongandanpa ♠DICE* fangame character sprites. | **WIP** *(not yet available)* |
| **`rd_custom`** | Community-created custom character sprites submitted by members of the *Rongandanpa ♠DICE* Discord server for use in the `#💭〃sprite-rp` channel. | **WIP** *(not yet available)* |

---

## 🔗 Direct Asset URL Pattern

All assets follow a predictable raw GitHub URL pattern so Discord bots can dynamically pull images without manual URL mapping:

* **Numbered Contact Sheet:**
  `https://raw.githubusercontent.com/CritMe20/dr-sprites/main/<category>/<character>/sheet.png`
* **Individual Sprite:**
  `https://raw.githubusercontent.com/CritMe20/dr-sprites/main/<category>/<character>/ct_sprite_<number>.png`

---

## 🛠️ How It Works & Workflow

1. **Discover & Configure Folders (`list_crop_folders.py`):**
   ```cmd
   python list_crop_folders.py
   ```
   Scans all game and character folders containing `.png` or `.webp` sprites (ignoring `_`-prefixed folders and `sheet.png`) and creates or updates `folder_crop_modes.json`. Existing settings are always preserved, and newly discovered folders are added with `""`.

2. **Set Crop Modes (`folder_crop_modes.json`):**
   Configure cropping per character folder instead of relying on automatic aspect-ratio detection:
   * `"half_body"` — crops the contact sheet thumbnail to the upper half of the visible character.
   * `"keep"` — preserves the full sprite without cropping.
   * `""` (or omitted) — defaults to `"keep"`.

   ```json
   {
       "dr_1/makoto": "half_body",
       "dr_shinri/witch_himiko": "",
       "dr_monokumas/monokuma": "keep"
   }
   ```

3. **Generate Contact Sheets & YAGPDB Code (`make_sheets.py`):**
   ```cmd
   python make_sheets.py
   ```
   * Reads and validates `folder_crop_modes.json`.
   * Builds a 5-column numbered reference grid (`sheet.png`) for each character using Python and Pillow **without permanently cropping source sprite files**.
   * Keeps `_originals/` backups for recovery (`RESTORE_FROM_ORIGINALS` controls whether existing backups overwrite working sprites when regenerating).
   * Prints ready-to-paste **YAGPDB `#71 \Arpgame-`** dropdown blocks and the **`dr_shinri` `#74 \Arpsend-`** `$customNames` dictionary.

4. **Discord Integration:**
   Players pick a category via Discord buttons, select a character from a dropdown menu, view the private contact sheet to choose a sprite number, and submit their dialogue through a modal to post a formatted RP message (with thread creation and reply support).

---

## 📜 Credits & Disclaimer

* **Official Character Sprites:** *Danganronpa* series © Spike Chunsoft. Used strictly for non-commercial fan roleplay purposes.
* **Fangame & Custom Sprites:** *Rongandanpa ♠DICE* and community-submitted sprites belong to their respective creators.