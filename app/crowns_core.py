"""Crown calculation shared by the app and the command line (no GUI, no printing): returns data.

Channel 2 of ran_suu (save, slot +0x3920): every target monster that spawns uses 2 draws, the second one
decides the size. One "abandon" = a quest with 1 monster and 0% intruders, left from the base camp.
"""
import struct

MOD, MUL = 0xFF53, 0xB0
RING = 0x3920


def nxt(v):
    return ((v or 1) * MUL) % MOD


def seq(v, n):
    out = []
    for _ in range(n):
        v = nxt(v)
        out.append(v)
    return out


def distance(a, b, limit=6000):
    v = a
    for n in range(limit):
        if v == b:
            return n
        v = nxt(v)
    return None


def counter(text):
    """a channel 2 value typed by hand -> int, None if it is outside 1..65362 (the generator's values)"""
    try:
        v = int(str(text).strip())
    except ValueError:
        return None
    return v if 0 < v < MOD else None


def size_pct(v, size, table):
    if not table:
        return size
    total = sum(w for w, _, _ in table)
    pick = v % total
    acc = 0
    for w, lo, hi in table:
        acc += w
        if pick < acc:
            return size + lo + nxt(v) % (hi - lo + 1) - 100
    return size


def crown(pct, thr):
    if not thr:
        return None
    if pct >= thr['gold']:
        return 'gold'
    if pct >= thr['silver']:
        return 'silver'
    if pct <= thr['small']:
        return 'small'
    return None


REC = 0x3BC0   # guild card size records: per monster (em ID) u16 smallest, u16 largest, in %; 0 = never


def records(raw):
    """raw = 4*32 bytes from Q_UserData+REC -> {monster_id: (min, max)} of the monsters already hunted"""
    out = {}
    for i in range(1, len(raw) // 4):
        lo, hi = struct.unpack('>HH', raw[4 * i:4 * i + 4])
        if hi:
            out[i] = (lo, hi)
    return out


def have(rec, kind, thr):
    """True if the record (min, max) already holds crown `kind` ('gold' or 'small')"""
    if not rec or not thr:
        return False
    return rec[1] >= thr['gold'] if kind == 'gold' else 0 < rec[0] <= thr['small']


def channel2(block):
    return struct.unpack('>4H', block[RING:RING + 8])[2]


# Live. Channel 2 in RAM; lobby_world_block = pointer to the loaded character's Q_UserData (MEM2).
# PAL verified in game; NTSC-U derived (PAL = NTSC + 0x24C0 in .sdata), not verified.
RING2 = {'eu': 0x8065AA7C, 'us': 0x806585FC}
LWB = {'eu': 0x80796D40, 'us': 0x80796D40 - 0x24C0}


def from_block(block):
    """state from the character block of a save"""
    return {'s': channel2(block), 'rec': records(block[REC:REC + 128])}


def from_live(mem):
    """state from Dolphin's RAM (dolphin_mem.Mem), None while no character is loaded"""
    if mem.region not in RING2:
        return None
    p = mem.u32(LWB[mem.region])
    if not 0x90000000 <= p < 0x94000000 - 0x6000:
        return None                      # title screen: the channel is still 16
    raw = mem.read(p + 3, 16).split(b'\0')[0]
    if not raw:
        return None                      # block still empty: no character loaded, the counter is not theirs yet
    return {'s': mem.u16(RING2[mem.region]), 'name': raw.decode('latin-1', 'replace'),
            'rec': records(mem.read(p + REC, 128))}


def monster_ids(data):
    """monster name -> em ID, from the quests"""
    return {r['monster']: r['id'] for q in data['quests'] for r in q['rows']}


def missing(rows, rec, data):
    """drops from rows [(monster, kind, ...)] the crowns already in the records"""
    ids, thr = monster_ids(data), data['thresholds']
    return [r for r in rows if not have(rec.get(ids.get(r[0])), r[1], thr.get(r[0]))]


def timeline(s, data, kmax=200):
    """one entry per crown (gold and mini gold), nearest first: [(monster, kind, best)]"""
    rows = [(e['monster'], kind, e[kind]) for e in plan(s, data, kmax) for kind in ('gold', 'small') if e[kind]]
    rows.sort(key=lambda r: (r[2]['k'] + (1000 if r[2]['second'] else 0), r[1] != 'gold', r[0]))
    return rows


def plan(s, data, kmax=200, step=2):
    """For each monster: fewest abandons for the gold and mini gold crown, with the best quest.

    Returns [{'monster', 'gold': best|None, 'small': best|None}], best = {'k', 'quest', 'region', 'star',
    'second', 'intrude', 'pct'}; sorted by the monster with the nearest crown.
    """
    tabs, thrs = data['size_tables'], data['thresholds']
    draws = seq(s, step * (kmax + 2) + 8)
    best = {}
    for q in data['quests']:
        for ri, r in enumerate(q['rows']):
            thr = thrs.get(r['monster'])
            if not thr or r['svar'] == 0:
                continue
            t = tabs[r['svar']] if r['svar'] < len(tabs) else None
            for kind in ('gold', 'small'):
                for k in range(kmax + 1):
                    p = size_pct(draws[k * step + 2 * ri + 1], r['size'], t)
                    if crown(p, thr) == kind:
                        cand = {'k': k, 'quest': q['name'], 'quest_it': q.get('name_it', q['name']), 'region': q['region'], 'star': q.get('star'), 'second': ri > 0,
                                'intrude': q['intrude'][0], 'pct': p}
                        key = (r['monster'], kind)
                        rank = lambda c: (c['second'], c['k'], c['intrude'] > 0, c['quest'])
                        if key not in best or rank(cand) < rank(best[key]):
                            best[key] = cand
                        break
    out = []
    for m in sorted({k[0] for k in best}):
        out.append({'monster': m, 'gold': best.get((m, 'gold')), 'small': best.get((m, 'small'))})
    near = lambda e: min(x['k'] + (1000 if x['second'] else 0) for x in (e['gold'], e['small']) if x)
    return sorted(out, key=lambda e: (near(e), e['monster']))
