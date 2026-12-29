#!/usr/bin/env python3
"""MHTri crowns: for each monster, how many abandons are left before the gold and mini gold crown.

Reads channel 2 of the generator live from Dolphin's RAM, or from the save when the game isn't running.
The calculation is in crowns_core.py, shared with the command-line version.
"""
import json, os, time, tkinter as tk
from tkinter import ttk

import crowns_core as cc
import ui_kit

TEXT = {
    'it': {
        'monster': 'Mostro', 'result': 'Abbandoni che mancano', 'gold': 'ORO', 'small': 'ORO PICCOLA',
        'now': 'ADESSO', 'n_ab': '%d abbandoni', 'one_ab': '1 abbandono', 'then': 'poi',
        'second': '2° bersaglio', 'none': '—',
        'only_missing': 'Solo le corone che non hai ancora',
        'all_have': 'Hai già tutte le corone raggiungibili da qui: togli la spunta per vedere l\'elenco completo.',
        'delta_odd': 'Da quando hai aperto l\'app: +%d estrazioni (numero dispari: è comparso un intruso?).',
        'auto_live': 'Si aggiorna dal vivo: il conto scende appena la quest si carica, senza salvare.',
        'jump': 'Il contatore è saltato. Se sei appena entrato nella quest di un altro giocatore, adesso hai il '
                'contatore dell\'host; altrimenti hai caricato un altro salvataggio.',
        'took_host': 'Hai preso il contatore dell\'host (%d): l\'elenco qui sotto ora è il tuo.',
        'mine': 'Il tuo contatore: %d',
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
        'next': 'PROSSIMA CORONA', 'go_short': 'puoi farla', 'quest_col': 'Quest da avviare',
        'n_together': '%d mostri insieme', 'n_more': '+ altri %d',
        'pick_one': 'Dopo %d abbandoni, una qualunque di queste quest ti dà la corona. Scegli quella del mostro che vuoi:',
        'pick_one_now': 'La prossima quest che avvii è quella giusta: scegli una di queste.',
        'then_one': 'Poi avvia %s (%s): il mostro avrà il %d%%.',
        'now_one': 'Avvia ora %s (%s): il mostro avrà il %d%%.',
        'second_note': 'È il 2° bersaglio della quest.',
        'registered': 'Abbandono registrato alle %s: da %d a %d',
        'hero_hint': 'Il numero scende da solo a ogni abbandono.',
        'bar_hint': 'Barra piena = corona vicina',
        'help': 'Come funziona',
        'hp1': ('Il numero grande', 'è quante quest devi abbandonare. Poi avvia la quest indicata: il mostro avrà la taglia della corona.'),
        'hp2': ('Un abbandono:', 'avvia una quest con un solo mostro e intrusi 0% (es. Big Game Hunting al villaggio), aspetta il campo base e abbandona.'),
        'hp3': ('Se il numero sale', 'hai avviato una quest con più mostri o è comparso un intruso. Se ricarichi senza salvare torna com\'era.'),
        'hp4': ('Online:', 'entrando nella quest di un altro giocatore prendi il suo contatore, e lo tieni anche dopo. Usa «Contatore dell\'host…» per vedere prima cosa ti conviene; il tuo contatore è in basso, da dire a chi entra nelle tue quest.'),
        'hp_note': 'Oro e oro piccola esistono solo nelle quest di città da 4★ in su. Con la spunta «Solo le corone che non hai ancora» spariscono quelle già nei tuoi record di taglia. «Compatta» lascia solo la prossima corona in una finestrella sempre in primo piano.',
        'hp_ok': 'Ho capito',
        'regions': {'Villaggio': 'Villaggio', 'Città': 'Città', 'Arena': 'Arena'},
    },
    'en': {
        'monster': 'Monster', 'result': 'Abandons to go', 'gold': 'GOLD', 'small': 'MINI GOLD',
        'now': 'NOW', 'n_ab': '%d abandons', 'one_ab': '1 abandon', 'then': 'then',
        'second': '2nd target', 'none': '—',
        'only_missing': 'Only crowns you don\'t have yet',
        'all_have': 'You already have every crown reachable from here: untick the box to see the full list.',
        'delta_odd': 'Since you opened the app: +%d draws (odd number: did an intruder show up?).',
        'auto_live': 'Updates live: the count drops as soon as the quest loads, no need to save.',
        'jump': 'The counter jumped. If you just joined another player\'s quest, you now have the host\'s '
                'counter; otherwise you loaded another save.',
        'took_host': 'You took the host\'s counter (%d): the list below is now yours.',
        'mine': 'Your counter: %d',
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
        'next': 'NEXT CROWN', 'go_short': 'do it now', 'quest_col': 'Quest to start',
        'n_together': '%d monsters at once', 'n_more': '+ %d more',
        'pick_one': 'After %d abandons, any of these quests gives you the crown. Pick the one with the monster you want:',
        'pick_one_now': 'The next quest you start is the right one: pick one of these.',
        'then_one': 'Then start %s (%s): the monster will be %d%%.',
        'now_one': 'Start %s (%s) now: the monster will be %d%%.',
        'second_note': 'It is the quest\'s 2nd target.',
        'registered': 'Abandon registered at %s: from %d to %d',
        'hero_hint': 'The number drops by itself with every abandon.',
        'bar_hint': 'Full bar = crown close',
        'help': 'How it works',
        'hp1': ('The big number', 'is how many quests to abandon. Then start the quest shown: the monster will have the crown size.'),
        'hp2': ('One abandon:', 'start a quest with a single monster and 0% intruders (e.g. Big Game Hunting in the village), wait for the base camp and abandon.'),
        'hp3': ('If the number goes up', 'you started a quest with more monsters or an intruder showed up. Reload without saving and it goes back.'),
        'hp4': ('Online:', 'joining another player\'s quest gives you their counter, and you keep it afterwards. Use «Host\'s counter…» to see first whether it helps; your own counter is at the bottom, to tell whoever joins your quests.'),
        'hp_note': 'Gold and mini gold only exist in City quests 4★ and up. With «Only crowns you don\'t have yet» ticked, crowns already in your size records disappear. «Compact» leaves only the next crown in a small always-on-top window.',
        'hp_ok': 'Got it',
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

    def _build(self):
        super()._build()
        fam = self.F['base'].actual('family')
        size = self.F['base'].actual('size')
        self.f_hero = ui_kit.tkfont.Font(family=fam, size=size + 40, weight='bold')
        self.f_hero_go = ui_kit.tkfont.Font(family=fam, size=size + 22, weight='bold')
        top = self.h1.master
        btns = ttk.Frame(top)
        btns.grid(row=0, column=1, sticky='e', padx=(0, 8))
        self.compact_btn = ttk.Button(btns, text=self.t('compact'), command=self.compact_on)
        self.compact_btn.pack(side='left')
        self.help_btn = ttk.Button(btns, text='?', width=3, command=self.help_dialog)
        self.help_btn.pack(side='left', padx=(8, 0))
        self._width = None
        self.bind('<Configure>', self._resized, add='+')

    def _resized(self, e):
        # the hero's quest labels wrap to the window: redraw when the width really changes
        if e.widget is not self or (self._width and abs(e.width - self._width) < 40):
            return
        first = self._width is None
        self._width = e.width
        if not first:
            if getattr(self, '_rs', None):
                self.after_cancel(self._rs)
            self._rs = self.after(200, lambda: self.refresh(force=True))

    def _lang_changed(self, _=None):
        super()._lang_changed(_)
        self.compact_btn.configure(text=self.t('compact'))

    def help_dialog(self):
        C, F, t = self.C, self.F, self.t
        w = tk.Toplevel(self, bg=C['bg'])
        w.title(t('help'))
        w.transient(self)
        f = tk.Frame(w, bg=C['surface'], padx=22, pady=18)
        f.pack(fill='both', expand=True, padx=12, pady=12)
        tk.Label(f, text=t('help'), font=F['h2'], bg=C['surface'], fg=C['ink']).pack(anchor='w', pady=(0, 10))
        grid = tk.Frame(f, bg=C['surface'])
        grid.pack(fill='x')
        for i, key in enumerate(('hp1', 'hp2', 'hp3', 'hp4')):
            head, body = t(key)
            tk.Label(grid, text=str(i + 1), font=F['badge'], bg=C['gold_soft'], fg=C['gold'], width=2).grid(
                row=i, column=0, sticky='n', pady=5)
            line = tk.Frame(grid, bg=C['surface'])
            line.grid(row=i, column=1, sticky='w', padx=(10, 0), pady=4)
            tk.Label(line, text=head + ' ' + body, font=F['base'], bg=C['surface'], fg=C['ink'], wraplength=440,
                     justify='left').pack(anchor='w')
        tk.Label(f, text=t('hp_note'), font=F['small'], bg=C['sunk'], fg=C['muted'], wraplength=460,
                 justify='left', padx=12, pady=10).pack(fill='x', pady=(12, 12))

        def close(_=None):
            self.settings['help_seen'] = True
            ui_kit.save_settings(self.KEY, self.settings)
            w.destroy()
        ttk.Button(f, text=t('hp_ok'), style='Accent.TButton', command=close).pack(anchor='w')
        w.protocol('WM_DELETE_WINDOW', close)
        w.bind('<Escape>', close)
        w.bind('<Return>', close)
        w.update_idletasks()
        w.geometry('+%d+%d' % (self.winfo_rootx() + 60, self.winfo_rooty() + 60))
        w.grab_set()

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
        elif not self.settings.get('help_seen') and not getattr(self, '_help_shown', False):
            self._help_shown = True                  # first start: the explanations once
            self.after(600, self.help_dialog)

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
        C, F, t = self.C, self.F, self.t
        s = model['s']
        base = self.state.get('base')
        if base is None or cc.distance(base, s) is None or cc.distance(base, s) > 400:
            jumped = base is not None
            self.state['base'] = base = s
        else:
            jumped = False
        host = self.state.get('host')
        if host is not None and host == s:      # joined the host's quest: the preview has become the real thing
            self.state['host'] = host = None
            self.state['took'] = s
            self.state['base'] = base = s
        elif self.state.get('took') not in (None, s):
            self.state['took'] = None
        took = self.state.get('took') == s
        d = cc.distance(base, s)

        def crowns(v):
            r = cc.timeline(v, self.D)
            return cc.missing(r, model.get('rec') or {}, self.D) if self.settings.get('only_missing') else r
        mine = crowns(s)
        rows = mine if host is None else crowns(host)
        if getattr(self, 'compact', None):
            self.compact.show(mine, ctx['mode'] == 'live')

        # the next crown's abandons, to say "registered: from 10 to 9"
        if host is None and mine:
            k = mine[0][2]['k']
            prev = self.state.get('hk')
            if prev is not None and k < prev and not jumped and not took:
                self.state['hlast'] = (prev, k, time.strftime('%H:%M'))
            elif prev is not None and k != prev:
                self.state['hlast'] = None
            self.state['hk'] = k

        # status bar (bottom): your counter, the host's counter, how it updates
        bar = tk.Frame(parent, bg=C['surface'], highlightthickness=1, highlightbackground=C['line'])
        bar.pack(side='bottom', fill='x', pady=(12, 0))
        tk.Label(bar, text=t('mine', s), font=F['bold'], bg=C['surface'], fg=C['ink']).pack(
            side='left', padx=(14, 10), pady=8)
        ttk.Button(bar, text=t('host_btn'), command=self.host_dialog).pack(side='left', pady=6)
        tk.Label(bar, text=t('auto_live' if ctx['mode'] == 'live' else 'auto'), font=F['small'], bg=C['surface'],
                 fg=C['muted']).pack(side='right', padx=14)

        if host is not None:
            ban = self.card(parent, pad=12)
            ban.configure(highlightbackground=C['accent'], highlightcolor=C['accent'])
            ban.pack(fill='x', pady=(0, 10))
            ttk.Button(ban, text=t('host_back'), command=lambda: self.set_host(None)).pack(side='right')
            ttk.Label(ban, text=t('host_view', host), font=F['bold'], foreground=C['accent'],
                      style='Card.TLabel').pack(anchor='w')
            ttk.Label(ban, text=t('host_cmp', self.nearest(mine), self.nearest(rows)),
                      style='Card.TLabel').pack(anchor='w')

        # the line under the hero: what just happened to the counter
        if took:
            msg, fg = t('took_host', s), C['ok']
        elif jumped:
            msg, fg = t('jump'), C['bad']
        elif d and d % 2:
            msg, fg = t('delta_odd', d), C['accent']
        elif host is None and self.state.get('hlast'):
            a, b2, when = self.state['hlast']
            msg, fg = t('registered', when, a, b2), C['ok']
        else:
            msg, fg = t('hero_hint'), C['muted']
        self.hero(parent, rows, msg, fg)

        line = ttk.Frame(parent)
        line.pack(fill='x', pady=(12, 8))
        # keep the variable on the object: if it were garbage collected the checkbox would look undefined
        self._om_var = var = tk.BooleanVar(self, value=bool(self.settings.get('only_missing')))
        ttk.Checkbutton(line, text=t('only_missing'), variable=var,
                        command=lambda: self.set_only_missing(var.get())).pack(side='left')
        ttk.Label(line, text=t('bar_hint'), style='Muted.TLabel').pack(side='right')

        self.table(parent, rows)

    def hero(self, parent, rows, msg, fg):
        """the big card at the top: the next crown"""
        C, F, t = self.C, self.F, self.t
        card = tk.Frame(parent, bg=C['surface'], highlightthickness=1, highlightbackground=C['line'])
        card.pack(fill='x')
        if not rows:
            tk.Label(card, text=t('all_have'), font=F['bold'], bg=C['surface'], fg=C['ink'], wraplength=640,
                     justify='left', padx=20, pady=18).pack(anchor='w')
            return
        monster, kind, b = rows[0]
        k = b['k']
        same = [r for r in rows if r[2]['k'] == k and r[1] == kind and r[2]['second'] == b['second']]
        left = tk.Frame(card, bg=C['gold_soft'], width=190, height=self.f_hero.metrics('linespace') + 70)
        left.pack(side='left', fill='y')
        left.pack_propagate(False)
        box = tk.Frame(left, bg=C['gold_soft'])
        box.place(relx=0.5, rely=0.5, anchor='center')
        tk.Label(box, text=t('next'), font=F['badge'], bg=C['gold_soft'], fg=C['gold']).pack()
        tk.Label(box, text=str(k) if k else t('c_go'), font=self.f_hero if k else self.f_hero_go,
                 bg=C['gold_soft'], fg=C['gold']).pack()
        tk.Label(box, text=(t('c_ab1') if k == 1 else t('c_ab')) if k else t('go_short'), font=F['bold'],
                 bg=C['gold_soft'], fg=C['gold']).pack()
        right = tk.Frame(card, bg=C['surface'])
        right.pack(side='left', fill='both', expand=True, padx=20, pady=16)
        head = tk.Frame(right, bg=C['surface'])
        head.pack(anchor='w', fill='x')
        self.badge(head, t(kind), 'accent' if kind == 'gold' else 'sea').pack(side='left')
        title = t('n_together', len(same)) if len(same) > 1 else monster
        tk.Label(head, text='  ' + title, font=F['h2'], bg=C['surface'], fg=C['ink']).pack(side='left')
        if len(same) > 1:
            text = t('pick_one', k) if k else t('pick_one_now')
        else:
            q = b['quest_it'] if self.lang == 'it' else b['quest']
            text = t('then_one' if k else 'now_one', q, self.where(b), b['pct'])
        if b['second']:
            text += '  ' + t('second_note')
        tk.Label(right, text=text, font=F['base'], bg=C['surface'], fg=C['muted'], wraplength=560,
                 justify='left').pack(anchor='w', pady=(8, 6))
        if len(same) > 1:
            chips = tk.Frame(right, bg=C['surface'])
            chips.pack(anchor='w', fill='x')
            room = max(320, self.winfo_width() - 40 - 190 - 40 - 20)     # window - margins - number - padding
            shown = same[:6]
            texts = []
            for m, _, bb in shown:
                q = bb['quest_it'] if self.lang == 'it' else bb['quest']
                texts.append('%s · %s%s' % (m, q, ' %d★' % bb['star'] if bb.get('star') else ''))
            more = t('n_more', len(same) - len(shown)) if len(same) > len(shown) else None
            row, used = None, room
            for i, text in enumerate(texts + ([more] if more else [])):
                w = F['small'].measure(text) + 16 + 6
                if row is None or used + w > room:
                    row = tk.Frame(chips, bg=C['surface'])
                    row.pack(anchor='w', pady=2)
                    used = 0
                used += w
                if more and i == len(texts):
                    tk.Label(row, text=text, font=F['small'], bg=C['surface'], fg=C['muted'], padx=4).pack(
                        side='left')
                else:
                    tk.Label(row, text=text, font=F['small'], bg=C['sunk'], fg=C['ink'], padx=8, pady=3).pack(
                        side='left', padx=(0, 6))
        tk.Label(right, text=msg, font=F['small'], bg=C['surface'], fg=fg, wraplength=560, justify='left').pack(
            anchor='w', pady=(8, 0))

    def where(self, b):
        r = self.t('regions').get(b['region'], b['region'])
        return r + (' %d★' % b['star'] if b.get('star') else '')

    def table(self, parent, rows):
        """one row per monster: mini gold and gold side by side, with a bar that fills as the crown gets closer"""
        C, F, t = self.C, self.F, self.t
        per = {}
        for monster, kind, b in rows:
            per.setdefault(monster, {})[kind] = b
        order = sorted(per, key=lambda m: (min(x['k'] + (1000 if x['second'] else 0) for x in per[m].values()), m))

        outer = self.card(parent, pad=1)
        outer.pack(fill='both', expand=True)
        widths = (2, 2, 2, 4)
        head = tk.Frame(outer, bg=C['surface'])
        head.pack(fill='x')
        for c, (key, w) in enumerate(zip(('monster', 'small', 'gold', 'quest_col'), widths)):
            head.columnconfigure(c, weight=w, uniform='t')
            tk.Label(head, text=t(key).upper(), font=F['badge'], bg=C['surface'], fg=C['muted'], anchor='w').grid(
                row=0, column=c, sticky='we', padx=(16 if c == 0 else 6, 6), pady=(9, 7))
        tk.Frame(outer, bg=C['line'], height=1).pack(fill='x')
        area = self.scroll_area(outer, card=True)
        for c, w in enumerate(widths):
            area.columnconfigure(c, weight=w, uniform='t')
        for i, m in enumerate(order):
            e = per[m]
            near = min(e.values(), key=lambda x: (x['second'], x['k']))
            if i:
                tk.Frame(area, bg=C['sunk'], height=1).grid(row=2 * i - 1, column=0, columnspan=4, sticky='we')
            gold_now = near['k'] == 0
            tk.Label(area, text=m, font=F['bold'], bg=C['surface'], fg=C['gold'] if gold_now else C['ink'],
                     anchor='w').grid(row=2 * i, column=0, sticky='we', padx=(16, 6), pady=7)
            for c, kind in ((1, 'small'), (2, 'gold')):
                self.cell(area, e.get(kind), kind).grid(row=2 * i, column=c, sticky='we', padx=6, pady=7)
            q = near['quest_it'] if self.lang == 'it' else near['quest']
            sub = '%s · %s' % (self.where(near), ' / '.join('%d%%' % e[x]['pct'] for x in ('small', 'gold') if x in e))
            other = [e[x] for x in ('small', 'gold') if x in e and e[x] is not near and e[x]['quest'] != near['quest']]
            if other:
                o = other[0]
                sub = '%s · %d%%  ·  %s: %s' % (self.where(near), near['pct'], t('gold' if o is e.get('gold') else
                                                 'small').lower(), o['quest_it'] if self.lang == 'it' else o['quest'])
            if near['second']:
                sub += '  ·  ' + t('second')
            qf = tk.Frame(area, bg=C['surface'])
            qf.grid(row=2 * i, column=3, sticky='we', padx=(6, 16), pady=5)
            tk.Label(qf, text=q, font=F['base'], bg=C['surface'], fg=C['gold'] if gold_now else C['ink'],
                     anchor='w').pack(fill='x')
            tk.Label(qf, text=sub, font=F['small'], bg=C['surface'], fg=C['muted'], anchor='w').pack(fill='x')

    def cell(self, parent, b, kind):
        C, F = self.C, self.F
        f = tk.Frame(parent, bg=C['surface'])
        if not b:
            tk.Label(f, text=self.t('none'), font=F['base'], bg=C['surface'], fg=C['muted'], anchor='w').pack(
                fill='x')
            return f
        k = b['k']
        tint = C['accent'] if kind == 'gold' else C['sea']
        if k == 0:
            text, fg = self.t('go_short'), C['gold']
        else:
            text, fg = self.ab(k), tint if k <= 15 else C['ink'] if k <= 60 else C['muted']
        tk.Label(f, text=text, font=F['bold'], bg=C['surface'], fg=fg, anchor='w').pack(fill='x')
        track = tk.Frame(f, bg=C['sunk'], height=5, width=120)
        track.pack(anchor='w', pady=(3, 0))
        track.pack_propagate(False)
        fill = tk.Frame(track, bg=C['gold'] if k == 0 else tint, height=5)
        fill.place(x=0, y=0, relheight=1, relwidth=max(0.06, 1 - k / 100.0))
        return f

if __name__ == '__main__':
    CoroneApp().mainloop()
