# Arabians Lost: The Engagement on Desert — Localization Guide & Style Rules

## 1. Core Principles

1. **Character Authenticity:** Aileen Olazabal is a fierce, capable, sharp-tongued criminal princess. She must never sound like a generic, meek heroine.
2. **Distinct Voices:** Each character has a rhythm, vocabulary and way of addressing Aileen. The full notes are in `translations/characters.json`; in short:
   - **Curtis:** Gentle and polite, whatever he is describing. "Princess."
   - **Roberto:** Breezy gambler; contractions, *gonna*, *'em*. "Princess."
   - **Shark:** Blunt and businesslike; kindness disguised as a deal. "Princess."
   - **Stuart:** Haughty and precise, few contractions. Uses her name.
   - **Tyrone:** Rough and warm; drops his g's, says *ain't*. "Miss."
   - **Lyle:** Impeccably formal and dry, almost no contractions. "Milady."
   - **Meisen / Michael:** Flippant chatter / a flat, sulky monotone. Meisen calls Michael "Mikey."
   - **King / Queen:** Archaic and doting / elegant and razor-sharp. Neither uses contractions.
3. **Natural Localization:** Avoid literal Japanese syntax (omitted subjects must be reconstructed naturally without filler; Japanese particles and idioms localized faithfully).
4. **Tone & Setting:** Arabian fantasy meets criminal underworld. Maintain romantic tension, dark humor, threats, and intrigue without censorship or unwarranted embellishment.

---

## 2. Dialogue Boxes

- A box is **18 fixed-width cells x 4 lines**. `[f size="150"]` text gets 12 cells and taller lines; `200` gets 9.
- **Never cut meaning to fit.** Text that needs more room is continued in another box. In the database this is a `[page]` marker, which `tools/repack.py` turns into a second `[message]` block. The voice clip plays only once, on the first.
- Spoken lines (`「…」` in the Japanese) get double quotes on every box; use single quotes inside speech. Narration has no quotes, and inner monologue `（…）` keeps its parentheses.
- Unbroken runs of letters must stay at 16 characters or fewer (11 at size 150), or the word cannot fit on a line.
- Choices (`[select]`) are one line of at most 21 characters, without quotes, apostrophes or `[br]`.
- Keep `[firstname]` and the other value tags exactly as they are. Scripts are CP932; typographic quotes, dashes and ellipses are converted to ASCII for you.

### Editing

One edit per line, `<record id or line number>|<English>`:

```text
ac_ev1.ks:L14:msg|Good morning, Milady. You are late.
881|I don't hate it, but I don't love it either.
```

Write plain prose. Wrapping, boxes and quotation marks are added by `tools/apply_edits.py`. Use `//` to force a line break and `||` to force a new box.

---

## 3. Names & Terms

`translations/glossary.json` is the authority. The ones most often got wrong:

| Japanese | English |
| :--- | :--- |
| ギルカタール | Gilkhatar (adjective and people: Gilkhataran) |
| カラクシュ / グリモンド / ルーンビナス | Karakush / Grimond / Runevinas |
| チェイカ / アルメダ | Cejka / Almeida |
| トータム / ヨシュア | Totam Bale / Joshua Sink |
| 取引 | the bet |
| 『普通』 | "normal", in quotation marks |
| 斡旋所 | brokerage |
| 重臣 | ministers |
| １０００万Ｇ | ten million G |
