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
        'jump': 'Il contatore è saltato. Se sei appena entrato nella quest di un altro giocatore, adesso hai il '
                'contatore dell\'host; altrimenti hai caricato un altro salvataggio.',
        'took_host': 'Hai preso il contatore dell\'host (%d): l\'elenco qui sotto ora è il tuo.',
        'mine': 'Il tuo contatore: %d',
        'mine_tip': 'Comunicalo a chi entra nelle tue quest: entrando, il loro gioco copia il tuo.',
        'host_btn': 'Contatore dell\'host…',
        'host_title': 'Contatore dell\'host',
        'host_body': 'Quando entri nella quest di un altro giocatore, il gioco copia il suo contatore nel tuo, '
                     'subito, anche se poi non parti. Scrivi il numero che mostra la sua app ("Il tuo contatore") '
                     'per vedere le corone che avresti prendendolo.',
        'host_bad': 'Scrivi un numero da 1 a 65362.',
        'host_view': 'Anteprima col contatore dell\'host %d. Entra nella sua quest per prenderlo.',
        'host_cmp': 'Corona più vicina: tu %s, l\'host %s.',
        'host_back': 'Torna al mio',
        'ok': 'Mostra', 'cancel2': 'Annulla',
        'compact': 'Compatta',
        'c_live': 'Corone di Tri · dal vivo', 'c_save': 'Corone di Tri · dal salvataggio',
        'c_top': 'in primo piano', 'c_expand': 'Finestra normale',
        'c_ab': 'abbandoni', 'c_ab1': 'abbandono',
        'c_badge': '%s · %d MOSTRI', 'c_then': 'poi %s',
        'c_sub': '%s · %s %d%%', 'c_sub_more': '%s · %s %d%% · o un altro dei %d',
        'c_from': 'Registrato: da %d a %d', 'c_hint': 'Scende da solo a ogni abbandono',
        'c_go': 'VAI', 'c_go_title': 'Avvia ora la quest', 'c_go_more': '%s, o un altro dei %d mostri',
        'c_none': 'Hai già tutte le corone raggiungibili da qui.',
        'what': 'Cosa fare',
        'h1': 'Scegli il mostro e la corona. Il numero è quante quest devi abbandonare prima: poi avvia la '
              'quest indicata e il mostro avrà quella taglia.',
        'h2': 'Un abbandono: avvia una quest con un solo mostro e intrusi 0% (es. Big Game Hunting al villaggio), '
              'aspetta di essere al campo base e abbandona.',
        'h3': 'In gruppo vale il contatore di chi ospita: appena entri nella sua quest il gioco lo copia nel '
              'tuo, e lo tieni anche dopo. Puoi usarlo per saltare a un contatore più vicino alla corona. Oro '
              'grande e piccola esistono solo nelle quest di città 4★ e oltre.',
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
        'jump': 'The counter jumped. If you just joined another player\'s quest, you now have the host\'s '
                'counter; otherwise you loaded another save.',
        'took_host': 'You took the host\'s counter (%d): the list below is now yours.',
        'mine': 'Your counter: %d',
        'mine_tip': 'Tell it to whoever joins your quests: when they join, their game copies yours.',
        'host_btn': 'Host\'s counter…',
        'host_title': 'Host\'s counter',
        'host_body': 'When you join another player\'s quest, the game copies their counter into yours, right '
                     'away, even if you never depart. Type the number their app shows ("Your counter") to see '
                     'the crowns you would get by taking it.',
        'host_bad': 'Type a number from 1 to 65362.',
        'host_view': 'Preview with the host\'s counter %d. Join their quest to take it.',
        'host_cmp': 'Nearest crown: you %s, the host %s.',
        'host_back': 'Back to mine',
        'ok': 'Show', 'cancel2': 'Cancel',
        'compact': 'Compact',
        'c_live': 'Tri Crowns · live', 'c_save': 'Tri Crowns · from the save',
        'c_top': 'on top', 'c_expand': 'Normal window',
        'c_ab': 'abandons', 'c_ab1': 'abandon',
        'c_badge': '%s · %d MONSTERS', 'c_then': 'then %s',
        'c_sub': '%s · %s %d%%', 'c_sub_more': '%s · %s %d%% · or another of the %d',
        'c_from': 'Registered: from %d to %d', 'c_hint': 'Drops by itself with every abandon',
        'c_go': 'GO', 'c_go_title': 'Start the quest now', 'c_go_more': '%s, or another of the %d monsters',
        'c_none': 'You already have every crown reachable from here.',
        'what': 'What to do',
        'h1': 'Pick the monster and the crown. The number is how many quests to abandon first: then start the '
              'quest shown and the monster will have that size.',
        'h2': 'One abandon: start a quest with a single monster and 0% intruders (e.g. Big Game Hunting in the '
              'village), wait for the base camp and abandon.',
        'h3': 'In a group the host\'s counter is used: as soon as you join their quest the game copies it into '
              'yours, and you keep it afterwards. You can use this to jump to a counter closer to a crown. Big '
              'and mini gold only exist in City quests 4★ and up.',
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


class Compact(tk.Toplevel):
    """Small always-on-top window: only the next crown, to keep in a corner over Dolphin."""

    def __init__(self, app):
        super().__init__(app)
        self.app, C = app, app.C
        self.title(app.TITLE[app.lang])
        self.resizable(False, False)
        self.minsize(380, 0)
        self.attributes('-topmost', True)
        self.protocol('WM_DELETE_WINDOW', app.compact_off)
        fam = app.F['base'].actual('family')
        size = app.F['base'].actual('size')
        self.f_num = ui_kit.tkfont.Font(family=fam, size=size + 30, weight='bold')
        self.f_go = ui_kit.tkfont.Font(family=fam, size=size + 20, weight='bold')
        self.configure(bg=C['line'])
        self.inner = tk.Frame(self, bg=C['surface'])
        self.inner.pack(fill='both', expand=True, padx=1, pady=1)
        bar = tk.Frame(self.inner, bg=C['sunk'])
        bar.pack(fill='x')
        self.dot = tk.Label(bar, text='●', bg=C['sunk'], fg=C['ok'], font=app.F['small'])
        self.dot.pack(side='left', padx=(10, 4), pady=4)
        self.status = tk.Label(bar, bg=C['sunk'], fg=C['muted'], font=app.F['small'])
        self.status.pack(side='left')
        self.expand = tk.Button(bar, text='⤢', command=app.compact_off, relief='flat', bd=0, cursor='hand2',
                                bg=C['sunk'], fg=C['muted'], activebackground=C['line'], activeforeground=C['ink'],
                                font=app.F['bold'], padx=8)
        self.expand.pack(side='right')
        self.top = tk.Label(bar, bg=C['sunk'], fg=C['sea'], font=app.F['small'])
        self.top.pack(side='right', padx=4)
        self.body = tk.Frame(self.inner, bg=C['surface'])
        self.body.pack(fill='both', expand=True, padx=14, pady=(10, 12))
        self.left = tk.Frame(self.body, bg=C['surface'], width=96)
        self.left.pack(side='left', fill='y')
        self.num = tk.Label(self.left, font=self.f_num, bg=C['surface'])
        self.num.pack()
        self.unit = tk.Label(self.left, font=app.F['bold'], bg=C['surface'])
        self.unit.pack()
        self.right = tk.Frame(self.body, bg=C['surface'])
        self.right.pack(side='left', fill='both', expand=True, padx=(14, 0))
        self.badge = tk.Label(self.right, font=app.F['badge'], padx=7, pady=1)
        self.badge.pack(anchor='w')
        self.l1 = tk.Label(self.right, font=app.F['bold'], bg=C['surface'], justify='left', anchor='w',
                           wraplength=230)
        self.l1.pack(anchor='w', pady=(4, 0))
        self.l2 = tk.Label(self.right, font=app.F['small'], bg=C['surface'], justify='left', anchor='w',
                           wraplength=230)
        self.l2.pack(anchor='w')
        self.l3 = tk.Label(self.right, font=app.F['small'], bg=C['surface'], justify='left', anchor='w')
        self.l3.pack(anchor='w', pady=(2, 0))
        self.prev = None
        self.last = None
        pos = app.settings.get('compact_pos')
        if pos:
            self.geometry(pos)

    def paint(self, bg, widgets):
        for w in widgets:
            w.configure(bg=bg)

    def show(self, rows, live):
        """rows = the app's crowns from the real counter, nearest first"""
        app, C, t = self.app, self.app.C, self.app.t
        self.title(app.TITLE[app.lang])
        self.status.configure(text=t('c_live' if live else 'c_save'))
        self.dot.configure(fg=C['ok'] if live else C['muted'])
        self.top.configure(text=t('c_top'))
        if not rows:
            self.prev = None
            self._plain(C)
            self.num.configure(text='—', fg=C['muted'])
            self.unit.configure(text='')
            self.badge.pack_forget()
            self.l1.configure(text=t('c_none'), fg=C['ink'])
            self.l2.configure(text='')
            self.l3.configure(text='')
            return
        monster, kind, b = rows[0]
        k = b['k']
        same = [r for r in rows if r[2]['k'] == k and r[1] == kind and r[2]['second'] == b['second']]
        n = len(same)
        quest = b['quest_it'] if app.lang == 'it' else b['quest']
        where = app.t('regions').get(b['region'], b['region']) + (' %d★' % b['star'] if b.get('star') else '')
        if self.prev is not None and k < self.prev:
            self.last = (self.prev, k)
            flash = k > 0
            if flash:                    # a short white flash on the number, then back to gold
                self.after(450, lambda: self.num.configure(fg=C['gold']))
        else:
            flash = False
        if self.prev is not None and k > self.prev:
            self.last = None
        self.prev = k
        if k == 0:                       # gold window: start the quest now
            gold, ink = C['gold'], C['bg']
            self.paint(gold, (self.inner, self.body, self.left, self.right, self.num, self.unit, self.l1, self.l2,
                              self.l3))
            self.num.configure(text=t('c_go'), font=self.f_go, fg=ink)
            self.unit.configure(text=app.ab(0), fg=ink)
            self.badge.pack_forget()
            self.l1.configure(text=t('c_go_title'), fg=ink)
            self.l2.configure(text='%s · %s' % (quest, where), fg=ink, font=app.F['bold'])
            self.l3.configure(text=t('c_go_more', '%s %s' % (monster, t(kind).lower()), n) if n > 1 else
                              '%s %s · %d%%' % (monster, t(kind).lower(), b['pct']), fg=ink)
            return
        self._plain(C)
        self.num.configure(text=str(k), font=self.f_num, fg=C['ink'] if flash else C['gold'])
        self.unit.configure(text=t('c_ab1' if k == 1 else 'c_ab'), fg=C['gold'])
        self.badge.configure(text=t('c_badge', t(kind), n) if n > 1 else t(kind),
                             fg=C['accent'] if kind == 'gold' else C['sea'],
                             bg=C['accent_soft'] if kind == 'gold' else C['sea_soft'])
        self.badge.pack(anchor='w', before=self.l1)
        self.l1.configure(text=t('c_then', quest), fg=C['ink'])
        self.l2.configure(text=(t('c_sub_more', where, monster, b['pct'], n) if n > 1 else
                                t('c_sub', where, monster, b['pct'])), fg=C['muted'], font=app.F['small'])
        self.l3.configure(text=t('c_from', *self.last) if self.last else t('c_hint'),
                          fg=C['ok'] if self.last else C['muted'])

    def _plain(self, C):
        self.paint(C['surface'], (self.inner, self.body, self.left, self.right, self.num, self.unit, self.l1,
                                  self.l2, self.l3))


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

    def compact_on(self):
        self.settings['compact'] = True
        ui_kit.save_settings(self.KEY, self.settings)
        if not getattr(self, 'compact', None):
            self.compact = Compact(self)
        self.withdraw()
        self._sig = None
        self.refresh(force=True)

    def compact_off(self):
        c = getattr(self, 'compact', None)
        if c:
            self.settings['compact_pos'] = '+%d+%d' % (c.winfo_rootx(), c.winfo_rooty())
            c.destroy()
            self.compact = None
        self.settings['compact'] = False
        ui_kit.save_settings(self.KEY, self.settings)
        self.deiconify()
        self.lift()

    def start(self):
        super().start()
        if self.settings.get('compact') and not getattr(self, 'compact', None):
            self.compact_on()

    def set_host(self, v):
        self.state['host'] = v
        self._sig = None
        self.refresh(force=True)
        if self.mem:                     # live: the next tick redraws
            self._sig = None

    def host_dialog(self):
        C = self.C
        w = tk.Toplevel(self, bg=C['bg'])
        w.title(self.t('host_title'))
        w.transient(self)
        f = ttk.Frame(w, padding=18)
        f.pack(fill='both', expand=True)
        ttk.Label(f, text=self.t('host_title'), font=self.F['h2']).pack(anchor='w')
        ttk.Label(f, text=self.t('host_body'), wraplength=460, justify='left').pack(anchor='w', pady=(6, 10))
        var = tk.StringVar(w, value=str(self.state.get('host') or ''))
        ent = ttk.Entry(f, textvariable=var, width=12)
        ent.pack(anchor='w')
        err = ttk.Label(f, text='', foreground=C['bad'], wraplength=460)
        err.pack(anchor='w', pady=(6, 0))

        def ok(_=None):
            v = cc.counter(var.get())
            if v is None:
                err.configure(text=self.t('host_bad'))
                return
            w.destroy()
            self.set_host(v)
        btns = ttk.Frame(f)
        btns.pack(fill='x', pady=(12, 0))
        ttk.Button(btns, text=self.t('cancel2'), command=w.destroy).pack(side='right')
        ttk.Button(btns, text=self.t('ok'), style='Accent.TButton', command=ok).pack(side='right', padx=8)
        w.bind('<Return>', ok)
        w.bind('<Escape>', lambda e: w.destroy())
        w.update_idletasks()
        w.geometry('+%d+%d' % (self.winfo_rootx() + 40, self.winfo_rooty() + 60))
        ent.focus_set()
        w.grab_set()

    def nearest(self, rows):
        if not rows:
            return self.t('none')
        monster, kind, b = rows[0]
        return '%s %s (%s)' % (monster, self.t(kind).lower(), self.ab(b['k']))

    def render(self, parent, model, ctx):
        C = self.C
        s = model['s']
        base = self.state.get('base')
        if base is None or cc.distance(base, s) is None or cc.distance(base, s) > 400:
            jumped = base is not None
            self.state['base'] = base = s
        else:
            jumped = False
        host = self.state.get('host')
        took = False
        if host is not None and host == s:      # joined the host's quest: the preview has become the real thing
            took = True
            self.state['host'] = host = None
            self.state['took'] = s
            self.state['base'] = base = s
        elif self.state.get('took') not in (None, s):
            self.state['took'] = None
        took = self.state.get('took') == s

        top = ttk.Frame(parent)
        top.pack(fill='x', pady=(0, 6))
        ttk.Button(top, text=self.t('host_btn'), command=self.host_dialog).pack(side='right')
        ttk.Button(top, text=self.t('compact'), command=self.compact_on).pack(side='right', padx=(0, 8))
        ttk.Label(top, text=self.t('mine', s), font=self.F['bold']).pack(side='left')
        ttk.Label(top, text='   ' + self.t('mine_tip'), style='Muted.TLabel').pack(side='left')

        line = ttk.Frame(parent)
        line.pack(fill='x', pady=(0, 8))
        ttk.Label(line, text=self.t('how'), style='Muted.TLabel', wraplength=760, justify='left').pack(anchor='w')
        d = cc.distance(base, s)
        if jumped or d or took:
            if took:
                msg, fg = self.t('took_host', s), C['ok']
            elif jumped:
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
        def crowns(v):
            r = cc.timeline(v, self.D)
            return cc.missing(r, model.get('rec') or {}, self.D) if self.settings.get('only_missing') else r
        rows = crowns(s if host is None else host)
        if getattr(self, 'compact', None):
            self.compact.show(rows if host is None else crowns(s), ctx['mode'] == 'live')
        if host is not None:
            ban = self.card(parent, pad=12)
            ban.configure(highlightbackground=C['accent'], highlightcolor=C['accent'])
            ban.pack(fill='x', pady=(0, 8), before=outer)
            ttk.Button(ban, text=self.t('host_back'), command=lambda: self.set_host(None)).pack(side='right')
            ttk.Label(ban, text=self.t('host_view', host), font=self.F['bold'], foreground=C['accent'],
                      style='Card.TLabel').pack(anchor='w')
            ttk.Label(ban, text=self.t('host_cmp', self.nearest(crowns(s)), self.nearest(rows)),
                      style='Card.TLabel').pack(anchor='w')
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
            where = '  %s%s (%s%s)%s  ·  %d%%' % (
                self.t('then') + ' ' if b['k'] else '', quest, regions.get(b['region'], b['region']),
                ' %d★' % b['star'] if b.get('star') else '',
                '  ·  ' + self.t('second') if b['second'] else '', b['pct'])
            if go:                       # on a second line, under the long text
                tk.Label(right, text=where.strip(), font=self.F['small'], bg=C['surface'], **ink).pack(
                    anchor='w', padx=(4, 0))
            else:
                ttk.Label(row, text=where, style='CardMuted.TLabel').pack(side='left')


if __name__ == '__main__':
    CoroneApp().mainloop()
