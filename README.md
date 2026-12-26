# *Arabians Lost: The Engagement on Desert* (PSP) — English Fan Translation

[![Platform: PSP](https://img.shields.io/badge/Platform-PSP-003791.svg)](https://en.wikipedia.org/wiki/PlayStation_Portable)
[![Status: Public Beta](https://img.shields.io/badge/Status-Public%20Beta%20v1.0-brightgreen.svg)]()
[![Scenario: 100% in English, proofreading ongoing](https://img.shields.io/badge/Scenario-100%25%20in%20English%2C%20proofreading-blue.svg)]()
[![Ko-fi](https://img.shields.io/badge/Ko--fi-Support%20Project-FF5E5B?style=flat&logo=ko-fi&logoColor=white)](https://ko-fi.com/protoxide)
[![License: Non-Commercial Fan Project](https://img.shields.io/badge/License-Non--Commercial%20Fan%20Project-lightgrey.svg)]()

An English fan translation patch for **Arabians Lost: The Engagement on Desert** (*アラビアンズ・ロスト ～The Engagement on Desert～*), the acclaimed Arabian fantasy crime-romance otome visual novel developed by **QuinRose** and released for the PlayStation Portable (**ULJM-06104**).

---

## 📖 Overview

In the lawless desert kingdom of **Gilkhatar**, crime is commerce, and the strongest syndicate rules. Princess **Aileen Olazabal** wants nothing to do with her cutthroat royal heritage—she desires only a normal, peaceful life with an ordinary husband.

Her parents agree to let her break off her arranged marriage on one condition: within **25 days**, she must raise **10,000,000 Gold** on her own through heists, casino wagers, negotiations, and alliances with the most dangerous men in the kingdom:
* **Curtis Nile** — The polite, sociopathic Guildmaster of Assassins.
* **Roberto Cromwell** — The flamboyant casino tycoon and high-stakes gambler.
* **Shark Brandon** — The blunt, businesslike merchant and doctor who runs the capital's best hospital.
* **Stuart Sink** — The haughty, fastidious heir of the North District.
* **Tyrone Bale** — The rough, warm-hearted heir of the South District.
* **Lyle Sluman** — Aileen's impeccably formal, quietly ruthless tutor.
* **Meisen Hildegarde & Michael Faust** — A flippant wandering wizard and the sulky demon under contract to him.

---

## 🤖 Project Background & AI-Assisted Methodology

> [!NOTE]
> **A Personal Labor of Love & Open Community Project**  
> This project originally started as a personal gift to make this classic, untranslated QuinRose otome game fully playable in English for someone special who wanted to experience it. Because no fan translation existed after nearly 15 years, we built a dedicated romhacking and LLM pipeline to bring the entire game into English—and decided to share the patch and all project tooling openly so fellow otome fans could finally play it too.

### How This Translation Was Created
Because *Arabians Lost* features a massive script of **35,690 scenario records** with complex engine macros, the localization was produced using an **AI-assisted translation & engineering pipeline**:

1. **LLM Scenario Translation:** Dialogue and narration scripts were translated utilizing modern language models (Anthropic Claude models) guided by route-specific context, character voice guides, and strict terminology constraints.
2. **Line-by-line revision (ongoing):** The first draft was squeezed to fit a 55-character limit and lost meaning. That limit is gone: long lines now continue in another dialogue box, and the worst-affected lines are being retranslated from the Japanese.
3. **Romhacking & Textures:** Custom Python tools extract and repack the CRI CPK archive, redraw the game's GIM textures (nameplates, title and system menus, dialogs), and lay out every box (18 cells x 4 lines) without cutting words.
4. **Why a Public Beta?** Machine-assisted translations can still have stylistic quirks or tonal imperfections compared to a dedicated human literary translation. We released this as an **open Public Beta** with all raw translation JSONL files included in this repo so the community can enjoy the story today and help proofread, polish phrasing, and suggest improvements through GitHub Issues and Pull Requests!

---

## 🎮 Translation Status

| Area | State |
| :--- | :--- |
| Dialogue and narration | All 35,690 records are in English. 4,099 have been retranslated line by line from the Japanese (`"translation_status": "reviewed"`). The rest are the original AI draft with formatting and terminology fixes; many are accurate but terser than the original. |
| Dialogue boxes | Every record passes `tools/validate.py`: 18 cells x 4 lines, whole words, balanced quotes, CP932. |
| Nameplates, title menu, system menu, dialogs | 59 textures redrawn in English with the correct palette. "Text & Screen" and "Recall Name" are partly inferred, because the Japanese originals were no longer available to compare. |
| Battle, shop and other text inside `EBOOT.BIN` | **Not translated by this project's tools.** The executable is encrypted and has never been patched. |
| Playtesting of the current sources | **Not done yet.** The scripts repack cleanly in automated checks, but a new build has not been played. |

> [!IMPORTANT]
> `release/ArabiansLost_English_v1.0.xdelta` is still the **v1.0** build. It does not contain the revised script, the box layout or the repaired textures. To get those, [build from source](#%EF%B8%8F-building-from-source).

---

## 💾 Prerequisites

To apply this patch, you must provide your own legally dumped copy of the Japanese PSP game:

| Property | Value |
| :--- | :--- |
| **Game Title** | *Arabians Lost: The Engagement on Desert* |
| **Product ID** | `ULJM-06104` (v1.02) |
| **Region** | Japan (NTSC-J) |
| **Original ISO Size** | `1,158,021,120 bytes` |
| **Original ISO SHA-256** | `5eddbb1bb87bc88f4efa380826276cd605fe65dac0c8beee73b64d7e91be110e` |

---

## 🛠️ How to Apply the Patch

The patch is distributed in standard **xdelta3** format: [`release/ArabiansLost_English_v1.0.xdelta`](release/ArabiansLost_English_v1.0.xdelta).

### Method 1: Online Web Patcher (Easiest — No Install Required)
1. Open [MarcRobledo Rom Patcher JS](https://marcrobledo.com/RomPatcher.js/) or [Romhacking.net Patcher](https://www.romhacking.net/patch/) in any modern web browser.
2. Under **ROM file**, select your untouched Japanese `original.iso`.
3. Under **Patch file**, select [`release/ArabiansLost_English_v1.0.xdelta`](release/ArabiansLost_English_v1.0.xdelta).
4. Click **Apply Patch** and save your patched file as `ArabiansLost_English.iso`.

### Method 2: Delta Patcher (Desktop GUI)
1. Download and open [Delta Patcher](https://www.romhacking.net/utilities/704/).
2. Set **Original file** to your untouched Japanese ISO.
3. Set **XDelta patch** to `ArabiansLost_English_v1.0.xdelta`.
4. Click **Apply patch**.

### Method 3: Command-Line (xdelta3)
```bash
xdelta3 -d -s original.iso release/ArabiansLost_English_v1.0.xdelta ArabiansLost_English.iso
```

### Method 4: Built-in Python Installer
If you have Python installed with `pyxdelta`:
```bash
python tools/apply_patch.py path/to/original.iso release/ArabiansLost_English_v1.0.xdelta build/ArabiansLost_English.iso
```

---

## 🔐 Cryptographic Checksums

Verify your patched ISO matches the official build using SHA-256:

```text
# Original Japanese ISO (ULJM-06104 v1.02):
5eddbb1bb87bc88f4efa380826276cd605fe65dac0c8beee73b64d7e91be110e *original.iso

# Patched English ISO:
b83881c57d63f30d9b62f65c41cb441a37c9a2bcd516f879feb74a9f5672f2cc *ArabiansLost_English.iso

# Distributable xdelta3 Patch:
30b465b7269f1f236537e91820d353968814e2641cd79c90bd11d741c2b45fa1 *ArabiansLost_English_v1.0.xdelta
```

---

## 💡 Gameplay & Naming Screen Guide

### Heroine Name Entry Screen
Early in the prologue, the game opens the name entry screen (`[inputname]`):
* **Default Canon Name:** The canonical name is **Aileen Olazabal**. To use the canon name, simply press **START** (or select **終了** / *Done*) to proceed immediately.
* **Custom English Names:** To type a custom English name, look at the right-hand column and select the 4th option (**`英字`** / *Alphabet*). The grid will switch to the standard Latin Alphabet (`A–Z`, `a–z`, space, numbers), allowing you to enter any name up to 7 characters.

### Recommended PPSSPP Settings
* **Backend:** Vulkan or Direct3D 11 / OpenGL.
* **Rendering Resolution:** 2× PSP (960×544) or higher for crisp typography.
* **Texture Filtering:** Linear / Auto.
* **Language Setting:** Set PPSSPP's system language to English so firmware save-data notifications display in English.

---

## 🧪 Public Testing & Feedback

This is a public community testing release. Feedback on typos, awkward phrasing, or formatting glitches is warmly welcomed!

### How to Report an Issue:
1. Check the [Issues](../../issues) tab to see if the issue has already been reported.
2. If not, open a new issue with:
   * **Route & Scene:** Character route and approximate day or context.
   * **Screenshot:** A screenshot of the text box or menu.
   * **Observed vs Expected:** What the text currently says and what you suggest.

---

## 🏗️ Building from Source

To build the English ISO from source using the repository assets:

1. Install Python dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Place your untouched Japanese ISO in `input/original.iso`.
3. Extract source assets:
   ```bash
   python tools/extract.py
   ```
4. Build the English ISO:
   ```bash
   python tools/build.py
   ```
   The build stops if any line fails the linter, and names any script larger than the biggest one on the original disc so you can play through it.
5. Generate the distribution patch:
   ```bash
   python tools/make_patch.py
   ```

### Improving the text

1. Write edits as `<record id or line number>|<English>` in a text file. The [localization guide](docs/localization_guide.md) has the voices, names and format.
2. Apply, check and test:
   ```bash
   python tools/apply_edits.py edits.txt
   python tools/validate.py translations/reviewed/master_translated.jsonl
   python tools/rebuild_tm.py
   python -m pytest
   ```
3. To change a menu or nameplate label, edit `tools/localize_graphics.py` and run it.

---

## ☕ Support the Project

This translation patch and all development scripts are **100% free and open-source**. 

If you enjoyed playing *Arabians Lost* in English and would like to help offset the personal out-of-pocket cloud API token costs incurred while translating the 35,700+ lines through Claude, you are welcome to leave an optional tip on Ko-fi:

<p align="center">
  <a href="https://ko-fi.com/protoxide">
    <img src="https://ko-fi.com/img/githubbutton_sm.svg" alt="Support on Ko-fi" width="220" />
  </a>
</p>

Any support goes directly toward reimbursing cloud API fees and funding future fan translation efforts. Thank you!

---

## 📜 Disclaimer & Credits

* This is a non-commercial, fan-made translation project created for educational and preservation purposes.
* All original game content, scenario scripts, artwork, and music are copyright © **QuinRose** / **Prototype**.
* Please support the creators by purchasing official merchandise and releases.
