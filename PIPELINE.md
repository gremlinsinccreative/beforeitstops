# Before It Stops: production pipeline v7 (18 Dec 2026)

**Status: PAUSED. Nothing is scheduled or posted until HQ approves the three samples in `v/v7_samples/` and switches the daily task back on.**
v6 (flat counters, "guess before it stops") is retired: 45 posts, 20 followers, 0.30 follows per 1,000 views (Analytics, 3 Dec 2026). Its file is `PIPELINE_v6_retired.md`; only its Buffer notes are still valid, and they are repeated below.

## 1. Model accounts (read 18 Dec 2026)
| Account | Numbers | Use |
|---|---|---|
| **Zack D. Films** (YouTube, also Reels and TikTok): 3D-animated strange questions, faceless narrator | 30.0M subscribers, +300K and 1.99B views in 28 days (vidIQ, 9 Dec 2026); 4-5 Shorts a day, median ~35 s (vehamarket.us, 29 Nov 2026) | **The model.** Topic, hook, look, pace |
| Nutshell Animations (YouTube) | 11.2M subscribers, +100K in 28 days; recent Shorts 0.3-13M (vidIQ, 9 Dec 2026) | Only proof that 3D character animation travels; its meme jokes are not our format |

No second account in money/hidden places with 100K+ followers *and* dated 30-day numbers could be confirmed from the cloud, so v7 rests on one strong model, not three.

**Zack D. Films, posts read** (views are totals on the date shown):
| Title | Views | Length | What it teaches |
|---|---|---|---|
| How Stitches Work | 256M (Feb 2024 upload; trari.com, 18 Dec 2026) | 31 s | Question stated at once, video ends when it is answered |
| How Splinters Get Unstuck | 217M (trari.com) | | A thing everyone knows, seen from inside |
| How Long Are Your Blood Vessels? | 158M (trari.com) | | One big number, shown |
| The Dog That Learned To Walk Upright | 12.3M (3 Dec; vidIQ 9 Dec) | 33 s | One character, one turn |
| Hornbill Gets A Custom 3D-Printed Casque | 11.6M (4 Dec) | 30 s | |
| How A Man In The Middle Attack Works | passed 10M on 17 Dec (trari.com) | | Hidden system made visible |
| How Handshakes Transfer Bacteria | 9.5M (4 Dec) | 26 s | |
| How Chainsaw Protective Pants Work | 9.3M (30 Nov) | 25 s | Mechanism shown in cutaway |
| How The Hollow Mask Illusion Works | 6.2M (15 Dec) | | |
| He Found $45,000 Hidden In His Attic | 2.6M (15 Dec) | | Money + hidden + ordinary man |
| How The Martingale Strategy Works | 1.6M (16 Dec) | | Money |
| How Old Drive-Through Banks Worked | no. 1 Money chart, 26 Nov | | Money + machine |

Sound and captions could not be heard or read from the cloud; those lines in the spec below are our own choice.

## 2. Match-or-beat spec (every video)
| Element | Model | v7 |
|---|---|---|
| Topic | odd, checkable, "how does that work" | Same, narrowed to **hidden**: money, vaults, underground places, secret marks, things built so you don't notice them |
| Second 1 | narrator states the strange thing; scene already moving | First line is the claim, said over the most striking picture of the video (gold, a sledgehammer, a machine saying no). Never "Did you know", never a question card, no "FACT NNN", no A/B/C |
| Look | 3D rooms, people, cutaways | Blender Cycles: real light, real materials, people, cutaways. No flat graphics |
| Length | 25-35 s | 26-32 s |
| Pace | a new picture every few seconds | 9-10 shots, 1.5-5 s each, camera always moving |
| Voice | calm male narrator | Kokoro `am_michael`, speed 1.12 (Apache-2.0, runs in the cloud, EUR 0) |
| On screen | | 1-3 words at a time, centre y 1320, white with black outline, key words yellow. Works muted |
| Ending | payoff, no outro | Last line is a second surprise ("the bank doesn't own a single bar"). No "follow for more" |
| Title | a few words + one emoji | Same: "The Gold Vault With No Door 😳" |

## 3. Script rules
- 9-10 lines, 70-90 spoken words, one picture per line. Line 1 = claim. Lines 2-7 = how it works, in order. Last 2 lines = the twist.
- Every figure from a named source read that day; put the source in the caption and in `SOURCES` in section 8. Hedge where the source hedges ("up to", "about", "some photocopiers").
- T&S: no drug, weapon or crime how-to; money topics show how protection works, never how to beat it; banknotes are invented designs marked SPECIMEN; no real people's faces, logos or brands; nothing sexualised; no tragedy as entertainment.
- Copy the format, never the video: don't remake a title from the table above within 90 days of it, never reuse footage, wording or characters.

## 4. Make a video
```
pip install --break-system-packages bpy==5.3.1 kokoro-onnx soundfile scipy
cd engine/v7 && export BIS_WORK=/tmp/bis7
python3 make.py sNN_name voice            # voice + shot lengths (downloads the Kokoro files once)
python3 make.py sNN_name preview [shots]  # 3 frames per shot -> $BIS_WORK/sNN_name/prevN.jpg : LOOK AT ALL OF THEM
nohup python3 make.py sNN_name render &   # resumable; poll with sleep, never end the run while it works
python3 make.py sNN_name comp ../../v/NAME.mp4
```
- `kit.py` scene tools: materials (gold, steel, concrete, rock...), `Human(...)` with walk/pose/look (MakeHuman base mesh, CC0, `human/`), camera moves, lights, cutaways, `goldstack`. `sound.py` synthesised music and effects. `note.py` invented banknotes.
- A video file = `LINES` (spoken text, caption with *yellow* words, shot function, pause), `SFX`, and one function per shot. Copy the closest sample and reuse its sets: `s01_goldvault` (vaults, corridors, machines), `s02_basement` (tunnels, caves, crowds, earth cutaways), `s03_copier` (office, macro, banknotes, safe, wallet).
- Cost: EUR 0. Cloud render on 2 cores at 540x960, 3-4 samples, denoised, upscaled to 1080x1920: about 2-3 s a frame for simple sets, 5-9 s for vaults and caves, so **30 to 100 minutes a video**. One video per run.

## 5. Quality gate
Every shot previewed and looked at; nothing floating, clipped or black; faces never closer than chest-up; first frame readable as a still. File decodes clean, 26-32 s, about -14 LUFS, true peak below -1 dBTP. Captions inside x 60-1020 and above y 1440. Fix or drop.

## 6. Publishing (only after HQ switches it on)
- **Cadence: 1 a day at 18:00 Europe/Brussels**, all three platforms (v6 posted 3 a day). Second daily slot only after the gate in section 7 is met.
- Buffer org 6afccb33c8177a51769945c4. Channels: Instagram 6afccec1ece6dfde5fff2440, TikTok 6afccf12ece6dfde5fff3136, YouTube 6afccf43ece6dfde5fff3a15. schedulingType "automatic", mode "customScheduled".
- Asset: `https://raw.githubusercontent.com/gremlinsinccreative/beforeitstops/main/v/<file>`, thumbnailOffset 600.
- **AI label ON (isAiGenerated: true) on all three**, changed from v6: the narrator is a synthetic realistic voice, and since 2 Dec 2026 Instagram does not recommend unlabeled realistic AI audio or video (TechCrunch, 2 Dec, in the marketing playbook).
- Caption: title line, one plain sentence with the search words, "Source: ...", 3 hashtags (#money or #history, #hidden, #didyouknow). YouTube title = the short title with one emoji, categoryId 27, not made for kids.
- YouTube via Buffer Free: max 2 in a rolling 24 h. Instagram first comment needs a paid plan.
- Log in `state/videos.csv` from number 101, `how` = "v7".

## 7. Gate
After 15 v7 posts: at least 1 follow per 1,000 views **and** a rising median of views per post (v6 TikTok: 200-270 at the end). Missed = second rebuild; missed again = close the channel (results-rules, Rule 2).

## 8. Samples for review (not posted) and sources
| File | Title | Sources (read 18 Dec 2026) |
|---|---|---|
| `v/v7_samples/goldvault.mp4` | The Gold Vault With No Door 😳 | newyorkfed.org "Gold Vault": 80 ft below street, 90-ton cylinder, airtight, next business day, ~507,000 bars (2024), none owned by the NY Fed, held for governments and central banks. minneapolisfed.org "The world's goldkeeper": 90-degree turn, 3/8 inch drop, eight bolts |
| `v/v7_samples/basement.mp4` | He Knocked Down A Basement Wall 😨 | atlasobscura.com, Derinkuyu: 1963, sledgehammer, up to 18 storeys and 280 ft, 20,000 people, churches, wine press, animals, 15,000+ shafts, stones rolled shut from inside, no report names him |
| `v/v7_samples/copier.mp4` | Why Copiers Refuse To Copy Money 🤔 | en.wikipedia.org "EURion constellation": five rings, *some* copiers, Markus Kuhn, early 2002, ten-euro note, currencies, technical details kept secret. Newer software uses a different, separate check, so the script says "some photocopiers" |

## 9. Next topics (facts NOT yet checked; check before scripting)
1. Why a banknote has a window you can't fake · 2. The tunnel under a casino floor: where the chips go at night · 3. What happens to worn-out banknotes · 4. The seed vault inside a frozen mountain · 5. The city of people living below an opal town (Coober Pedy) · 6. The hidden subway platform built for one man (Track 61) · 7. How coins get their ridged edge, and the theft that caused it · 8. The bunker hidden behind a hotel wall (Greenbrier) · 9. Yellow dots your printer adds to every page · 10. The salt mine where film masters are stored · 11. Why a shop's shelf smells of bread · 12. The fake houses hiding train vents (Leinster Gardens)
