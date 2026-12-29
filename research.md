# How it works: monster size in Monster Hunter Tri (PAL RMHP08)

Source: the decomp [InusualZ/mhtri-decomp](https://github.com/InusualZ/mhtri-decomp) (USA), with every key point
verified on the PAL `main.dol` extracted from the disc.

## Mechanism

| What | Where (decomp) | PAL |
|---|---|---|
| `ran_suu(ch)`: `s = (max(s,1) * 176) % 65363`, 4 u16 channels | `src/ef/system_core.cpp:742` | 0x800CEF20, channels at 0x8065AA78 |
| At boot all 4 channels = 16 | `src/fn_80059550.cpp:194` | 0x8005971C |
| The save stores the 4 channels, loading restores them | `src/userdata_item.cpp:816-838` | slot +0x3920 |
| Channel 2 is used only by monster spawns (4 calls in the whole game) | `enemy_control.cpp:1160,1488` | 0x80142C68/84, 0x801437B4/D0 |
| Each target monster: 1st draw = level, 2nd = size | `enemy_control.cpp:1155`, `quest_entry.cpp:2393,2494` | |
| Size: `pick = v % sum_of_weights` → band; `pct = min + next(v) % (max-min+1)` | `enemy_control.cpp:1052` | 0x80142880 |
| Online: whoever joins a group receives the host's channels 2 and 3 (see below) | `em020_prog.cpp:4271,4580,4598` | |

Consequences:
- **The size is decided by the save.** If you reload the same save and go to the same quest, the monster always
  has the same size. The time you switched the console on doesn't matter.
- **Channel 2 only advances when target monsters spawn**: +2 per monster. Nothing else touches it (not small
  monsters, not free hunts, not the `.rso` modules).
- The period is 5400 values. A test save with channel 2 = 49643 was exactly 50 draws away from 16: 25 target
  monsters since the character was created. This confirms the model.

## Command-line procedure

**Easiest way:** use the app, or keep a terminal open with `python crowns_portable.py --watch`: it reads Dolphin's
RAM live (or the save, when the game isn't running) and shows the same list as the app, nearest crown first.
`crowns_portable.py` without options prints it once; `--all` prints the table of every quest.

1. Run `python crowns_portable.py`. For each monster it shows how many abandons are left before gold or mini
   gold, and which quest to start then.
2. One **abandon** uses 2 draws: start a village quest with a single monster and 0% intruders
   (e.g. *Big Game Hunting*), wait for it to load, abandon it.
3. After N abandons start the target quest: the monster will have the predicted size.
4. `python crowns_portable.py --quest "mimic"` shows the full sequence for one quest.
   `python crowns_portable.py --diff A B` says how many draws separate two states (for calibration).
5. By hand: Dolphin → *View → Memory*, read the u16 at **0x8065AA7C** and use `--seed`.

Rules:
- **In a group the host's channel 2 is used**, and joining copies it into yours (next section).
- Don't use quests with intruders for abandons: playing solo, an intruder already present at the start uses 2
  extra draws.
- Quests with 2 targets use 4 draws.
- Abandons always move the counter by an even step, so some positions in the cycle can't be reached. The script accounts for it.

## Joining another player's quest: you take the host's counter

When a hunter joins the group of a quest in the online city, the host sends them a "member join" packet (kind 17,
`sendMemberJoinNotice`, USA 0x80378184, called from `net_session_close.cpp:302`). It carries the host's
channels 2 and 3, and the joining game writes them over its own (`lobby_net_join_notice_recv`, USA 0x80378230).
A second packet, kind 8 (`lobby_net_notice_recv`, USA 0x803774A8), does the same. So:

- **It happens as soon as you join**, before anyone departs: you don't need to start the quest.
- **You keep the host's value afterwards.** It is your channel 2 now: leaving the group doesn't restore the old
  one, and saving writes it into your save.
- **It is a shortcut.** If a friend's counter is closer to the crown you want (for example 2 abandons to go where
  you have 4), join one of their quests and you are at 2 at once. The app shows your counter ("Your counter")
  so you can tell each other the numbers, and *Host's counter…* (`--host N` on the command line) previews the
  crowns you would get with someone else's value.
- Observed in game by the author (MH3SP server, December 2026): with 4 abandons to go and a friend at 2, joining
  their quest set the count to 2 without entering the quest.

## In-game verification

- Abandoning *Big Game Hunting* advances channel 2 by exactly **2**.
- From the save with channel 2 = 49643, after 9 abandons *Big Game Hunting* gave a Great Jaggi at 119%
  (**silver crown**), as predicted.
- Live reading of Dolphin's RAM (Linux): the count drops with every abandon, without saving.

## Not verified

- If a quest has "zone" monsters (area list, order ≥32) in mode 3, it uses extra draws.
  An abandon test like the one above would reveal it.
- Recorded size = `100 * scale` in floating point: right at a threshold there is a small risk of rounding down.
  Better to aim above the threshold.
- In the online city (MH3SP) it's unclear whether the game saves by itself after a quest. The script reads
  whatever is in the save anyway.

Data: `data/mh3_pal.json` (PAL quests with their ★ level, the byte at +0x8A of each quest record in
`quest0X_eng.bin`; size tables from `em_data.rso`, thresholds from `com_data.rso`).

## Portable version (`crowns_portable.py`)

A single file to pass around: data built in, only Python 3 needed. It is generated by `app/make_portable.py` from
the same modules as the app (`crowns_core`, `dolphin_save`, `dolphin_mem`), so it gives the same results: live
reading of Dolphin's RAM, the same save search on Windows, Linux and macOS (honouring `NANDRootPath` in
`Dolphin.ini`), the European (RMHP08) and American (RMHE08) versions, and `--missing` for the crowns you don't
have yet. `--find` shows where it looked.
