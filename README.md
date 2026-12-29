# MHTri crowns

An app for Monster Hunter Tri (Wii, Dolphin) that shows, for every monster, **how many quests you need to abandon
to get a gold or mini gold crown** and which quest to start next. It reads Dolphin's memory **live** while you
play; when the game isn't running it shows your last save.

![screenshot](app/docs/screenshot.png)

## Usage

1. Download the file for your system from the [*Releases*](../../releases) page and run it (nothing to install).
2. The app finds your Dolphin save by itself. If it can't, or you want to use another one, press
   **Change folder…**: Dolphin's user folder, the `Wii` folder or the folder holding the `data00` files all work.
   If the folder has several saves, pick the one to use. **Choose file…** lets you point at the file directly.
3. One row per crown, nearest first: the monster, how many abandons are left, the quest to start afterwards
   (named in the app's language, with its ★ level) and the size the monster will have. When 0 abandons are left the row turns
   gold: *0 abandons, you can do the quest*, the next quest you start is already the right one.
4. With *Only crowns you don't have yet* ticked, crowns already in your size records disappear.
5. **Compact** turns the app into a small always-on-top window to keep in a corner over Dolphin: only the next
   crown, the abandons left in big type and the quest to start. The number flashes when an abandon is
   registered, and the window turns gold at 0. ⤢ brings back the normal window; the app reopens the way you
   left it.

One abandon: a quest with a single monster and 0% intruders (e.g. *Big Game Hunting* in the village); wait for
the base camp, then abandon. In live mode the count drops right away. Every target monster that spawns uses 2
draws of channel 2 of the random number generator; the second one decides the size.

## Playing online: you take the host's counter

In a group the host's counter is used, and **as soon as you join someone's quest the game copies their counter
into yours**, even if you never depart. You keep it afterwards. So if a friend is closer to the crown you want
(say 2 abandons where you have 4), joining one of their quests takes you to 2 at once.

- At the top the app shows **Your counter**: the number to tell whoever joins your quests.
- **Host's counter…** lets you type someone else's number and shows the crowns you would get with it,
  next to your own nearest crown. When you join their quest and the counter changes, the app says so and the list
  becomes yours.
- On the command line: `python crowns_portable.py --host 51242`.

## Live or from the save

When Dolphin is running Monster Hunter Tri, the app reads the emulated RAM and refreshes 4 times per second
(at the top: *● Live from Dolphin*). It never writes to memory. Otherwise it shows the last save and switches to
live reading as soon as you start the game.
With several Dolphins open, it uses the one where the game is moving, not one that is paused or frozen.

| System | How it reads memory | Permissions |
|---|---|---|
| Linux (Flatpak too) | Dolphin's shared memory file, through `/proc/<pid>/fd` | none |
| Windows | `ReadProcessMemory` on the Dolphin process | none |
| macOS | `task_for_pid` | must be started with `sudo` from Terminal; if the system refuses, the save is used |


## Where it looks for the save

| System | Dolphin user folder |
|---|---|
| Windows | path in the registry (`HKCU\Software\Dolphin Emulator`), `%APPDATA%\Dolphin Emulator`, `Documents\Dolphin Emulator` (OneDrive too) |
| macOS | `~/Library/Application Support/Dolphin` |
| Linux | Flatpak `~/.var/app/org.DolphinEmu.dolphin-emu/data/dolphin-emu`, `~/.local/share/dolphin-emu`, `~/.dolphin-emu`, Snap |

It honours `NANDRootPath` in `Dolphin.ini`. For a portable Dolphin (`portable.txt`) use *Change folder…*.
Versions: European RMHP08 (verified in game), American RMHE08 (quests from the European version, not verified).

## Downloads

| | x86-64 | ARM64 |
|---|---|---|
| Windows 10/11 | `MHTri-crowns-windows-x64.exe` | `MHTri-crowns-windows-arm64.exe` |
| Linux (glibc 2.35+) | `MHTri-crowns-linux-x64.AppImage` | `MHTri-crowns-linux-arm64.AppImage` |

There is no ready-made macOS build;
you can run it from source (see below).
The executables are not signed. On Windows, the first time: *More info* → *Run anyway*.
On Linux: `chmod +x MHTri-crowns-linux-*.AppImage`, then double-click it (works with Flatpak Dolphin too).

## Command line

`crowns_portable.py` is the same tool without a window: one file, only Python 3 needed, same results as the app
(live reading included).

    python crowns_portable.py             crowns from now on: abandons to go, quest to start, size
    python crowns_portable.py --watch     stays open and updates live while you play
    python crowns_portable.py --missing   only the crowns you don't have yet
    python crowns_portable.py --watch --compact   only the next crown, in a few lines

`--help` lists the other options (`--quest`, `--all`, `--find`, `--save`, `--seed`...).

## From source

You need Python 3.8+ with tkinter (on Linux the `python3-tk` package):

    cd app
    python crowns_app.py

To build the executable for the system you're on: `python -m pip install pyinstaller`, then `python build.py`
(on Linux it downloads `appimagetool` and creates the AppImage). The workflow `.github/workflows/build-app.yml`
builds all four executables (Actions → *Run workflow*, or a `v*` tag, which attaches them to the release).

The app stores its settings (chosen save, character, language, filter) in `mhtri-tools/crowns.json`, in the
user's configuration folder.

## How it works

The game decides each monster's size with a random number generator that is saved together with your game.
The app computes the upcoming draws and tells you after how many abandoned quests the right size comes up.
Details, addresses and in-game verification: [research.md](research.md).

Unofficial project, not affiliated with Capcom. Monster Hunter is a trademark of Capcom.
