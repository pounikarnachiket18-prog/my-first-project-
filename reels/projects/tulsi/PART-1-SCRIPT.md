# Tulsi Ko Paani De Diya: Part 1, "Koi Hai"

Draft script, 9:16, about 70 seconds. Made in Blender, game-style 3D characters like the reference video. Small Hinglish captions. "Dramatised" label on the first shot.

| # | Sec | Picture | Sound and dialogue |
|---|---|---|---|
| 1 | 0–5 | Floor level. Man under the palang slides the torch back out. Ananya's feet beside him. Stamp: "Pune, 2:47 AM" | Rain, metal scrape. ANANYA (on phone): "Ek second Aaji, torch gir gayi." |
| 2 | 5–9 | Ananya lifts the torch, then stops | ANANYA (whisper): "Andar gayi thi… bahar kaise aayi?" |
| 3 | 9–13 | Aaji in Nashik, phone at her ear | AAJI: "Anu? Chup kyun ho gayi?" |
| 4 | 13–17 | Under the bed: his fingers pull slowly into the dark | Silence, one drip |
| 5 | 17–24 | Aaji, slow push-in | AAJI: "Koi hai, toh bas itna bol… tulsi ko paani de diya." |
| 6 | 24–29 | Ananya, diya light, forcing a smile | ANANYA: "Haan Aaji… tulsi ko paani de diya." |
| 7 | 29–34 | Aaji grabs a second phone | AAJI: "Police ko bula rahi hoon. Vinayak kaka ko bhi." |
| 8 | 34–41 | Ananya walks out, counting. She steps over one broken stair without looking | ANANYA (thought): "Paanch… chhe… saat…" |
| 9 | 41–45 | She slams the bedroom door and drops the iron bolt | Bolt clang. A hand hits the door from inside |
| 10 | 45–51 | Vinayak in the doorway with his keys | VINAYAK: "Darr mat beti. Main aa gaya." |
| 11 | 51–55 | Ananya breathes out. Behind him, a violent storm | Music softens |
| 12 | 55–61 | Her eyes move: dry hair, dry kurta, dry chappals | Rain fades to silence. NARRATOR: "Bahar toofan tha. Kaka… bilkul sookhe the." |
| 13 | 61–65 | Ananya raises the phone, hand shaking | ANANYA: "Aaji… tulsi ko paani de diya." |
| 14 | 65–70 | Vinayak smiles, diya flame in his spectacles. Cut to black | VINAYAK: "Itni baarish mein… tulsi ko paani?" |

## Voices needed
- Ananya, 22: soft, breathy, controlled fear
- Aaji, 70: warm Marathi-accented Hindi, firm
- Vinayak, 55: gentle, slow, too calm
- Narrator: one line in Part 1

## How Part 1 is built
- `blender/shots.py`: every shot (s01 to s17). `blender/part1_edit.py`: sound, captions, end card, join.
- Current voices are temporary. To swap in real recordings, put them in `blender/voice/wav/` under the same names (v01 to v14), remake the mouth data with `blender/voice_prep.py`, then render the speaking shots again.
