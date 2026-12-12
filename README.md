# 🎭 Danganronpa & ♠DICE Sprite Repository (`dr-sprites`)

A collection of cropped half-body Danganronpa character sprites and auto-generated numbered contact sheets, structured for direct URL fetching in Discord visual-novel style roleplay bots (such as **YAGPDB**).

---

## 📁 Repository Structure

Sprites are organized into category folders by game or origin. Inside each category, every character has a dedicated lowercase folder containing their individual cropped sprites (`ct_sprite_X.png`) alongside a numbered reference contact sheet (`sheet.png`):

```text
dr-sprites/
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
├── rd_dice/          # (work in process)
└── rd_custom/        # (work in process)
```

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
  `https://githubusercontent.com<category>/<character>/sheet.png`
* **Individual Half-Body Sprite:**
  `https://githubusercontent.com<category>/<character>/ct_sprite_<number>.png`

---

## 🛠️ How It Works

1. **Sprite Processing (`make_sheets.py`):** Original full-body sprites are trimmed of transparent padding, cropped to half-body proportions (top 50% from head to waist), and compiled into a 5-column numbered reference grid (`sheet.png`) using Python and Pillow.
2. **Discord Integration:** Players pick a category via Discord buttons, select a character from a dropdown menu, view the private contact sheet to choose a sprite number, and submit their dialogue through a modal to post a formatted RP message (with thread creation and reply support).

---

## 📜 Credits & Disclaimer

* **Official Character Sprites:** *Danganronpa* series © Spike Chunsoft. Used strictly for non-commercial fan roleplay purposes.
* **Fangame & Custom Sprites:** *Rongandanpa ♠DICE* and community-submitted sprites belong to their respective creators.
