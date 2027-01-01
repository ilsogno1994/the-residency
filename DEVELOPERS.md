# Working on The Residency

Two versions live in this repo and both publish from `main` through GitHub Pages:

| Version | Folder | Address |
|---|---|---|
| Live game | `index.html` in the root | https://ilsogno1994.github.io/the-residency/ |
| Test build | `test/` | https://ilsogno1994.github.io/the-residency/test/ |

**Pushing to `main` publishes within a couple of minutes.** Work on a branch and open a pull request. Don't change the root `index.html` without Stef's OK: it is the live game and the base the test build is made from.

## Run it
```
git clone https://github.com/ilsogno1994/the-residency && cd the-residency
python3 -m http.server 8000        # then open http://localhost:8000/test/
```
The test build is invite only on a new device. Use your own invite link, with the address changed to localhost.

## Change it
1. Edit the files in `test/`. **Don't edit `test/index.html`**, it is generated.
2. If you touched `world-src/`: `cd world-src && npm install && npm run build` (writes `test/world/world.js`).
3. `python3 cloud/build-test.py` regenerates `test/index.html` from the root page plus the files in `test/`.

## What is where
| File | What it does |
|---|---|
| `test/walk.js` | Everything on foot: streets, clubs, talking, parties, travel, going into and out of a set |
| `test/start.js` | Invites, the first night with Rony, the Studio menu |
| `test/kit.js` | Clothes, headphones, perks, DJs to learn from, storylines |
| `test/cast.js` | Cities, weekly parties, residents, characters, tracks |
| `test/decks.js`, `crate.js` | Playable decks and mixers, the audio engine, the tracks |
| `test/billy.js`, `ai.js` | Billy the dog, and optional AI with the player's own key |
| `test/account.js`, `cloud.js`, `config.js` | Look, settings, accounts, online play |
| `test/home.js`, `ui.css` | Menus and styling |
| `world-src/` | The 3D engine: `main.js` world and camera, `people.js` bodies, `wear.js` clothes, `place.js` rooms |
| `world-src/assets/` | Blender and Python scripts that made the people, clubs and cities. They have fixed local paths, so expect to adjust them |
| `cloud/` | Supabase database, functions and tests. Not connected yet |
| `app/` | iPhone and Mac wrapper |

## Common jobs
- **New clothing item:** add a line to `ITEMS` in `kit.js`. `k` is the slot, `c` the price, `o` how it looks, `p` its perks.
- **New party night:** add a line to `PARTY` in `cast.js`.
- **New storyline step:** `STORY` in `kit.js`. Each step has a check, a reward and Rony's message.

## House rules
- Perks and gear never change the mixing score. The score comes from the audio.
- Real DJs are names on posters and teachers to pick. They never appear or speak.
- No drugs or alcohol at the school dance. Flashing lights are off by default.
- This repo is public. Never commit passwords, API keys, invite links, or a player's real name or photo.
- Credits in `test/world/CREDITS.txt` have to stay.

## Still open
- Connect Supabase, then wire the sign-up screen to the invite-only accounts in `cloud/schema.sql`.
- Test on real phones, and with real DJ gear through an audio input.

## Version 1.0 files (test/)
- `life.js` pockets, trades, nights out, homes, visitors, headliners, festival requirements
- `dog.js` Billy on foot (engine part: `world-src/billy.js`)
- `school.js` the training film, drills, and the clips that set feedback opens
- `tunes.js` menu and club music, folder and rekordbox import, taste, MIDI controllers
- `together.js` pay, festival characters, back to back on one computer, first steps
- `news.js` what's new, newer-version prompt, log-off questions

- `intro.js` the opening: new or already DJ, the afters at Il Sogno, the flat, the tour (`INTRO`), sets without the judge (`BOOTH`) and house parties (`PARTYS`). Add `#intro` to the address to play it on its own

To announce an update: edit `cloud/news.json`, raise `version`, run `python3 cloud/build-test.py`, commit.

## Version 1.1 (real rooms)
- `world-src/assets/real.py` the 20 clubs rebuilt around their real interiors. `pip install bpy`, then `cd world-src/assets && python3 mk.py space` bakes one into `out/`; copy it to `test/world/p/`. About a minute each.
- `world-src/dress.js` what each party brings. `LOOK` is keyed by venue and party name: two colours and a list of decorations. A new line in `PARTY` needs a line here too.
- `dawn:1` on a room's sky in `real.py` means night turns to morning during a set.
- `test/readout.js` the two waveforms on screen. `front()` in `decks.js` is the booth ledge, name and cables.

## Version 1.2 (the garden)
- `test/rmx.js` the effects pads; the audio part is `he-rmx` in `decks.js` and sits on the whole mix.
- `dusk:1` on a room's sky is the opposite of `dawn`. `dc10garden` has no street door: you reach it through DC-10, or straight away if it's your booking.
- The far half of the crowd is a second, cheaper `Crowd` that only shows from the booth, on desktops that keep up.
