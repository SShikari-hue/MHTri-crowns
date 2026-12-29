#!/usr/bin/env python3
"""MHTri crowns - how many quests to abandon for a gold or mini gold crown in Monster Hunter Tri.

Command-line twin of the app: same calculation, same live reading of Dolphin's RAM, same save search.
Works on Windows, Linux and macOS, with Dolphin (Flatpak, installed or portable), for the European (RMHP08)
and North American (RMHE08) versions. Only Python 3 is needed.

  python crowns_portable.py                 crowns from now on: abandons to go, quest to start, size
  python crowns_portable.py --watch         stays open and updates live while you play
  python crowns_portable.py --missing       only the crowns you don't have yet
  python crowns_portable.py --watch --compact   only the next crown, in a few lines (a small terminal)
  python crowns_portable.py --quest mimic   full sequence for one quest
  python crowns_portable.py --all           table of every quest
  python crowns_portable.py --find          lists the saves found and which one is used
  python crowns_portable.py --host 51242    preview with another player's counter (the number their tool
                                            shows as "Your counter"): joining their quest copies it into yours
  python crowns_portable.py --seed 12345    uses a value read by hand (Dolphin: View > Memory, u16 at
                                            0x8065AA7C on the European version, 0x806585FC on the American one)

Source: if Dolphin is running the game, its RAM is read live (macOS: run it with sudo); otherwise the latest
save. --save FILE or --dolphin FOLDER choose the save, --no-live ignores the running game.

How it works: the game saves the state of its random number generator. Channel 2 only decides the size of
target monsters: every target that spawns uses 2 draws (the second one decides the size). One abandon = start
a quest with a single monster and 0% intruders, wait for the base camp, abandon.
"""
import argparse, json, os, sys, time

import crowns_core as cc
import dolphin_mem as dm
import dolphin_save as ds

DATA = None          # the portable file fills this in; from source it is read from ../data/mh3_pal.json
REGION_NAME = {'Villaggio': 'Village', 'Città': 'City', 'Arena': 'Arena'}
HOW = ('The count drops by 1 for every single-monster quest you start (even if you abandon it at once). '
       'It goes up if you start a quest with more monsters or an intruder shows up: they use more draws and '
       'you can overshoot. It goes back to the last save\'s value if you reload without saving.')
WHAT = ['Pick the monster and the crown. The number is how many quests to abandon first: then start the '
        'quest shown and the monster will have that size.',
        'One abandon: start a quest with a single monster and 0% intruders (e.g. Big Game Hunting in the '
        'village), wait for the base camp and abandon.',
        'In a group the host\'s counter is used: as soon as you join their quest the game copies it into '
        'yours, and you keep it afterwards. You can use this to jump to a counter closer to a crown. Big and '
        'mini gold only exist in City quests 4 stars and up.']
JUMP = ('The counter jumped. If you just joined another player\'s quest, you now have the host\'s counter; '
        'otherwise you loaded another save.')


def data():
    global DATA
    if DATA is None:
        here = os.path.dirname(os.path.abspath(__file__))
        with open(os.path.join(here, '..', 'data', 'mh3_pal.json'), encoding='utf-8') as f:
            DATA = json.load(f)
    return DATA


# ---------------------------------------------------------------- terminal

class Ink:
    """ANSI colours when writing to a terminal (Windows 10+ too), plain text otherwise."""
    def __init__(self):
        self.on = sys.stdout.isatty() and not os.environ.get('NO_COLOR')
        if self.on and os.name == 'nt':
            os.system('')                    # turns on ANSI sequences in the Windows console

    def __call__(self, text, code):
        return '\033[%sm%s\033[0m' % (code, text) if self.on else text


INK = Ink()
GOLD, SEA, DIM, BOLD, RED, GREEN = '1;33', '36', '2', '1', '31', '32'


def wrap(text, width=96, indent=''):
    out, line = [], indent
    for w in text.split():
        if len(line) + len(w) + 1 > width and line.strip():
            out.append(line.rstrip())
            line = indent
        line += w + ' '
    out.append(line.rstrip())
    return '\n'.join(out)


def clear():
    if sys.stdout.isatty():
        os.system('cls') if os.name == 'nt' else print('\033[2J\033[H', end='')


# ---------------------------------------------------------------- where the state comes from

class Source:
    """Live RAM if Dolphin is running the game, otherwise a save file."""

    def __init__(self, a):
        self.a, self.mem, self.path, self.mac_denied = a, None, None, False

    def attach(self):
        if self.a.no_live or self.a.save or self.a.dolphin:
            return None
        try:
            self.mem = dm.attach()
        except PermissionError:
            self.mem, self.mac_denied = None, True
        except Exception:
            self.mem = None
        return self.mem

    def pick_save(self):
        a = self.a
        if a.save:
            return a.save
        saves = ds.find_saves_in(a.dolphin) if a.dolphin else ds.find_saves()
        return saves[0]['path'] if saves else None

    def read(self):
        """(state, description) or (None, reason)"""
        if self.mem and not self.mem.alive():
            self.mem.close()
            self.mem = None
        if self.mem is None:
            self.attach()
        if self.mem:
            st = cc.from_live(self.mem)
            label = 'Live from Dolphin (%s)' % self.mem.game.decode()
            if st is None:
                return None, label + ': load your character.'
            st['source'], st['region'] = label, self.mem.region
            return st, label
        self.path = self.pick_save()
        if not self.path:
            where = [self.a.dolphin] if self.a.dolphin else ds.dolphin_user_dirs()
            return None, ('No Monster Hunter Tri save found. Looked in:\n  ' + '\n  '.join(where) +
                          '\nUse --dolphin FOLDER, --save FILE or --seed VALUE.')
        try:
            info = ds.read_file(self.path)
        except (OSError, ValueError) as e:
            return None, 'Cannot read %s (%s).' % (self.path, e)
        slots = [s for s, _ in info['chars']]
        slot = self.a.slot if self.a.slot in slots else info['current']
        st = cc.from_block(ds.slot_block(info['data'], slot))
        st['name'] = dict(info['chars']).get(slot, '')
        st['source'] = 'Save file %s (read at %s)' % (self.path, time.strftime('%H:%M:%S'))
        st['region'] = ds.region_of(self.path)
        st['checksum_ok'] = info['checksum_ok']
        return st, st['source']

    def notes(self, st):
        n = []
        if not self.mem and not st.get('manual') and not (self.a.no_live or self.a.save or self.a.dolphin):
            n.append('macOS does not allow reading Dolphin\'s memory: for live reading run this with sudo. '
                     'Showing the last save.' if self.mac_denied else
                     'Dolphin is not running Monster Hunter Tri: showing the last save. '
                     'With --watch it switches to live reading as soon as you start the game.')
        if st.get('checksum_ok') is False:
            n.append('Warning: the save checksum is not valid.')
        if st.get('region') == 'us':
            n.append('North American version: memory addresses and quest data come from the European version, '
                     'not verified.')
        if st.get('region') == 'jp':
            n.append('Japanese version: not supported, the data may be wrong.')
        return n


# ---------------------------------------------------------------- output

def abandons(k):
    return '1 abandon' if k == 1 else '%d abandons' % k


def nearest(rows):
    if not rows:
        return '-'
    monster, kind, b = rows[0]
    return '%s %s (%s)' % (monster, 'gold' if kind == 'gold' else 'mini gold', abandons(b['k']))


def compact(st, a, src):
    """the app's compact window: only the next crown"""
    D = data()
    rows = cc.timeline(st['s'], D, a.max)
    if a.monster:
        rows = [r for r in rows if a.monster.lower() in r[0].lower()]
    if a.missing:
        rows = cc.missing(rows, st.get('rec') or {}, D)
    how = 'entered by hand' if st.get('manual') else 'live' if src.mem else 'from the save'
    print(INK('● Tri Crowns · ' + how, GREEN if src.mem and not st.get('manual') else DIM) +
          INK('   counter %d' % st['s'], DIM))
    if not rows:
        print('You already have every crown reachable from here.')
        return
    monster, kind, b = rows[0]
    n = sum(1 for r in rows if r[2]['k'] == b['k'] and r[1] == kind and r[2]['second'] == b['second'])
    label = 'GOLD' if kind == 'gold' else 'MINI GOLD'
    where = '%s (%s%s)' % (b['quest'], REGION_NAME.get(b['region'], b['region']),
                           ' %d★' % b['star'] if b.get('star') else '')
    more = ' · or another of the %d' % n if n > 1 else ''
    if b['k'] == 0:
        print(INK('GO  start the quest now: %s' % where, GOLD))
        print(INK('    %s %s %d%%%s' % (monster, label.lower(), b['pct'], more), GOLD))
    else:
        print(INK('%3d' % b['k'], GOLD) + '  %s  %s' % (INK(label + (' · %d monsters' % n if n > 1 else ''),
                                                              GOLD if kind == 'gold' else SEA),
                                                          INK(abandons(b['k']), BOLD)))
        print('     then %s  ·  %s %d%%%s' % (where, monster, b['pct'], INK(more, DIM)))


def show(st, a, src, delta=None):
    if getattr(a, 'compact', False):
        if delta:
            print(INK(delta[0], delta[1]))
        return compact(st, a, src)
    D = data()
    s = st['s']
    who = ('  ·  ' + st['name']) if st.get('name') else ''
    print(INK('● ' + st['source'], GREEN if src.mem else DIM) + who)
    print(INK('Your counter: %d' % s, BOLD) +
          INK('   tell it to whoever joins your quests: when they join, their game copies yours.', DIM))
    for n in src.notes(st):
        print(INK(wrap(n), RED if 'Warning' in n else DIM))
    print()
    print(INK(wrap(HOW), DIM))
    if delta:
        print(INK(delta[0], delta[1]))
    print()

    def crowns(v):
        r = cc.timeline(v, D, a.max)
        if a.monster:
            r = [x for x in r if a.monster.lower() in x[0].lower()]
        return cc.missing(r, st.get('rec') or {}, D) if a.missing else r
    host = getattr(a, 'host_v', None)
    rows = crowns(s if host is None else host)
    if host is not None:
        print(INK('Preview with the host\'s counter %d. Join their quest to take it.' % host, GOLD))
        print('Nearest crown: you %s, the host %s.' % (nearest(crowns(s)), nearest(rows)))
        print()
    print(INK('%-15s %-10s %s' % ('MONSTER', 'CROWN', 'ABANDONS TO GO'), DIM))
    if not rows:
        print('You already have every crown reachable from here' +
              (' (drop --missing to see the full list).' if a.missing else '.'))
    for monster, kind, b in rows:
        label = 'GOLD' if kind == 'gold' else 'MINI GOLD'
        where = '%s (%s%s)%s  ·  %d%%' % (b['quest'], REGION_NAME.get(b['region'], b['region']),
                                         ' %d★' % b['star'] if b.get('star') else '',
                                         '  ·  2nd target' if b['second'] else '', b['pct'])
        if b['k'] == 0:
            print(INK('%-15s %-10s %s' % (monster, label, '0 abandons, you can do the quest'), GOLD))
            print(INK('%-26s %s' % ('', where), GOLD))
        else:
            print('%s %s %s  %s' % (INK('%-15s' % monster, BOLD),
                                       INK('%-10s' % label, GOLD if kind == 'gold' else SEA),
                                       INK('%-13s' % abandons(b['k']), BOLD), INK('then ' + where, DIM)))
    print()
    print(INK('What to do', BOLD))
    for w in WHAT:
        print(wrap(w, indent='  • ').replace('\n  • ', '\n    '))


def quest_detail(s, a):
    D = data()
    tabs, thrs = D['size_tables'], D['thresholds']
    found = False
    for q in D['quests']:
        if a.quest.lower() not in q['name'].lower():
            continue
        for ri, r in enumerate(q['rows']):
            found = True
            thr = thrs.get(r['monster'])
            t = tabs[r['svar']] if r['svar'] < len(tabs) else None
            draws = cc.seq(s, 2 * (a.max + 2) + 8)
            print('\n%s (%s %d★) - %s, target %d, intruders %d%%' % (
                q['name'], REGION_NAME.get(q['region'], q['region']), q.get('star', 0), r['monster'], ri + 1,
                q['intrude'][0]))
            for k in range(a.max + 1):
                p = cc.size_pct(draws[2 * k + 2 * ri + 1], r['size'], t)
                c = cc.crown(p, thr)
                name = {'gold': 'GOLD', 'silver': 'silver', 'small': 'MINI GOLD'}.get(c, '')
                print('  after %3d abandons: %3d%% %s' % (k, p, INK(name, GOLD if c in ('gold', 'small') else DIM)))
    if not found:
        print('No quest with that name.')


def full_table(s, a):
    D = data()
    tabs, thrs = D['size_tables'], D['thresholds']
    draws = cc.seq(s, 2 * (a.max + 2) + 8)
    print('%-34s %-8s %2s %-14s %4s %6s %6s %9s %9s' % ('quest', 'where', '★', 'monster', 'now', 'gold',
                                                        'silver', 'mini gold', 'intruders'))
    for q in D['quests']:
        for ri, r in enumerate(q['rows']):
            thr = thrs.get(r['monster'])
            if not thr or r['svar'] == 0 or (a.monster and a.monster.lower() not in r['monster'].lower()):
                continue
            t = tabs[r['svar']] if r['svar'] < len(tabs) else None
            first = {}
            for k in range(a.max + 1):
                c = cc.crown(cc.size_pct(draws[2 * k + 2 * ri + 1], r['size'], t), thr)
                if c and c not in first:
                    first[c] = k
            if not first:
                continue
            f = lambda c: str(first[c]) if c in first else '-'
            now = cc.size_pct(draws[2 * ri + 1], r['size'], t)
            print('%-34s %-8s %2s %-14s %3d%% %6s %6s %9s %8d%%' % (
                q['name'][:34], REGION_NAME.get(q['region'], q['region']), q.get('star', ''), r['monster'], now,
                f('gold'),
                f('silver'), f('small'), q['intrude'][0]))


def find(a):
    dirs = [a.dolphin] if a.dolphin else ds.dolphin_user_dirs()
    print('Dolphin folders checked:')
    for d in dirs:
        print('  %s %s' % ('[yes]' if os.path.isdir(d) else '[no] ', d))
    saves = ds.find_saves_in(a.dolphin) if a.dolphin else ds.find_saves()
    print('Saves found (the first one is used):' if saves else 'No save found.')
    for e in saves:
        print('  %s  %s  %s' % (ds.fmt_time(e['mtime']), e['region'], e['path']))
    try:
        mem = dm.attach()
    except PermissionError:
        mem = None
        print('Live reading: not allowed (macOS: run with sudo).')
    else:
        print('Live reading: %s' % ('Dolphin is running %s' % mem.game.decode() if mem else
                                    'Dolphin is not running Monster Hunter Tri'))


def watch(a, src):
    base = last = None
    while True:
        st, msg = src.read()
        key = (st['s'], st.get('name'), repr(st.get('rec')), st['source'].split(' (read at')[0]) if st else msg
        if key != last:
            last = key
            clear()
            if not st:
                print(msg)
            else:
                d = cc.distance(base, st['s']) if base is not None else 0
                delta = None
                if getattr(a, 'host_v', None) == st['s']:   # joined the host's quest
                    a.host_v = None
                    delta = ('You took the host\'s counter (%d): the list below is now yours.' % st['s'], GREEN)
                    base = st['s']
                elif base is None or d is None or d > 400:
                    if base is not None:
                        delta = (JUMP, RED)
                    base = st['s']
                elif d:
                    delta = (('Since you started: +%d draws (odd number: did an intruder show up?).' % d, GOLD)
                             if d % 2 else ('Since you started: +%d draws = %d abandons.' % (d, d // 2), SEA))
                show(st, a, src, delta)
                if not a.compact:
                    print(INK('\n' + ('Updates live: the count drops as soon as the quest loads, no need to save.'
                                      if src.mem else 'Updates every time you save in game.') +
                              '  Ctrl+C to quit.', DIM), flush=True)
        time.sleep(0.25 if src.mem else 1)


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(errors='replace')
        except Exception:
            pass
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--watch', action='store_true', help='stay open and update live while you play')
    ap.add_argument('--compact', action='store_true', help='only the next crown (like the app\'s compact window)')
    ap.add_argument('--missing', action='store_true', help='only the crowns you don\'t have yet')
    ap.add_argument('--monster', help='only this monster (English name, or part of it)')
    ap.add_argument('--quest', help='full sequence for the quests whose name contains this')
    ap.add_argument('--all', action='store_true', help='table of every quest')
    ap.add_argument('--find', action='store_true', help='list the saves found and the live status')
    ap.add_argument('--save', help='save file to use (data00..data05)')
    ap.add_argument('--dolphin', help='folder to search for saves (Dolphin user folder, Wii folder...)')
    ap.add_argument('--slot', type=int, choices=(0, 1, 2), help='character in the save file')
    ap.add_argument('--no-live', action='store_true', help='ignore the running game, use the save')
    ap.add_argument('--seed', type=int, help='channel 2 value read by hand')
    ap.add_argument('--host', metavar='N', help='preview with another player\'s counter (1-65362): '
                    'joining their quest copies it into yours')
    ap.add_argument('--diff', nargs=2, type=int, metavar=('A', 'B'), help='draws between two values')
    ap.add_argument('--max', type=int, default=200, help='how many abandons to look ahead (default 200)')
    a = ap.parse_args(argv)
    a.host_v = None
    if a.host is not None:
        a.host_v = cc.counter(a.host)
        if a.host_v is None:
            sys.exit('--host: type a number from 1 to 65362.')

    if a.diff:
        d = cc.distance(*a.diff)
        print('from %d to %d: %s' % (a.diff[0], a.diff[1], '%d draws' % d if d is not None else 'not reachable'))
        return
    if a.find:
        return find(a)
    src = Source(a)
    if a.watch and a.seed is None:
        try:
            watch(a, src)
        except KeyboardInterrupt:
            pass
        return
    if a.seed is not None:
        st = {'s': a.seed, 'source': 'Channel 2 = %d (entered by hand)' % a.seed, 'manual': True}
    else:
        st, msg = src.read()
        if not st:
            sys.exit(msg)
    if a.quest:
        quest_detail(st['s'], a)
    elif a.all:
        full_table(st['s'], a)
    else:
        show(st, a, src)


if __name__ == '__main__':
    main()
