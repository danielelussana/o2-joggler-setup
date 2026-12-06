#!/usr/bin/python3
# Barra touch in alto (finestra dock: matchbox la riserva e ridimensiona le app sotto).
import configparser, ctypes, json, os, pwd, re, signal, subprocess, time, tkinter as tk

H = os.path.expanduser("~")
WALLPAPER = H + "/.local/share/wallpapers/wallpaper.png"
BACKLIGHT = "/sys/class/backlight/openframe-bl/"

# ---- risparmio schermo: i valori si cambiano in ~/joggler.conf ----
CONFIG = H + "/joggler.conf"
# predefiniti, usati se il file manca o una voce non e' valida (tempi in secondi)
NIGHT_FROM, NIGHT_TO = (19, 0), (9, 30)
DAY_BRIGHT, DAY_DIM = 32, 8
DAY_DIM_AFTER, DAY_OFF_AFTER = 120, 600
NIGHT_BRIGHT, NIGHT_OFF_AFTER = 16, 60


def hhmm(text):
    h, m = (int(x) for x in text.split(":"))
    if not (0 <= h < 24 and 0 <= m < 60):
        raise ValueError(text)
    return h, m


def level(text):
    v = int(text)
    if not 1 <= v <= 32:       # mai 0: lo schermo resterebbe buio anche in uso
        raise ValueError(text)
    return v


def seconds(text):
    v = int(text)
    if v != 0 and v < 10:      # 0 = mai; sotto i 10 s lo schermo sarebbe inutilizzabile
        raise ValueError(text)
    return v


SETTINGS = {  # nome variabile: (sezione, voce, conversione)
    "NIGHT_FROM": ("orari", "inizio_notte", hhmm),
    "NIGHT_TO": ("orari", "fine_notte", hhmm),
    "DAY_BRIGHT": ("giorno", "luminosita", level),
    "DAY_DIM": ("giorno", "luminosita_attenuata", level),
    "DAY_DIM_AFTER": ("giorno", "attenua_dopo", seconds),
    "DAY_OFF_AFTER": ("giorno", "spegni_dopo", seconds),
    "NIGHT_BRIGHT": ("notte", "luminosita", level),
    "NIGHT_OFF_AFTER": ("notte", "spegni_dopo", seconds),
}
DEFAULTS = {name: globals()[name] for name in SETTINGS}
config_stamp = None


def load_config():
    """Rilegge il file solo se e' cambiato: le modifiche valgono senza riavviare."""
    global config_stamp
    try:
        stamp = os.stat(CONFIG).st_mtime_ns
    except OSError:
        stamp = 0
    if stamp == config_stamp:
        return
    config_stamp = stamp
    ini = configparser.ConfigParser(inline_comment_prefixes=("#", ";"), interpolation=None)
    try:
        ini.read(CONFIG, encoding="utf-8")
    except (configparser.Error, UnicodeError) as e:
        print("joggler.conf non leggibile, uso i predefiniti:", e, flush=True)
        ini = configparser.ConfigParser()
    for name, (section, key, convert) in SETTINGS.items():
        value = DEFAULTS[name]
        if ini.has_option(section, key):
            try:
                value = convert(ini.get(section, key).strip())
            except ValueError:
                print("joggler.conf: valore non valido per [%s] %s" % (section, key), flush=True)
        globals()[name] = value
STREAM_OFF = "/tmp/joggler-stream.off"   # se esiste, .xinitrc non avvia lo stream
BG, BG_RUN, BG_ACT, BG_WARN = "#333", "#1f5f8b", "#666", "#a33"
BG_FRONT = "#4d4d4d"   # applicazione in primo piano
FONT, BIG = ("DejaVu Sans", 12), ("DejaVu Sans", 20, "bold")

APPS = {  # chiave: (etichetta, processo, comando)
    "stream":    ("Stream", "mpv", None),
    "browser":   ("Browser", "joggler-browser", H + "/bin/joggler-browser"),
    "terminale": ("Terminale", "xterm", "xterm -fa DejaVuSansMono -fs 14"),
    "tastiera":  ("Tastiera", "matchbox-keyboa", "matchbox-keyboard"),
    "photoframe": ("Photoframe", "photoframe.py", H + "/bin/photoframe.py"),
}
WMCLASS = {"stream": "mpv", "browser": "joggler-browser", "terminale": "xterm", "tastiera": "keyboard",
           "photoframe": "photoframe"}

TERM_FILE = H + "/.config/joggler-term"
TERM_COLORS = (  # nome, sfondo, testo
    ("Chiaro", "#ffffff", "#000000"),
    ("Scuro", "#000000", "#e6e6e6"),
    ("Verde", "#000000", "#33ff66"),
    ("Ambra", "#000000", "#ffb000"),
    ("Blu", "#06285c", "#ffffff"),
    ("Solarized", "#002b36", "#93a1a1"),
)


def terminal_command():
    try:
        with open(TERM_FILE, encoding="utf-8") as f:
            chosen = f.read().strip()
    except OSError:
        chosen = ""
    for name, bg, fg in TERM_COLORS:
        if name == chosen:
            return APPS["terminale"][2] + " -bg '%s' -fg '%s' -cr '%s'" % (bg, fg, fg)
    return APPS["terminale"][2]

root = tk.Tk()
root.attributes("-type", "dock")
root.geometry("800x56+0+0")
hidden = {}        # finestre minimizzate: id -> classe
syswin = None      # finestra "Sistema"
buttons = {}


def out(*cmd):
    return subprocess.run(cmd, capture_output=True, text=True).stdout


def run(cmd):
    subprocess.Popen(cmd, shell=True, start_new_session=True)


def pids(proc):
    return [int(p) for p in out("pgrep", "-x", proc).split()]


def windows():
    """Finestre mappate, dalla piu' bassa alla piu' alta: (id, classe, tipo, pid)."""
    res = []
    ids = re.findall(r"0x[0-9a-f]+", out("xprop", "-root", "_NET_CLIENT_LIST_STACKING"))
    for w in ids:
        info = out("xprop", "-id", w, "WM_CLASS", "_NET_WM_WINDOW_TYPE", "_NET_WM_PID")
        cls = re.search(r"WM_CLASS\(STRING\) = (.*)", info)
        pid = re.search(r"_NET_WM_PID\(CARDINAL\) = (\d+)", info)
        kind = ("dock" if "TYPE_DOCK" in info else "toolbar" if "TYPE_TOOLBAR" in info
                else "desktop" if "TYPE_DESKTOP" in info else "app")
        res.append((w, cls.group(1).lower() if cls else "", kind, int(pid.group(1)) if pid else 0))
    return res


def app_windows():
    return [w for w in windows() if w[2] == "app"]


def front():
    w = app_windows()
    return w[-1][1] if w else ""


def stream_enabled():
    return not os.path.exists(STREAM_OFF)


def stream_off():
    open(STREAM_OFF, "w").close()
    run("pkill -x mpv")


def stream_on():
    if os.path.exists(STREAM_OFF):
        os.remove(STREAM_OFF)


def minimize_all(keep=""):
    for wid, cls, kind, _ in app_windows():
        if "jogglersys" in cls or (keep and keep in cls) or "mpv" in cls:
            continue
        hidden[wid] = cls
        subprocess.run(["xdotool", "windowunmap", wid])


def restore(key):
    found = False
    for wid, cls in list(hidden.items()):
        if WMCLASS[key] in cls:
            del hidden[wid]
            found |= subprocess.run(["xdotool", "windowmap", wid]).returncode == 0
    for wid, cls, _, _ in app_windows():
        if WMCLASS[key] in cls:
            subprocess.run(["xdotool", "windowactivate", wid])
            found = True
    return found


def forget(key):
    for wid, cls in list(hidden.items()):
        if WMCLASS[key] in cls:
            del hidden[wid]


def close_app(key):
    if key == "stream":
        stream_off()
    else:
        run("pkill -x " + APPS[key][1])
    forget(key)


def close_sys():
    global syswin
    if syswin is None:
        return False
    hide_keyboard()
    syswin.destroy()
    syswin = None
    return True


def press(key):
    close_sys()
    label, proc, cmd = APPS[key]
    if key == "tastiera":                      # sta sopra le app: semplice acceso/spento
        if pids(proc):
            close_app(key)
        else:
            run(cmd)
    elif key == "stream":
        other = front() and "mpv" not in front()
        if stream_enabled() and not other:
            stream_off()
        else:
            minimize_all()
            stream_on()
    elif pids(proc):
        if WMCLASS[key] in front():            # in primo piano: ripremuto = chiudi
            close_app(key)
        else:                                  # minimizzata o dietro: riportala davanti
            stream_off()
            if not restore(key):
                close_app(key)
    else:
        forget(key)
        stream_off()
        run(terminal_command() if key == "terminale" else cmd)
    root.after(700, refresh_once)


def desktop():
    close_sys()
    run("pkill -x matchbox-keyboa")
    stream_off()
    minimize_all()
    root.after(700, refresh_once)


def calibra():
    close_sys()
    stream_off()
    global calibrating
    calibrating = True
    root.withdraw()  # il calibratore deve avere tutto lo schermo
    p = subprocess.Popen([H + "/bin/calibra"])
    def wait():
        global calibrating
        if p.poll() is None:
            root.after(300, wait)
        else:
            calibrating = False
            root.deiconify()
    wait()


# ---------------- finestra Sistema ----------------

def big_button(parent, text, command, bg=BG):
    b = tk.Button(parent, text=text, font=BIG, bg=bg, fg="white", activebackground=BG_ACT,
                  activeforeground="white", bd=0, highlightthickness=0, command=command)
    return b


def confirm_button(parent, text, command):
    # primo tap arma, secondo tap entro 3 s esegue
    b = big_button(parent, text, None)
    armed = [False]
    def reset():
        armed[0] = False
        if b.winfo_exists():
            b.config(text=text, bg=BG, activebackground=BG_ACT)
    def tap():
        if armed[0]:
            command()
            return
        armed[0] = True
        b.config(text=text + ": tocca ancora", bg=BG_WARN, activebackground=BG_WARN)
        b.after(3000, reset)
    b.config(command=tap)
    return b


def clear(win):
    for c in win.winfo_children():
        c.destroy()


def system_menu():
    hide_keyboard()
    clear(syswin)
    # griglia a due colonne: tasti larghi; Riavvia e Spegni in fondo, lontani dagli altri
    cells = (
        (big_button(syswin, "Applicazioni", task_manager), 0, 0, 1),
        (big_button(syswin, "Spegni schermo", lambda: (close_sys(), screen_off())), 0, 1, 1),
        (big_button(syswin, "Pagina iniziale\ndel browser", edit_homepage, BG_RUN), 1, 0, 1),
        (big_button(syswin, "Indirizzo\ndello stream", edit_stream, BG_RUN), 1, 1, 1),
        (big_button(syswin, "Rete Wi-Fi", wifi_menu, BG_RUN), 2, 0, 1),
        (big_button(syswin, "Calibra touch", calibra), 2, 1, 1),
        (big_button(syswin, "Password utente", change_password, BG_RUN), 3, 0, 1),
        (big_button(syswin, "Colori terminale", terminal_colors, BG_RUN), 3, 1, 1),
        (confirm_button(syswin, "Riavvia", lambda: run("sudo -n reboot")), 4, 0, 1),
        (confirm_button(syswin, "Spegni", lambda: run("sudo -n poweroff")), 4, 1, 1),
    )
    for b, row, col, span in cells:
        b.config(wraplength=380 * span)
        b.config(pady=0)
        b.grid(row=row, column=col, columnspan=span, sticky="nsew", padx=8,
               pady=(18, 4) if row == 4 else 3)
    for c in (0, 1):
        syswin.columnconfigure(c, weight=1, uniform="s")
    for r in range(5):
        syswin.rowconfigure(r, weight=1, uniform="" if r == 4 else "r")


# ---------------- impostazioni: password e terminale ----------------

def change_password():
    def first(new):
        if len(new) < 6:
            return "Almeno 6 caratteri"
        def second(again):
            if again != new:
                return "Le due password non coincidono"
            r = subprocess.run(["sudo", "-n", "chpasswd"], text=True, capture_output=True,
                               input="%s:%s\n" % (pwd.getpwuid(os.getuid()).pw_name, new))
            message_page("Password cambiata" if r.returncode == 0 else "Cambio password non riuscito",
                         system_menu)
        text_page("Ripeti la nuova password", "", second, system_menu, secret=True)
    text_page("Nuova password di " + pwd.getpwuid(os.getuid()).pw_name, "", first, system_menu,
              secret=True)


def terminal_colors():
    page = new_page()
    grid = tk.Frame(page, bg="black")
    grid.pack(fill="both", expand=True, padx=4, pady=4)
    def choose(name):
        save_file(TERM_FILE, name + "\n")
        if pids("xterm"):                        # i colori valgono dal prossimo avvio
            message_page("Colori salvati: chiudi e riapri il terminale", system_menu)
        else:
            close_sys()
            press("terminale")
    for i, (name, bg, fg) in enumerate(TERM_COLORS):
        b = big_button(grid, name, lambda n=name: choose(n), bg)
        b.config(fg=fg, activebackground=bg, activeforeground=fg, highlightthickness=2,
                 highlightbackground="#888")
        b.grid(row=i // 2, column=i % 2, sticky="nsew", padx=6, pady=6)
    for c in (0, 1):
        grid.columnconfigure(c, weight=1, uniform="t")
    for r in range(3):
        grid.rowconfigure(r, weight=1, uniform="t")
    big_button(page, "Indietro", system_menu).pack(fill="x", padx=10, pady=6, ipady=12)


# ---------------- impostazioni: indirizzi e Wi-Fi ----------------

HOMEPAGE_FILE = H + "/.config/netsurf/Choices"
STREAM_FILE = H + "/.config/joggler-stream.url"
WIFI_HELPER = ["sudo", "-n", "/usr/local/sbin/joggler-wifi"]
keyboard_shown = False


def show_keyboard():
    global keyboard_shown
    keyboard_shown = True
    if not pids("matchbox-keyboa"):
        run("matchbox-keyboard")


def hide_keyboard():
    global keyboard_shown
    if keyboard_shown:
        keyboard_shown = False
        run("pkill -x matchbox-keyboa")


def new_page():
    """Svuota la finestra Sistema e azzera la griglia del menu."""
    hide_keyboard()
    clear(syswin)
    for c in range(2):
        syswin.columnconfigure(c, weight=0, uniform="")
    for r in range(6):
        syswin.rowconfigure(r, weight=0, uniform="")
    page = tk.Frame(syswin, bg="black")
    page.grid(row=0, column=0, sticky="nsew")
    syswin.columnconfigure(0, weight=1)
    syswin.rowconfigure(0, weight=1)
    return page


def text_page(title, value, on_save, back, secret=False):
    """Campo di testo in alto (sotto resta posto per la tastiera)."""
    page = new_page()
    msg = tk.Label(page, text=title, font=("DejaVu Sans", 15), bg="black", fg="white")
    msg.pack(fill="x", pady=(4, 2))
    entry = tk.Entry(page, font=("DejaVu Sans", 18), show="*" if secret else "")
    entry.insert(0, value)
    entry.pack(fill="x", padx=8, ipady=6)
    row = tk.Frame(page, bg="black")
    row.pack(fill="x", padx=8, pady=6)
    def save():
        error = on_save(entry.get())
        if error:
            msg.config(text=error, fg="#f66")
    keys = [("Annulla", back, BG), ("Cancella", lambda: entry.delete(0, "end"), BG)]
    if secret:
        keys.append(("Mostra", lambda: entry.config(show="" if entry.cget("show") else "*"), BG))
    keys.append(("Salva", save, BG_RUN))
    for i, (label, fn, bg) in enumerate(keys):
        b = big_button(row, label, fn, bg)
        b.config(font=("DejaVu Sans", 16, "bold"))
        row.columnconfigure(i, weight=1, uniform="k")
        b.grid(row=0, column=i, sticky="nsew", padx=3, ipady=8)
    entry.bind("<Return>", lambda e: save())
    show_keyboard()
    def focus():
        if entry.winfo_exists():
            entry.focus_force()
            entry.icursor("end")
    entry.after(900, focus)


def message_page(text, back=None):
    page = new_page()
    tk.Label(page, text=text, font=BIG, bg="black", fg="white", wraplength=740).pack(expand=True)
    if back:
        big_button(page, "Indietro", back).pack(fill="x", padx=60, pady=12, ipady=18)


def valid_url(text):
    return re.fullmatch(r"https?://[^\s/]+\S*", text) is not None


def save_file(path, content):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path + ".new", "w", encoding="utf-8") as f:
        f.write(content)
    os.replace(path + ".new", path)


def read_lines(path):
    try:
        with open(path, encoding="utf-8") as f:
            return f.read().splitlines()
    except OSError:
        return []


def edit_stream():
    def save(text):
        text = text.strip()
        if not valid_url(text):
            return "L'indirizzo deve iniziare con http:// o https://"
        save_file(STREAM_FILE, text + "\n")
        run("pkill -x mpv")                      # .xinitrc rilegge l'indirizzo
        system_menu()
    text_page("Indirizzo dello stream", "".join(read_lines(STREAM_FILE)[:1]) or "http://",
              save, system_menu)


def edit_homepage():
    current = next((l.split(":", 1)[1] for l in read_lines(HOMEPAGE_FILE)
                    if l.startswith("homepage_url:")), "http://")
    def save(text):
        text = text.strip()
        if not valid_url(text):
            return "L'indirizzo deve iniziare con http:// o https://"
        def write():
            lines = [l for l in read_lines(HOMEPAGE_FILE) if not l.startswith("homepage_url:")]
            save_file(HOMEPAGE_FILE, "\n".join(["homepage_url:" + text] + lines) + "\n")
        if pids("joggler-browser"):                # chiuso prima, per non farsi sovrascrivere
            close_app("browser")
            root.after(1500, write)
        else:
            write()
        system_menu()
    text_page("Prima pagina del browser", current, save, system_menu)


def wifi_call(action, request, done):
    """Esegue l'helper senza bloccare l'interfaccia. La password passa solo da stdin."""
    p = subprocess.Popen(WIFI_HELPER + [action], stdin=subprocess.PIPE,
                         stdout=subprocess.PIPE, text=True, start_new_session=True)
    if request is not None:
        p.stdin.write(json.dumps(request))
    p.stdin.close()
    win = syswin
    def wait():
        if p.poll() is None:
            root.after(500, wait)
            return
        try:
            result = json.loads(p.stdout.read())
        except ValueError:
            result = None
        if syswin is win and win is not None:    # ignorato se la finestra e' stata chiusa
            done(result)
    wait()


def wifi_menu():
    message_page("Lettura delle reti...", system_menu)
    def done(names):
        if names is None:
            message_page("Impossibile leggere la configurazione Wi-Fi", system_menu)
            return
        page = new_page()
        for slot, label in (("primary", "Rete principale"), ("fallback", "Rete di riserva")):
            big_button(page, "%s\n%s" % (label, names[slot]), lambda slot=slot: wifi_scan(slot),
                       BG_RUN).pack(fill="both", expand=True, padx=30, pady=10)
        big_button(page, "Indietro", system_menu).pack(fill="x", padx=30, pady=10, ipady=14)
    wifi_call("status", None, done)


def wifi_scan(slot):
    message_page("Ricerca delle reti...", wifi_menu)
    wifi_call("scan", None, lambda nets: wifi_list(slot, nets or [], 0))


def wifi_list(slot, nets, number):
    page = new_page()
    per = 6
    number = number if number * per < len(nets) else 0
    grid = tk.Frame(page, bg="black")
    grid.pack(fill="both", expand=True, padx=4, pady=4)
    for c in (0, 1):
        grid.columnconfigure(c, weight=1, uniform="w")
    for r in range(3):
        grid.rowconfigure(r, weight=1, uniform="w")
    for i, net in enumerate(nets[number * per:(number + 1) * per]):
        b = big_button(grid, "%s\n%d dBm" % (net["ssid"][:22], net["signal"]),
                       lambda s=net["ssid"]: wifi_password(slot, s))
        b.config(font=("DejaVu Sans", 15, "bold"))
        b.grid(row=i // 2, column=i % 2, sticky="nsew", padx=4, pady=4)
    if not nets:
        tk.Label(grid, text="Nessuna rete trovata", font=BIG, bg="black", fg="white").grid(
            row=1, column=0, columnspan=2)
    nav = tk.Frame(page, bg="black")
    nav.pack(fill="x", padx=4, pady=6)
    keys = [("Indietro", wifi_menu), ("Cerca", lambda: wifi_scan(slot)),
            ("Altro nome", lambda: wifi_name(slot))]
    if len(nets) > per:
        keys.append(("Altre", lambda: wifi_list(slot, nets, number + 1)))
    for i, (label, fn) in enumerate(keys):
        b = big_button(nav, label, fn)
        b.config(font=("DejaVu Sans", 16, "bold"))
        nav.columnconfigure(i, weight=1, uniform="n")
        b.grid(row=0, column=i, sticky="nsew", padx=3, ipady=14)


def wifi_name(slot):
    def save(text):
        if not text:
            return "Scrivi il nome della rete"
        wifi_password(slot, text)
    text_page("Nome della rete Wi-Fi", "", save, wifi_menu)


def wifi_password(slot, ssid):
    def save(password):
        if password and len(password) < 8:
            return "Almeno 8 caratteri (vuota = rete aperta)"
        message_page("Collegamento a %s...\nPuo' richiedere circa un minuto." % ssid)
        wifi_call("apply", {"slot": slot, "ssid": ssid, "password": password},
                  lambda r: message_page(r["message"] if r else "Errore nel cambio rete", system_menu))
    text_page("Password di %s" % ssid, "", save, wifi_menu, secret=True)


def ram(plist):
    kb = 0
    for p in plist:
        try:
            with open("/proc/%d/status" % p) as f:
                m = re.search(r"VmRSS:\s+(\d+)", f.read())
            kb += int(m.group(1)) if m else 0
        except OSError:
            pass
    return kb // 1024


def running_apps():
    """(nome, lista pid, funzione di chiusura)"""
    res = []
    for key, (label, proc, _) in APPS.items():
        p = pids(proc)
        if p:
            res.append((label, p, lambda key=key, proc=proc: terminate(pids(proc), key)))
    # altre finestre aperte, per esempio programmi lanciati dal terminale
    seen = {p for _, pl, _ in res for p in pl}
    others = [(w, c, p) for w, c, k, p in windows() if k == "app"]
    others += [(w, c, 0) for w, c in hidden.items()]
    for wid, cls, pid in others:
        if "jogglersys" in cls or any(v in cls for v in WMCLASS.values()):
            continue
        pid = pid or int(out("xdotool", "getwindowpid", wid).strip() or 0)
        if pid in seen:
            continue
        seen.add(pid)
        name = (cls.split(",")[-1].strip(' "') or "finestra").capitalize()
        if pid:
            res.append((name, [pid], lambda pid=pid: terminate([pid])))
        else:
            res.append((name, [], lambda wid=wid: subprocess.run(["xdotool", "windowkill", wid])))
    return res


def terminate(plist, key=None):
    def kill(sig):
        for p in plist:
            try:
                os.kill(p, sig)
            except OSError:
                pass
    if key == "stream":
        stream_off()
    kill(signal.SIGTERM)
    root.after(2000, lambda: kill(signal.SIGKILL))   # se non risponde, forza
    if key:
        forget(key)


def task_manager(page=0):
    box = new_page()
    apps = running_apps()
    per = 4
    page = page if page * per < len(apps) else 0
    for i, (name, plist, closer) in enumerate(apps[page * per:(page + 1) * per]):
        row = tk.Frame(box, bg="#222")
        row.pack(fill="x", padx=8, pady=4)
        tk.Label(row, text="%s\n%d MB" % (name, ram(plist)), font=("DejaVu Sans", 15),
                 bg="#222", fg="white", justify="left", anchor="w").pack(side="left", padx=16)
        def do(closer=closer, page=page):
            closer()
            syswin.after(2600, lambda: task_manager(page))
        b = big_button(row, "Chiudi", None, BG_WARN)
        b.config(width=10, command=lambda b=b, do=do: (b.config(text="...", state="disabled"), do()))
        b.pack(side="right", ipady=14)
    if not apps:
        tk.Label(box, text="Nessuna applicazione aperta", font=BIG, bg="black", fg="white").pack(expand=True)
    nav = tk.Frame(box, bg="black")
    nav.pack(side="bottom", fill="x", padx=8, pady=6)
    big_button(nav, "Indietro", system_menu).pack(side="left", fill="x", expand=True, ipady=8)
    big_button(nav, "Aggiorna", lambda: task_manager(page)).pack(side="left", fill="x", expand=True, ipady=8, padx=(8, 0))
    if len(apps) > per:
        big_button(nav, "Altre", lambda: task_manager(page + 1)).pack(side="left", fill="x", expand=True, ipady=8, padx=(8, 0))


def system():
    global syswin
    if close_sys():                               # ripremuto: chiudi
        return
    run("pkill -x matchbox-keyboa")               # coprirebbe i pulsanti
    syswin = tk.Toplevel(root, class_="JogglerSys", bg="black")
    syswin.title("Sistema")
    system_menu()


# ---------------- desktop con orologio ----------------

GIORNI = ("Lunedì", "Martedì", "Mercoledì", "Giovedì", "Venerdì", "Sabato", "Domenica")
MESI = ("gennaio", "febbraio", "marzo", "aprile", "maggio", "giugno", "luglio",
        "agosto", "settembre", "ottobre", "novembre", "dicembre")


def make_clock():
    """Finestra di tipo desktop: sta sotto tutte le applicazioni."""
    win = tk.Toplevel(root, class_="JogglerDesk")
    win.withdraw()
    win.attributes("-type", "desktop")
    win.geometry("800x424+0+56")
    cv = tk.Canvas(win, width=800, height=480, bd=0, highlightthickness=0, bg="black")
    try:
        cv.image = tk.PhotoImage(file=WALLPAPER)
        bg = cv.create_image(0, 0, image=cv.image, anchor="nw")
    except tk.TclError:
        bg = None

    def outlined(x, y, font):
        # contorno scuro per leggere il testo su qualunque sfondo
        ids = [cv.create_text(x + dx, y + dy, font=font, fill="#00304c", anchor="n", justify="center")
               for dx in (-3, 0, 3) for dy in (-3, 0, 3) if dx or dy]
        ids.append(cv.create_text(x, y, font=font, fill="#ffffff", anchor="n", justify="center"))
        return ids

    # centrato nel quarto in alto a destra, un po' staccato dalla barra (coordinate schermo);
    # la data va su due righe perche' su una sola non starebbe nel quarto
    hour = outlined(600, 68, ("DejaVu Sans", -112, "bold"))
    weekday = outlined(600, 200, ("DejaVu Sans", -34, "bold"))
    date = outlined(600, 256, ("DejaVu Sans", -34, "bold"))
    cv.place(x=0, y=0)
    win.deiconify()
    shown = [None, None]

    def tick():
        now = time.localtime()
        # il canvas e' in coordinate schermo, ovunque il window manager metta la finestra
        pos = (win.winfo_rootx(), win.winfo_rooty())
        if pos != shown[1]:
            cv.place(x=-pos[0], y=-pos[1])
            shown[1] = pos
        text = time.strftime("%H:%M", now)
        values = (text, GIORNI[now.tm_wday],
                  "%d %s %d" % (now.tm_mday, MESI[now.tm_mon - 1], now.tm_year))
        if values != shown[0]:
            for ids, value in zip((hour, weekday, date), values):
                for i in ids:
                    cv.itemconfig(i, text=value)
            shown[0] = values
        root.after(1000, tick)

    tick()


# ---------------- risparmio schermo ----------------

class XSSInfo(ctypes.Structure):
    _fields_ = [("window", ctypes.c_ulong), ("state", ctypes.c_int), ("kind", ctypes.c_int),
                ("til_or_since", ctypes.c_ulong), ("idle", ctypes.c_ulong), ("event_mask", ctypes.c_ulong)]


x11 = ctypes.CDLL("libX11.so.6")
xss = ctypes.CDLL("libXss.so.1")
x11.XOpenDisplay.restype = ctypes.c_void_p
x11.XDefaultRootWindow.argtypes = [ctypes.c_void_p]
x11.XDefaultRootWindow.restype = ctypes.c_ulong
xss.XScreenSaverAllocInfo.restype = ctypes.POINTER(XSSInfo)
xss.XScreenSaverQueryInfo.argtypes = [ctypes.c_void_p, ctypes.c_ulong, ctypes.POINTER(XSSInfo)]
dpy = x11.XOpenDisplay(None)
xinfo = xss.XScreenSaverAllocInfo()

blanket = None            # velo nero presente quando lo schermo e' spento
calibrating = False
awake_since = time.monotonic()
was_night = None
stream_checked, stream_visible = 0.0, False


def idle_seconds():
    xss.XScreenSaverQueryInfo(dpy, x11.XDefaultRootWindow(dpy), xinfo)
    return min(xinfo.contents.idle / 1000.0, time.monotonic() - awake_since)


def backlight(level):
    try:
        for name, value in (("bl_power", 0 if level else 4), ("brightness", level)):
            with open(BACKLIGHT + name) as f:
                if f.read().strip() == str(value):
                    continue
            with open(BACKLIGHT + name, "w") as f:
                f.write(str(value))
    except OSError:
        pass


def is_night():
    t = time.localtime()
    now = (t.tm_hour, t.tm_min)
    if NIGHT_FROM <= NIGHT_TO:                # fascia nello stesso giorno (uguali = nessuna)
        return NIGHT_FROM <= now < NIGHT_TO
    return now >= NIGHT_FROM or now < NIGHT_TO


def stream_playing():
    """Video in primo piano (controllato al massimo ogni 10 s)."""
    global stream_checked, stream_visible
    if time.monotonic() - stream_checked > 10:
        stream_checked = time.monotonic()
        stream_visible = bool((stream_enabled() and pids("mpv") and "mpv" in front())
                              or pids("photoframe.py"))
    return stream_visible


def screen_off():
    global blanket
    if blanket is not None:
        return
    # il velo riceve il primo tocco: riaccende senza premere cio' che sta sotto
    blanket = tk.Toplevel(root, bg="black")
    blanket.overrideredirect(True)
    blanket.geometry("800x480+0+0")
    blanket.bind("<ButtonRelease-1>", lambda e: root.after(150, screen_on))
    blanket.lift()
    backlight(0)


def screen_on():
    global blanket, awake_since
    awake_since = time.monotonic()
    if blanket is not None:
        blanket.destroy()
        blanket = None
    backlight(NIGHT_BRIGHT if is_night() else DAY_BRIGHT)


def reached(idle, limit):
    return limit > 0 and idle >= limit        # 0 = disattivato


def power_tick():
    global was_night, awake_since
    root.after(500, power_tick)
    load_config()
    night = is_night()
    if was_night and not night:               # al mattino lo schermo si riaccende
        screen_on()
    was_night = night
    if blanket is not None:
        blanket.lift()
        backlight(0)
        return
    if calibrating:
        awake_since = time.monotonic()
        backlight(NIGHT_BRIGHT if night else DAY_BRIGHT)
        return
    idle = idle_seconds()
    if night:
        if reached(idle, NIGHT_OFF_AFTER):
            screen_off()
        else:
            backlight(NIGHT_BRIGHT)
    elif (reached(idle, DAY_DIM_AFTER) or reached(idle, DAY_OFF_AFTER)) and stream_playing():
        awake_since = time.monotonic()        # di giorno il video tiene acceso lo schermo
        backlight(DAY_BRIGHT)
    elif reached(idle, DAY_OFF_AFTER):
        screen_off()
    else:
        backlight(DAY_DIM if reached(idle, DAY_DIM_AFTER) else DAY_BRIGHT)


# ---------------- barra ----------------

def refresh_once():
    top = front()
    for key, b in buttons.items():
        on = stream_enabled() if key == "stream" else bool(pids(APPS[key][1]))
        in_front = on and bool(top) and WMCLASS[key] in top
        b.config(bg=BG_FRONT if in_front else BG_RUN if on else BG)


def refresh():
    refresh_once()
    root.after(3000, refresh)


items = [(k, APPS[k][0], lambda k=k: press(k)) for k in ("stream", "browser", "terminale", "tastiera")]
items += [("photoframe", "Photoframe", lambda: press("photoframe")), (None, "Desktop", desktop),
          (None, "Sistema", system)]
for i, (key, label, fn) in enumerate(items):
    root.columnconfigure(i, weight=1, uniform="b")
    b = tk.Button(root, text=label, font=FONT, bg=BG, fg="white", activebackground=BG_ACT,
                  activeforeground="white", bd=0, highlightthickness=0, command=fn)
    b.grid(row=0, column=i, sticky="nsew", padx=1, pady=1)
    if key:
        buttons[key] = b
root.rowconfigure(0, weight=1)
make_clock()
load_config()
screen_on()
power_tick()
refresh()
root.mainloop()
