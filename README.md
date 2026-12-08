# 🎭 Danganronpa Sprite Repository (`dr-sprites`)

A collection of cropped half-body Danganronpa character sprites and auto-generated numbered contact sheets, structured for direct URL fetching in Discord visual-novel style roleplay bots (such as **YAGPDB**).

---

## 📁 Repository Structure

Each character has a dedicated lowercase folder containing their individual cropped sprites (`ct_sprite_X.png`) alongside a numbered reference contact sheet (`sheet.png`):

```text
dr-sprites/
├── makoto/
│   ├── ct_sprite_1.png
│   ├── ct_sprite_2.png
│   ├── ...
│   └── sheet.png
├── kyoko/
│   ├── ct_sprite_1.png
│   └── sheet.png
└── ...
```

---

## 🔗 Direct Asset URL Pattern

All assets follow a predictable raw GitHub URL pattern so Discord bots can dynamically pull images without manual URL mapping:

* **Numbered Contact Sheet:**
  `https://githubusercontent.com<USERNAME>/dr-sprites/main/<character>/sheet.png`
* **Individual Half-Body Sprite:**
  `https://githubusercontent.com<USERNAME>/dr-sprites/main/<character>/ct_sprite_<number>.png`

---

## 🛠️ How It Works

1. **Sprite Processing:** Original full-body sprites are trimmed of transparent padding, cropped to half-body proportions (top 50% from head to waist), and compiled into a 5-column numbered reference grid (`sheet.png`) using Python and Pillow.
2. **Discord Integration:** Players select a character via Discord message buttons, view the private contact sheet to pick an expression number from a dropdown menu, and submit their dialogue through a modal to post a formatted character embed.

---

## 📜 Credits & Disclaimer

* **Character Sprites:** *Danganronpa* series © Spike Chunsoft. Used strictly for non-commercial fan roleplay purposes.
