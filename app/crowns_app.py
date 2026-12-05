#!/usr/bin/env python3
"""MHTri crowns: for each monster, how many abandons are left before the gold and mini gold crown.

Reads channel 2 of the generator live from Dolphin's RAM, or from the save when the game isn't running.
The calculation is in crowns_core.py, shared with the command-line version.
"""
import json, os, tkinter as tk
from tkinter import ttk

import crowns_core as cc
import ui_kit

TEXT = {
    'it': {
        'monster': 'Mostro', 'result': 'Abbandoni che mancano', 'gold': 'ORO', 'small': 'ORO PICCOLA',
        'go': '0 abbandoni, puoi fare la quest',
        'now': 'ADESSO', 'n_ab': '%d abbandoni', 'one_ab': '1 abbandono', 'then': 'poi',
        'second': '2° bersaglio', 'none': '—',
        'only_missing': 'Solo le corone che non hai ancora',
        'all_have': 'Hai già tutte le corone raggiungibili da qui: togli la spunta per vedere l\'elenco completo.',
        'channel': 'Canale 2 = %d',
        'how': 'Scende di 1 per ogni quest con un solo mostro che avvii (anche se la abbandoni subito). '
               'Sale se avvii una quest con più mostri o se compare un intruso: consumano più estrazioni e puoi '
               'superare il punto giusto. Torna com\'era all\'ultimo salvataggio se ricarichi senza salvare.',
        'delta': 'Da quando hai aperto l\'app: +%d estrazioni = %d abbandoni.',
        'delta_odd': 'Da quando hai aperto l\'app: +%d estrazioni (numero dispari: è comparso un intruso?).',
        'auto_live': 'Si aggiorna dal vivo: il conto scende appena la quest si carica, senza salvare.',
        'jump': 'Salto di stato: hai caricato un altro salvataggio o sei entrato nella città di un altro giocatore?',
        'what': 'Cosa fare',
        'h1': 'Scegli il mostro e la corona. Il numero è quante quest devi abbandonare prima: poi avvia la '
              'quest indicata e il mostro avrà quella taglia.',
        'h2': 'Un abbandono: avvia una quest con un solo mostro e intrusi 0% (es. Big Game Hunting al villaggio), '
              'aspetta di essere al campo base e abbandona.',
        'h3': 'Gioca da solo: in gruppo vale il contatore di chi ospita. Oro grande e piccola esistono solo '
              'nelle quest di città 4★ e oltre.',
        'regions': {'Villaggio': 'Villaggio', 'Città': 'Città', 'Arena': 'Arena'},
    },
    'en': {
        'monster': 'Monster', 'result': 'Abandons to go', 'gold': 'GOLD', 'small': 'MINI GOLD',
        'go': '0 abandons, you can do the quest',
        'now': 'NOW', 'n_ab': '%d abandons', 'one_ab': '1 abandon', 'then': 'then',
        'second': '2nd target', 'none': '—',
        'only_missing': 'Only crowns you don\'t have yet',
        'all_have': 'You already have every crown reachable from here: untick the box to see the full list.',
        'channel': 'Channel 2 = %d',
        'how': 'Drops by 1 for every single-monster quest you start (even if you abandon it at once). '
               'Goes up if you start a quest with more monsters or an intruder shows up: they use more draws and '
               'you can overshoot. Goes back to the last save\'s value if you reload without saving.',
        'delta': 'Since you opened the app: +%d draws = %d abandons.',
        'delta_odd': 'Since you opened the app: +%d draws (odd number: did an intruder show up?).',
        'auto_live': 'Updates live: the count drops as soon as the quest loads, no need to save.',
        'jump': 'State jump: did you load another save or join another player\'s city?',
        'what': 'What to do',
        'h1': 'Pick the monster and the crown. The number is how many quests to abandon first: then start the '
              'quest shown and the monster will have that size.',
        'h2': 'One abandon: start a quest with a single monster and 0% intruders (e.g. Big Game Hunting in the '
              'village), wait for the base camp and abandon.',
        'h3': 'Play alone: in a group the host\'s counter is used. Big and mini gold only exist in City quests '
              '4★ and up.',
        'regions': {'Villaggio': 'Village', 'Città': 'City', 'Arena': 'Arena'},
    },
}


def load_data():
    for p in (ui_kit.resource('mh3_pal.json'),
              os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data', 'mh3_pal.json')):
        if os.path.exists(p):
            with open(p, encoding='utf-8') as f:
                return json.load(f)
    raise FileNotFoundError('mh3_pal.json')


class CoroneApp(ui_kit.SaveApp):
    KEY = 'crowns'
    TITLE = {'it': 'Corone di Tri', 'en': 'Tri Crowns'}
    TEXT = TEXT
    MIN_SIZE = (760, 560)

    def __init__(self):
        # earlier versions stored the settings in corone.json: move them to crowns.json
        old, new = (os.path.join(ui_kit.config_dir(), n + '.json') for n in ('corone', self.KEY))
        if os.path.exists(old) and not os.path.exists(new):
            try:
                os.replace(old, new)
            except OSError:
                pass
        self.D = load_data()
        super().__init__()

    def ab(self, k):
        return self.t('one_ab') if k == 1 else self.t('n_ab', k)

    def from_save(self, block, ctx):
        return cc.from_block(block)

    def from_live(self, mem):
        return cc.from_live(mem)

    def set_only_missing(self, on):
        self.settings['only_missing'] = on
        ui_kit.save_settings(self.KEY, self.settings)
        self._sig = None
        self.refresh(force=True)

    def render(self, parent, model, ctx):
        C = self.C
        s = model['s']
        base = self.state.get('base')
        if base is None or cc.distance(base, s) is None or cc.distance(base, s) > 400:
            jumped = base is not None
            self.state['base'] = base = s
        else:
            jumped = False

        line = ttk.Frame(parent)
        line.pack(fill='x', pady=(0, 8))
        ttk.Label(line, text=self.t('how'), style='Muted.TLabel', wraplength=760, justify='left').pack(anchor='w')
        d = cc.distance(base, s)
        if jumped or d:
            if jumped:
                msg, fg = self.t('jump'), C['bad']
            elif d % 2:
                msg, fg = self.t('delta_odd', d), C['accent']
            else:
                msg, fg = self.t('delta', d, d // 2), C['sea']
            ttk.Label(line, text=msg, font=self.F['bold'], foreground=fg).pack(anchor='w', pady=(4, 0))

        # keep the variable on the object: if it were garbage collected the checkbox would look undefined
        self._om_var = var = tk.BooleanVar(self, value=bool(self.settings.get('only_missing')))
        ttk.Checkbutton(parent, text=self.t('only_missing'), variable=var,
                        command=lambda: self.set_only_missing(var.get())).pack(anchor='w', pady=(0, 8))

        ttk.Label(parent, text=self.t('auto_live' if ctx['mode'] == 'live' else 'auto'), style='Muted.TLabel').pack(
            side='bottom', anchor='w', pady=(8, 0))
        what = self.card(parent)
        what.pack(side='bottom', fill='x', pady=(12, 0))
        ttk.Label(what, text=self.t('what'), style='H2.TLabel').pack(anchor='w', pady=(0, 4))
        for k in ('h1', 'h2', 'h3'):
            ttk.Label(what, text='•  ' + self.t(k), style='Card.TLabel', wraplength=700, justify='left').pack(
                anchor='w', pady=1)

        outer = self.card(parent, pad=1)
        outer.pack(fill='both', expand=True)
        head = ttk.Frame(outer, style='Card.TFrame', borderwidth=0)
        head.pack(fill='x')
        head.columnconfigure(0, weight=2, uniform='c')
        head.columnconfigure(1, weight=5, uniform='c')
        hs = {'style': 'CardMuted.TLabel', 'padding': (16, 10, 16, 6)}
        ttk.Label(head, text=self.t('monster').upper(), **hs).grid(row=0, column=0, sticky='w')
        ttk.Label(head, text=self.t('result').upper(), **hs).grid(row=0, column=1, sticky='w')
        tk.Frame(outer, bg=C['line'], height=1).pack(fill='x')

        area = self.scroll_area(outer, card=True)
        area.columnconfigure(0, weight=2, uniform='c')
        area.columnconfigure(1, weight=5, uniform='c')
        regions = self.t('regions')
        # one row per crown, nearest to farthest (a 2nd target counts as farther)
        rows = cc.timeline(s, self.D)
        if self.settings.get('only_missing'):
            rows = cc.missing(rows, model.get('rec') or {}, self.D)
        if not rows:
            ttk.Label(area, text=self.t('all_have'), style='Card.TLabel', wraplength=600, justify='left',
                      padding=(16, 12)).grid(row=0, column=0, columnspan=2, sticky='w')
        for i, (monster, kind, b) in enumerate(rows):
            # crown guaranteed at the next quest: gold row
            go = b['k'] == 0
            ink = {'fg': C['gold']} if go else {'fg': C['ink']}
            if i:
                tk.Frame(area, bg=C['line'], height=1).grid(row=2 * i - 1, column=0, columnspan=2, sticky='we')
            tk.Label(area, text=monster, font=self.F['bold'], bg=C['surface'], anchor='w', padx=16, pady=8,
                     **ink).grid(row=2 * i, column=0, sticky='nwe')
            right = ttk.Frame(area, style='Card.TFrame', borderwidth=0, padding=(8, 6, 16, 6))
            right.grid(row=2 * i, column=1, sticky='nsew')
            row = ttk.Frame(right, style='Card.TFrame', borderwidth=0)
            row.pack(anchor='w', fill='x', pady=1)
            lab = self.badge(row, self.t(kind), 'gold' if go else 'accent' if kind == 'gold' else 'sea')
            lab.configure(width=12)
            lab.pack(side='left')
            if go:
                tk.Label(row, text='  ' + self.t('go'), font=self.F['bold'], bg=C['surface'], **ink).pack(
                    side='left')
            else:
                ttk.Label(row, text='  ' + self.ab(b['k']), font=self.F['bold'], style='Card.TLabel').pack(
                    side='left')
            quest = b['quest_it'] if self.lang == 'it' else b['quest']
            where = '  %s%s (%s)%s  ·  %d%%' % (
                self.t('then') + ' ' if b['k'] else '', quest, regions.get(b['region'], b['region']),
                '  ·  ' + self.t('second') if b['second'] else '', b['pct'])
            if go:                       # on a second line, under the long text
                tk.Label(right, text=where.strip(), font=self.F['small'], bg=C['surface'], **ink).pack(
                    anchor='w', padx=(4, 0))
            else:
                ttk.Label(row, text=where, style='CardMuted.TLabel').pack(side='left')


if __name__ == '__main__':
    CoroneApp().mainloop()
