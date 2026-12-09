#!/usr/bin/python3
# Barra touch in alto (finestra dock: matchbox la riserva e ridimensiona le app sotto).
import configparser, ctypes, datetime, json, os, pwd, re, shutil, signal, subprocess, sys, time, tkinter as tk
import tkinter.font as tkfont
import zoneinfo
import joggler_i18n as i18n
from joggler_i18n import t, weekday as day_name, date_text, time_parts   # lingua: ~/.config/joggler-lang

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
BG_POWER, BG_POWER_ACT = "#eb1a22", "#b8141a"   # rosso dello sfondo: Riavvia e Spegni
FONT, BIG = ("DejaVu Sans", 12), ("DejaVu Sans", 20, "bold")
MID = ("DejaVu Sans", 16, "bold")              # tasti del menu Sistema

APPS = {  # chiave: (etichetta, processo, comando)
    "stream":    (t("Stream"), "mpv", None),
    "browser":   (t("Browser"), "joggler-browser", H + "/bin/joggler-browser"),
    "terminale": (t("Terminale"), "joggler-term", H + "/bin/joggler-term -fa DejaVuSansMono -fs 14"),
    "tastiera":  (t("Tastiera"), "matchbox-keyboa", "matchbox-keyboard"),
    "photoframe": (t("Photoframe"), "photoframe.py", H + "/bin/photoframe.py"),
}
WMCLASS = {"stream": "mpv", "browser": "joggler-browser", "terminale": "joggler-term", "tastiera": "keyboard",
           "photoframe": "photoframe"}

TERM_FILE = H + "/.config/joggler-term"
TERM_COLORS = (  # nome (salvato in TERM_FILE, mostrato tradotto), sfondo, testo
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
root.geometry("800x48+0+0")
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


def confirm_button(parent, text, command, bg=BG, active=BG_ACT):
    # primo tap arma, secondo tap entro 3 s esegue
    b = big_button(parent, text, None, bg)
    b.config(activebackground=active)
    armed = [False]
    def reset():
        armed[0] = False
        if b.winfo_exists():
            b.config(text=text, bg=bg, activebackground=active)
    def tap():
        if armed[0]:
            command()
            return
        armed[0] = True
        b.config(text=text + t(": tocca ancora"), bg=BG_WARN, activebackground=BG_WARN)
        b.after(3000, reset)
    b.config(command=tap)
    return b


def clear(win):
    for c in win.winfo_children():
        c.destroy()


def system_menu():
    hide_keyboard()
    clear(syswin)
    # griglia a due colonne, tasti di altezza fissa; Riavvia e Spegni in fondo, lontani dagli altri
    # (grigio = azione, blu = pagina di impostazioni, rosso = riavvio/spegnimento)
    cells = (
        (big_button(syswin, t("Calibra touch"), calibra), 0, 0),
        (big_button(syswin, t("Spegni schermo"), lambda: (close_sys(), screen_off())), 0, 1),
        (big_button(syswin, t("Applicazioni"), task_manager, BG_RUN), 1, 0),
        (big_button(syswin, t("Aggiornamenti"), updates_menu, BG_RUN), 1, 1),
        (big_button(syswin, t("Indirizzi"), addresses_menu, BG_RUN), 2, 0),
        (big_button(syswin, t("Rete Wi-Fi"), wifi_menu, BG_RUN), 2, 1),
        (big_button(syswin, t("Schermo"), screen_menu, BG_RUN), 3, 0),
        (big_button(syswin, t("Immagini"), images_menu, BG_RUN), 3, 1),
        (big_button(syswin, t("Lingua e ora"), language_menu, BG_RUN), 4, 0),
        (big_button(syswin, t("Colori terminale"), terminal_colors, BG_RUN), 4, 1),
        (big_button(syswin, t("Cartella condivisa"), samba_menu, BG_RUN), 5, 0),
        (big_button(syswin, t("Password utente"), change_password, BG_RUN), 5, 1),
        (confirm_button(syswin, t("Riavvia"), lambda: run("sudo -n reboot"), BG_POWER, BG_POWER_ACT), 7, 0),
        (confirm_button(syswin, t("Spegni"), lambda: run("sudo -n poweroff"), BG_POWER, BG_POWER_ACT), 7, 1),
    )
    for b, row, col in cells:
        b.config(font=MID, wraplength=360, pady=0)
        b.grid(row=row, column=col, sticky="nsew", padx=8, pady=(10 if row == 0 else 4, 4))
    for c in (0, 1):
        syswin.columnconfigure(c, weight=1, uniform="s")
    for r in range(6):
        syswin.rowconfigure(r, weight=0, minsize=60 if r == 0 else 54, uniform="")   # riga 0: +6 di margine
    syswin.rowconfigure(6, weight=1, minsize=0, uniform="")      # spazio libero
    syswin.rowconfigure(7, weight=0, minsize=56, uniform="")


def addresses_menu():
    page = new_page()
    for label, fn in ((t("Pagina iniziale\ndel browser"), edit_homepage),
                      (t("Indirizzo\ndello stream"), edit_stream)):
        big_button(page, label, fn, BG_RUN).pack(fill="both", expand=True, padx=30, pady=10)
    big_button(page, t("Indietro"), system_menu).pack(fill="x", padx=30, pady=10, ipady=14)


# ---------------- impostazioni: password e terminale ----------------

def change_password():
    def first(new):
        if len(new) < 6:
            return t("Almeno 6 caratteri")
        def second(again):
            if again != new:
                return t("Le due password non coincidono")
            r = subprocess.run(["sudo", "-n", "chpasswd"], text=True, capture_output=True,
                               input="%s:%s\n" % (pwd.getpwuid(os.getuid()).pw_name, new))
            message_page(t("Password cambiata") if r.returncode == 0 else t("Cambio password non riuscito"),
                         system_menu)
        text_page(t("Ripeti la nuova password"), "", second, system_menu, secret=True)
    text_page(t("Nuova password di %s") % pwd.getpwuid(os.getuid()).pw_name, "", first, system_menu,
              secret=True)


def terminal_colors():
    page = new_page()
    grid = tk.Frame(page, bg="black")
    grid.pack(fill="both", expand=True, padx=4, pady=4)
    def choose(name):
        save_file(TERM_FILE, name + "\n")
        if pids("joggler-term"):                        # i colori valgono dal prossimo avvio
            message_page(t("Colori salvati: chiudi e riapri il terminale"), system_menu)
        else:
            close_sys()
            press("terminale")
    for i, (name, bg, fg) in enumerate(TERM_COLORS):
        b = big_button(grid, t(name), lambda n=name: choose(n), bg)
        b.config(fg=fg, activebackground=bg, activeforeground=fg, highlightthickness=2,
                 highlightbackground="#888")
        b.grid(row=i // 2, column=i % 2, sticky="nsew", padx=6, pady=6)
    for c in (0, 1):
        grid.columnconfigure(c, weight=1, uniform="t")
    for r in range(3):
        grid.rowconfigure(r, weight=1, uniform="t")
    big_button(page, t("Indietro"), system_menu).pack(fill="x", padx=10, pady=6, ipady=12)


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
    for r in range(8):
        syswin.rowconfigure(r, weight=0, uniform="", minsize=0)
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
    keys = [(t("Annulla"), back, BG), (t("Cancella"), lambda: entry.delete(0, "end"), BG)]
    if secret:
        keys.append((t("Mostra"), lambda: entry.config(show="" if entry.cget("show") else "*"), BG))
    keys.append((t("Salva"), save, BG_RUN))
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
        big_button(page, t("Indietro"), back).pack(fill="x", padx=60, pady=12, ipady=18)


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
            return t("L'indirizzo deve iniziare con http:// o https://")
        save_file(STREAM_FILE, text + "\n")
        run("pkill -x mpv")                      # .xinitrc rilegge l'indirizzo
        addresses_menu()
    text_page(t("Indirizzo dello stream"), "".join(read_lines(STREAM_FILE)[:1]) or "http://",
              save, addresses_menu)


def edit_homepage():
    current = next((l.split(":", 1)[1] for l in read_lines(HOMEPAGE_FILE)
                    if l.startswith("homepage_url:")), "http://")
    def save(text):
        text = text.strip()
        if not valid_url(text):
            return t("L'indirizzo deve iniziare con http:// o https://")
        def write():
            lines = [l for l in read_lines(HOMEPAGE_FILE) if not l.startswith("homepage_url:")]
            save_file(HOMEPAGE_FILE, "\n".join(["homepage_url:" + text] + lines) + "\n")
        if pids("joggler-browser"):                # chiuso prima, per non farsi sovrascrivere
            close_app("browser")
            root.after(1500, write)
        else:
            write()
        addresses_menu()
    text_page(t("Prima pagina del browser"), current, save, addresses_menu)


# ---------------- aggiornamenti di sistema e cartella condivisa ----------------

UPDATE_LOG = "/tmp/joggler-update.log"
UPDATE_CMD = ("sudo -n env DEBIAN_FRONTEND=noninteractive apt-get -y "
              "-o Dpkg::Options::=--force-confdef -o Dpkg::Options::=--force-confold upgrade --with-new-pkgs"
              " && sudo -n apt-get -y autoremove --purge"     # /boot e' piccola: via i kernel vecchi
              " && sudo -n apt-get clean")                    # e i pacchetti scaricati
update_proc = None


def background(cmd, done):
    """Comando senza bloccare l'interfaccia; done(codice) solo se la pagina e' ancora aperta."""
    p = subprocess.Popen(cmd, shell=True, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                         stderr=subprocess.DEVNULL, start_new_session=True)
    win = syswin
    def wait():
        if p.poll() is None:
            root.after(500, wait)
        elif syswin is win and win is not None:
            done(p.returncode)
    wait()


def nav_buttons(page, keys):
    nav = tk.Frame(page, bg="black")
    nav.pack(side="bottom", fill="x", padx=6, pady=6)
    for i, (label, fn, bg) in enumerate(keys):
        b = big_button(nav, label, fn, bg)
        b.config(font=MID)
        nav.columnconfigure(i, weight=1, uniform="n")
        b.grid(row=0, column=i, sticky="nsew", padx=3, ipady=10)
    return nav


def updating():
    return (update_proc is not None and update_proc.poll() is None) or bool(pids("apt-get") or pids("dpkg"))


def updates_menu():
    if updating():                                 # gia' in corso (anche se la barra e' stata riavviata)
        update_progress()
        return
    message_page(t("Ricerca aggiornamenti..."), system_menu)
    def checked(code):
        if code != 0:
            message_page(t("Impossibile cercare gli aggiornamenti: controlla la rete"), system_menu)
            return
        n = sum(1 for l in out("apt", "list", "--upgradable").splitlines() if "/" in l)
        page = new_page()
        tk.Label(page, text=t("Aggiornamenti disponibili: %d") % n if n else t("Il sistema è aggiornato"),
                 font=BIG, bg="black", fg="white", wraplength=740).pack(expand=True)
        keys = [(t("Indietro"), system_menu, BG)]
        if n:
            keys.append((t("Installa"), install_updates, BG_RUN))
        nav_buttons(page, keys)
    background("sudo -n apt-get update -qq", checked)


def install_updates():
    global update_proc
    with open(UPDATE_LOG, "w") as log:
        update_proc = subprocess.Popen(UPDATE_CMD, shell=True, stdin=subprocess.DEVNULL, stdout=log,
                                       stderr=subprocess.STDOUT, start_new_session=True)
    update_progress()


def reboot_needed():
    """Kernel nuovo installato (diverso da quello in uso) o richiesta esplicita dei pacchetti."""
    if os.path.exists("/run/reboot-required"):
        return True
    try:
        kernels = [k for k in os.listdir("/lib/modules") if os.path.exists("/lib/modules/%s/modules.dep" % k)]
    except OSError:
        return False
    newest = max(kernels, key=lambda k: [int(x) if x.isdigit() else 0 for x in re.split(r"[.-]", k)],
                 default=os.uname().release)
    return newest != os.uname().release


def update_progress():
    page = new_page()
    tk.Label(page, text=t("Installazione in corso...\nNon spegnere il Joggler."), font=BIG,
             bg="black", fg="white", wraplength=740).pack(pady=(50, 16))
    last = tk.Label(page, text="", font=("DejaVu Sans", 12), bg="black", fg="#bbb", wraplength=760)
    last.pack(fill="x", padx=20)
    nav_buttons(page, [(t("Indietro"), system_menu, BG)])
    def poll():
        if not last.winfo_exists():
            return
        if updating():
            lines = [l for l in read_lines(UPDATE_LOG) if l.strip()]
            last.config(text=lines[-1][:110] if lines else "")
            last.after(1000, poll)
            return
        code = update_proc.returncode if update_proc is not None else 0
        if code != 0:
            message_page(t("Aggiornamento non riuscito") + "\n" + UPDATE_LOG, system_menu)
        elif reboot_needed():
            page2 = new_page()
            tk.Label(page2, text=t("Aggiornamento completato: riavvia per finire"), font=BIG,
                     bg="black", fg="white", wraplength=740).pack(expand=True)
            nav = nav_buttons(page2, [(t("Indietro"), system_menu, BG)])
            b = confirm_button(nav, t("Riavvia"), lambda: run("sudo -n reboot"), BG_POWER, BG_POWER_ACT)
            b.config(font=MID)
            nav.columnconfigure(1, weight=1, uniform="n")
            b.grid(row=0, column=1, sticky="nsew", padx=3, ipady=10)
        else:
            message_page(t("Aggiornamento completato"), system_menu)
    poll()


def samba_active():
    return out("systemctl", "is-active", "smbd").strip() == "active"


def samba_menu():
    page = new_page()
    on = samba_active()
    tk.Label(page, text=t("Cartella condivisa"), font=BIG, bg="black", fg="white").pack(pady=(40, 12))
    tk.Label(page, font=("DejaVu Sans", 16), bg="black", fg="#9f9" if on else "#bbb", wraplength=720,
             text=t("Attiva: la cartella \"public\" è visibile in rete senza password") if on
             else t("Disattivata: la cartella \"public\" non è visibile in rete")).pack(padx=30)
    def toggle():
        message_page(t("Attendere..."))
        action = "disable" if on else "enable"
        background("sudo -n systemctl %s --now smbd nmbd" % action, lambda code: samba_menu())
    nav_buttons(page, [(t("Indietro"), system_menu, BG),
                       (t("Disattiva") if on else t("Attiva"), toggle, BG_RUN)])


# ---------------- Schermo e Immagini: valori in ~/joggler.conf ----------------

def conf_get(section, key, default):
    ini = configparser.ConfigParser(inline_comment_prefixes=("#", ";"), interpolation=None)
    try:
        ini.read(CONFIG, encoding="utf-8")
        return ini.get(section, key, fallback=default).strip()
    except (configparser.Error, UnicodeError):
        return default


def conf_set(section, key, value):
    """Cambia una voce di ~/joggler.conf lasciando come sono commenti e ordine."""
    lines = read_lines(CONFIG)
    current, header, last, found = None, None, None, None
    for i, line in enumerate(lines):
        s = line.strip()
        if s.startswith("[") and s.endswith("]"):
            current = s[1:-1].strip()
            if current == section:
                header = i
        elif current == section and s:
            last = i
            if re.match(r"%s\s*[=:]" % re.escape(key), s):
                found = i
    text = "%s = %s" % (key, value)
    if found is not None:                      # tiene l'allineamento originale di "voce   ="
        lines[found] = re.match(r"\s*\S+?\s*[=:]\s*", lines[found]).group(0) + str(value)
    elif header is not None:
        lines.insert((last if last is not None else header) + 1, text)
    else:
        lines += ["", "[%s]" % section, text]
    save_file(CONFIG, "\n".join(lines) + "\n")


def decimal(x):
    text = "%g" % x
    return text if i18n.LANG == "en" else text.replace(".", ",")


def show_seconds(v):
    if v == 0:
        return t("Mai")
    if v < 60:
        return "%s s" % decimal(v)
    return "%d min" % (v // 60) if v < 3600 else "%d h" % (v // 3600)


def stepper(parent, label, value, steps, show, on_change):
    """Titolo e valore tra - e +: ogni tocco passa al valore vicino della lista."""
    box = tk.Frame(parent, bg="black")
    tk.Label(box, text=label, font=("DejaVu Sans", 13), bg="black", fg="#bbb").pack(anchor="w", padx=2)
    row = tk.Frame(box, bg="black")
    row.pack(fill="x")
    shown = tk.Label(row, text=show(value), font=MID, bg="#222", fg="white")
    def move(up):
        nonlocal value
        near = [s for s in steps if (s > value if up else s < value)]
        if near:
            value = min(near) if up else max(near)
            shown.config(text=show(value))
            on_change(value)
    for text, up, side in (("−", False, "left"), ("+", True, "right")):
        b = big_button(row, text, lambda up=up: move(up))
        b.config(font=MID, width=3)
        b.pack(side=side, ipady=3)
    shown.pack(side="left", fill="both", expand=True, padx=4)
    return box


LEVELS = (1, 2, 3, 4, 6, 8, 12, 16, 20, 24, 28, 32)
WAITS = (0, 10, 15, 30, 60, 120, 180, 300, 600, 900, 1200, 1800, 3600)
SCREEN_ROWS = (  # colonna 0: giorno, colonna 1: notte
    (("DAY_BRIGHT", "Luminosità"), ("NIGHT_FROM", "Inizio notte")),
    (("DAY_DIM", "Luminosità attenuata"), ("NIGHT_TO", "Fine notte")),
    (("DAY_DIM_AFTER", "Attenua dopo"), ("NIGHT_BRIGHT", "Luminosità")),
    (("DAY_OFF_AFTER", "Spegni dopo"), ("NIGHT_OFF_AFTER", "Spegni dopo")),
)


def screen_menu():
    page = new_page()
    load_config()
    grid = tk.Frame(page, bg="black")
    grid.pack(fill="both", expand=True, padx=6)
    for c, head in enumerate((t("Giorno"), t("Notte"))):
        grid.columnconfigure(c, weight=1, uniform="c")
        tk.Label(grid, text=head, font=MID, bg="black", fg="white").grid(row=0, column=c, pady=(4, 0))
    for r, pair in enumerate(SCREEN_ROWS, 1):
        for c, (name, label) in enumerate(pair):
            section, key, convert = SETTINGS[name]
            def save(v, section=section, key=key, convert=convert):
                conf_set(section, key, "%d:%02d" % divmod(v, 60) if convert is hhmm else v)
                load_config()                  # vale subito: power_tick usa i nuovi valori
            value = globals()[name]
            if convert is hhmm:
                cell = stepper(grid, t(label), value[0] * 60 + value[1], range(0, 1440, 30),
                               lambda v: "%d:%02d" % divmod(v, 60), save)
            elif convert is level:
                cell = stepper(grid, t(label), value, LEVELS, lambda v: "%d / 32" % v, save)
            else:
                cell = stepper(grid, t(label), value, WAITS, show_seconds, save)
            cell.grid(row=r, column=c, sticky="ew", padx=6, pady=3)
    nav_buttons(page, [(t("Indietro"), system_menu, BG)])


THUMBS = H + "/.cache/joggler-thumbs"
THUMB_SIZE = (232, 139)                         # stesse proporzioni dello schermo
ORIGINAL = H + "/.local/share/wallpapers/wallpaper-originale.png"   # fuori dalla share: non si sovrascrive
PREVIOUS = H + "/.local/share/wallpapers/wallpaper-precedente.png"  # copia di quello sostituito per ultimo
PICTURE_TYPES = (".jpg", ".jpeg", ".png", ".gif", ".bmp", ".webp", ".tif", ".tiff")   # come il photoframe


def images_menu():
    page = new_page()
    tk.Label(page, text=t("Photoframe"), font=MID, bg="black", fg="white").pack(pady=(6, 0))
    grid = tk.Frame(page, bg="black")
    grid.pack(fill="x", padx=6)
    for c in (0, 1):
        grid.columnconfigure(c, weight=1, uniform="c")
    def number(key, default):
        try:
            return float(conf_get("photoframe", key, default))
        except ValueError:
            return float(default)
    stepper(grid, t("Secondi per foto"), number("secondi", "10"), (3, 5, 8, 10, 15, 20, 30, 45, 60, 120, 300),
            show_seconds, lambda v: conf_set("photoframe", "secondi", "%g" % v)).grid(
        row=0, column=0, sticky="ew", padx=6, pady=3)
    stepper(grid, t("Dissolvenza"), number("dissolvenza", "1.5"), (0, 0.5, 1, 1.5, 2, 3, 4, 5),
            lambda v: "%s s" % decimal(v) if v else t("Nessuna"),
            lambda v: conf_set("photoframe", "dissolvenza", "%g" % v)).grid(
        row=0, column=1, sticky="ew", padx=6, pady=3)
    shuffle = conf_get("photoframe", "casuale", "si").lower() not in ("no", "0", "false")
    tk.Label(grid, text=t("Ordine"), font=("DejaVu Sans", 13), bg="black", fg="#bbb").grid(
        row=1, column=0, sticky="w", padx=8, pady=(6, 0))
    for c, (on, label) in enumerate(((True, t("Casuale")), (False, t("In ordine")))):
        b = big_button(grid, label, lambda on=on: (conf_set("photoframe", "casuale", "si" if on else "no"),
                                                    images_menu()), BG_RUN if on == shuffle else BG)
        b.config(font=MID)
        b.grid(row=2, column=c, sticky="ew", padx=6, ipady=4)
    tk.Label(page, text=t("Sfondo"), font=MID, bg="black", fg="white").pack(pady=(14, 0))
    b = big_button(page, t("Scegli sfondo"), wallpaper_menu, BG_RUN)
    b.config(font=MID)
    b.pack(fill="x", padx=12, ipady=4)
    nav_buttons(page, [(t("Indietro"), system_menu, BG)])


def pictures():
    """Le foto della share (come il photoframe) e, per prima, l'immagine originale dello sfondo."""
    found = [p for p in (ORIGINAL, PREVIOUS) if os.path.isfile(p)]
    folder = H + "/public"
    for base, dirs, files in os.walk(folder):
        dirs[:] = sorted(d for d in dirs if not d.startswith(".") and not (base == folder and d == "wallpaper"))
        found += [os.path.join(base, n) for n in sorted(files)
                  if not n.startswith(".") and n.lower().endswith(PICTURE_TYPES)
                  and not os.path.islink(os.path.join(base, n))]
    return found


def thumbnail(path):
    """Miniatura PNG in cache, rifatta solo se il file cambia; None se l'immagine e' illeggibile."""
    from PIL import Image, ImageOps
    Image.MAX_IMAGE_PIXELS = 40_000_000
    st = os.stat(path)
    import hashlib
    name = hashlib.sha1(("%s|%d|%d" % (path, st.st_size, st.st_mtime_ns)).encode()).hexdigest()[:16] + ".png"
    target = os.path.join(THUMBS, name)
    if not os.path.exists(target):
        os.makedirs(THUMBS, exist_ok=True)
        try:
            with Image.open(path) as im:
                ImageOps.fit(ImageOps.exif_transpose(im).convert("RGB"), THUMB_SIZE).save(target + ".tmp", "PNG")
            os.replace(target + ".tmp", target)
        except Exception:
            return None
    return target


def wallpaper_menu(number=0):
    message_page(t("Attendere..."))
    syswin.after(50, lambda: wallpaper_grid(number))   # prima apertura: le miniature vanno create


def wallpaper_grid(number):
    if syswin is None:
        return
    found = pictures()
    per = 6
    number = number if number * per < len(found) else 0
    page = new_page()
    grid = tk.Frame(page, bg="black")
    grid.pack(fill="both", expand=True, padx=4, pady=4)
    page.images = []                             # riferimenti: senza, Tk butta le immagini
    for i, path in enumerate(found[number * per:(number + 1) * per]):
        thumb = thumbnail(path)
        image = tk.PhotoImage(file=thumb) if thumb else None
        page.images.append(image)
        label = {ORIGINAL: t("Originale"), PREVIOUS: t("Precedente")}.get(
            path, os.path.splitext(os.path.basename(path))[0][:24])
        b = big_button(grid, label, lambda p=path: set_wallpaper(p, number))
        b.config(image=image or "", compound="top", font=("DejaVu Sans", 11), wraplength=0,
                 bg=BG_RUN if path in (ORIGINAL, PREVIOUS) else BG)
        b.grid(row=i // 3, column=i % 3, sticky="nsew", padx=3, pady=3)
    for c in range(3):
        grid.columnconfigure(c, weight=1, uniform="w")
    if not found:
        tk.Label(grid, text=t("Nessuna immagine in public"), font=BIG, bg="black", fg="white").pack(expand=True)
    keys = [(t("Indietro"), images_menu, BG)]
    if len(found) > per:
        keys.append((t("Altre"), lambda: wallpaper_menu(number + 1), BG))
    nav_buttons(page, keys)


def set_wallpaper(path, number):
    """Scrive wallpaper.png gia' adattato allo schermo: sync_wallpaper lo applica entro pochi secondi."""
    message_page(t("Attendere..."))
    def write():
        if syswin is None:
            return
        from PIL import Image, ImageOps
        Image.MAX_IMAGE_PIXELS = 40_000_000
        tmp = os.path.join(WALLPAPER_DIR, ".wallpaper-tmp.png")
        try:
            with Image.open(path) as im:
                ImageOps.fit(ImageOps.exif_transpose(im).convert("RGB"), WALLPAPER_SIZE).save(tmp, "PNG")
            current = os.path.join(WALLPAPER_DIR, "wallpaper.png")
            if os.path.isfile(current) and path != PREVIOUS:     # lo sfondo sostituito resta recuperabile
                shutil.copyfile(current, PREVIOUS + ".tmp")
                os.replace(PREVIOUS + ".tmp", PREVIOUS)
            os.replace(tmp, current)
        except Exception as e:
            print("sfondo non cambiato:", path, type(e).__name__, flush=True)
            message_page(t("Immagine non leggibile"), lambda: wallpaper_menu(number))
            return
        message_page(t("Sfondo cambiato"), lambda: wallpaper_menu(number))
    syswin.after(50, write)


# ---------------- impostazioni: lingua, formato dell'ora, fuso orario ----------------

TIMEZONES = (
    "Europe/Rome", "Europe/London", "Europe/Paris", "Europe/Berlin", "Europe/Madrid", "Europe/Lisbon",
    "Europe/Athens", "Europe/Moscow", "America/New_York", "America/Chicago", "America/Denver",
    "America/Los_Angeles", "America/Mexico_City", "America/Sao_Paulo", "Asia/Dubai", "Asia/Kolkata",
    "Asia/Shanghai", "Asia/Tokyo", "Australia/Sydney", "UTC",
)


def current_timezone():
    path = os.path.realpath("/etc/localtime")
    return path.split("/zoneinfo/", 1)[1] if "/zoneinfo/" in path else "UTC"


def utc_offset(zone):
    z = datetime.datetime.now(zoneinfo.ZoneInfo(zone)).strftime("%z")   # es. +0100
    return "UTC%s:%s" % (z[:3], z[3:])


def restart_bar(page):
    """Riavvia la barra (i testi si leggono all'avvio) e riapre la pagina indicata."""
    hide_keyboard()
    for wid in list(hidden):                   # le finestre minimizzate non andrebbero perse
        subprocess.run(["xdotool", "windowmap", wid])
    os.execv(sys.executable, ["python3", os.path.abspath(__file__), "--page=" + page])


def language_menu():
    page = new_page()
    def row(parent, items, current, columns):
        grid = tk.Frame(parent, bg="black")
        grid.pack(fill="x", padx=6, pady=(0, 4))
        for i, (value, label, fn) in enumerate(items):
            b = big_button(grid, label, fn, BG_RUN if value == current else BG)
            b.config(font=MID)
            b.grid(row=i // columns, column=i % columns, sticky="nsew", padx=3, pady=3, ipady=8)
        for c in range(columns):
            grid.columnconfigure(c, weight=1, uniform="l")
    def title(text):
        tk.Label(page, text=text, font=("DejaVu Sans", 13), bg="black", fg="#bbb").pack(anchor="w", padx=12)
    def choose_language(code):
        if code != i18n.LANG:
            save_file(i18n.LANG_FILE, code + "\n")
            restart_bar("language")
    def choose_format(mode):
        i18n.set_hour_mode(mode)               # l'orologio si aggiorna da solo
        language_menu()
    title(t("Lingua"))
    row(page, [(code, name, lambda c=code: choose_language(c)) for code, name in i18n.LANGUAGES],
        i18n.LANG, 3)
    title(t("Formato ora"))
    row(page, [(m, label, lambda m=m: choose_format(m)) for m, label in
               (("auto", t("Automatico")), ("24", t("24 ore")), ("12", t("12 ore")))], i18n.HOUR_MODE, 3)
    title(t("Fuso orario"))
    zone = current_timezone()
    row(page, [(None, "%s   (%s)" % (zone, utc_offset(zone)), timezone_menu)], None, 1)
    big_button(page, t("Indietro"), system_menu).pack(side="bottom", fill="x", padx=9, pady=6, ipady=6)
    page.winfo_children()[-1].config(font=MID)


def timezone_menu(number=0):
    page = new_page()
    per = 8
    number = number if number * per < len(TIMEZONES) else 0
    current = current_timezone()
    grid = tk.Frame(page, bg="black")
    grid.pack(fill="both", expand=True, padx=4, pady=4)
    for c in (0, 1):
        grid.columnconfigure(c, weight=1, uniform="z")
    for r in range(per // 2):
        grid.rowconfigure(r, weight=1, uniform="z")
    def choose(zone):
        r = subprocess.run(["sudo", "-n", "timedatectl", "set-timezone", zone], capture_output=True)
        if r.returncode != 0:
            message_page(t("Cambio fuso orario non riuscito"), language_menu)
            return
        time.tzset()                           # l'orologio usa subito il nuovo fuso
        language_menu()
    for i, zone in enumerate(TIMEZONES[number * per:(number + 1) * per]):
        b = big_button(grid, "%s\n%s" % (zone.split("/")[-1].replace("_", " "), utc_offset(zone)),
                       lambda z=zone: choose(z), BG_RUN if zone == current else BG)
        b.config(font=("DejaVu Sans", 14, "bold"))
        b.grid(row=i // 2, column=i % 2, sticky="nsew", padx=4, pady=3)
    nav = tk.Frame(page, bg="black")
    nav.pack(fill="x", padx=4, pady=6)
    keys = [(t("Indietro"), language_menu), (t("Altre"), lambda: timezone_menu(number + 1))]
    for i, (label, fn) in enumerate(keys):
        b = big_button(nav, label, fn)
        b.config(font=MID)
        nav.columnconfigure(i, weight=1, uniform="n")
        b.grid(row=0, column=i, sticky="nsew", padx=3, ipady=8)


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
    message_page(t("Lettura delle reti..."), system_menu)
    def done(names):
        if names is None:
            message_page(t("Impossibile leggere la configurazione Wi-Fi"), system_menu)
            return
        page = new_page()
        tk.Label(page, text=wifi_link_text(names.get("link") or {}), font=("DejaVu Sans", 15), bg="black",
                 fg="white", justify="center").pack(pady=(8, 0))
        for slot, label in (("primary", t("Rete principale")), ("fallback", t("Rete di riserva"))):
            big_button(page, "%s\n%s" % (label, names[slot]), lambda slot=slot: wifi_scan(slot),
                       BG_RUN).pack(fill="both", expand=True, padx=30, pady=10)
        big_button(page, t("Indietro"), system_menu).pack(fill="x", padx=30, pady=10, ipady=14)
    wifi_call("status", None, done)


def wifi_link_text(link):
    if not link.get("ssid"):
        return t("Non collegato")
    dbm = link.get("signal", 0)
    quality = next(word for limit, word in ((-55, t("ottimo")), (-67, t("buono")), (-75, t("discreto")),
                                            (-999, t("debole"))) if dbm >= limit)
    return "%s   ·   %s\n%s   ·   %d Mbit/s" % (t("Collegato a %s") % link["ssid"],
                                               t("Indirizzo IP %s") % link.get("ip", ""),
                                               t("Segnale %d dBm (%s)") % (dbm, quality), link.get("speed", 0))


def wifi_scan(slot):
    message_page(t("Ricerca delle reti..."), wifi_menu)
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
        tk.Label(grid, text=t("Nessuna rete trovata"), font=BIG, bg="black", fg="white").grid(
            row=1, column=0, columnspan=2)
    nav = tk.Frame(page, bg="black")
    nav.pack(fill="x", padx=4, pady=6)
    keys = [(t("Indietro"), wifi_menu), (t("Cerca"), lambda: wifi_scan(slot)),
            (t("Altro nome"), lambda: wifi_name(slot))]
    if len(nets) > per:
        keys.append((t("Altre"), lambda: wifi_list(slot, nets, number + 1)))
    for i, (label, fn) in enumerate(keys):
        b = big_button(nav, label, fn)
        b.config(font=("DejaVu Sans", 16, "bold"))
        nav.columnconfigure(i, weight=1, uniform="n")
        b.grid(row=0, column=i, sticky="nsew", padx=3, ipady=14)


def wifi_name(slot):
    def save(text):
        if not text:
            return t("Scrivi il nome della rete")
        wifi_password(slot, text)
    text_page(t("Nome della rete Wi-Fi"), "", save, wifi_menu)


def wifi_message(text):
    """I messaggi dell'helper Wi-Fi arrivano in italiano: tradotti qui."""
    for template in ("Collegato a %s", "Errore: %s"):
        prefix = template[:-2]
        if text.startswith(prefix):
            return t(template) % text[len(prefix):]
    return t(text)


def wifi_password(slot, ssid):
    def save(password):
        if password and len(password) < 8:
            return t("Almeno 8 caratteri (vuota = rete aperta)")
        message_page(t("Collegamento a %s...\nPuo' richiedere circa un minuto.") % ssid)
        wifi_call("apply", {"slot": slot, "ssid": ssid, "password": password},
                  lambda r: message_page(wifi_message(r["message"]) if r else t("Errore nel cambio rete"),
                                         system_menu))
    text_page(t("Password di %s") % ssid, "", save, wifi_menu, secret=True)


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
        name = (cls.split(",")[-1].strip(' "') or t("finestra")).capitalize()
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


def system_info():
    """Disco, memoria e da quanto e' acceso, su due righe."""
    def gb(n):
        text = "%.1f GB" % (n / 1e9)
        return text if i18n.LANG == "en" else text.replace(".", ",")
    fs = os.statvfs("/")
    mem = {k: int(v.split()[0]) // 1024 for k, v in
           (line.split(":", 1) for line in open("/proc/meminfo")) if k in ("MemTotal", "MemAvailable")}
    up = int(float(open("/proc/uptime").read().split()[0])) // 60
    days, hours, minutes = up // 1440, up // 60 % 24, up % 60
    since = ((t("%d g") % days + " ") if days else "") + "%d h %02d min" % (hours, minutes)
    return "%s   ·   %s\n%s" % (t("Disco: %s liberi su %s") % (gb(fs.f_bavail * fs.f_frsize), gb(fs.f_blocks * fs.f_frsize)),
                                t("Memoria: %s liberi su %s") % ("%d MB" % mem["MemAvailable"], "%d MB" % mem["MemTotal"]),
                                t("Acceso da %s") % since)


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
        b = big_button(row, t("Chiudi"), None, BG_WARN)
        b.config(width=10, command=lambda b=b, do=do: (b.config(text="...", state="disabled"), do()))
        b.pack(side="right", ipady=14)
    if not apps:
        tk.Label(box, text=t("Nessuna applicazione aperta"), font=BIG, bg="black", fg="white").pack(expand=True)
    nav = tk.Frame(box, bg="black")
    nav.pack(side="bottom", fill="x", padx=8, pady=6)
    tk.Label(box, text=system_info(), font=("DejaVu Sans", 14), bg="black", fg="#bbb",
             justify="center").pack(side="bottom", pady=(0, 2))
    big_button(nav, t("Indietro"), system_menu).pack(side="left", fill="x", expand=True, ipady=8)
    big_button(nav, t("Aggiorna"), lambda: task_manager(page)).pack(side="left", fill="x", expand=True, ipady=8, padx=(8, 0))
    if len(apps) > per:
        big_button(nav, t("Altre"), lambda: task_manager(page + 1)).pack(side="left", fill="x", expand=True, ipady=8, padx=(8, 0))


def system():
    global syswin
    if close_sys():                               # ripremuto: chiudi
        return
    run("pkill -x matchbox-keyboa")               # coprirebbe i pulsanti
    syswin = tk.Toplevel(root, class_="JogglerSys", bg="black")
    syswin.title(t("Sistema"))
    system_menu()


# ---------------- desktop con orologio ----------------

WALLPAPER_DIR = H + "/public/wallpaper"   # sulla share; il photoframe la ignora
WALLPAPER_SIZE = (800, 480)


def sync_wallpaper(cv, wp):
    """Applica l'ultimo wallpaper.* salvato in WALLPAPER_DIR: sfondo di X e dell'orologio.
    Un file che non e' gia' un PNG 800x480 viene convertito in wallpaper.png (ritaglio centrato);
    WALLPAPER e' un collegamento simbolico a WALLPAPER_DIR/wallpaper.png."""
    try:
        names = [n for n in os.listdir(WALLPAPER_DIR)
                 if not n.startswith(".") and os.path.splitext(n)[0].lower() == "wallpaper"]
        stats = {n: os.stat(os.path.join(WALLPAPER_DIR, n)) for n in names}
    except OSError:
        return
    if not names:
        return
    # ctime e non mtime: copiando da Windows la data di modifica resta quella originale
    newest = max(names, key=lambda n: stats[n].st_ctime)
    sig = (newest, stats[newest].st_size, stats[newest].st_ctime)
    if sig == wp["applied"]:
        return
    if sig != wp["pending"]:          # aspetta un giro: la copia via rete potrebbe essere in corso
        wp["pending"] = sig
        return
    src = os.path.join(WALLPAPER_DIR, newest)
    target = os.path.join(WALLPAPER_DIR, "wallpaper.png")
    from PIL import Image, ImageOps
    Image.MAX_IMAGE_PIXELS = 40_000_000
    with Image.open(src) as im:
        ready = newest == "wallpaper.png" and im.format == "PNG" and im.size == WALLPAPER_SIZE
        if not ready:
            out = ImageOps.fit(ImageOps.exif_transpose(im).convert("RGB"), WALLPAPER_SIZE)
    if not ready:
        tmp = os.path.join(WALLPAPER_DIR, ".wallpaper-tmp.png")
        out.save(tmp, "PNG")
        os.replace(tmp, target)
        wp["pending"] = None          # il prossimo giro applica wallpaper.png
        return
    if not (os.path.islink(WALLPAPER) and os.readlink(WALLPAPER) == target):
        tmp = WALLPAPER + ".tmp"
        if os.path.lexists(tmp):
            os.remove(tmp)
        os.symlink(target, tmp)
        os.replace(tmp, WALLPAPER)
    subprocess.run(["xwallpaper", "--center", WALLPAPER])
    img = tk.PhotoImage(file=WALLPAPER)
    cv.image = img
    if wp["bg"] is None:
        wp["bg"] = cv.create_image(0, 0, image=img, anchor="nw")
        cv.tag_lower(wp["bg"])
    else:
        cv.itemconfig(wp["bg"], image=img)
    wp["applied"] = sig


def make_clock():
    """Finestra di tipo desktop: sta sotto tutte le applicazioni."""
    win = tk.Toplevel(root, class_="JogglerDesk")
    win.withdraw()
    win.attributes("-type", "desktop")
    win.geometry("800x432+0+48")
    cv = tk.Canvas(win, width=800, height=480, bd=0, highlightthickness=0, bg="black")
    try:
        cv.image = tk.PhotoImage(file=WALLPAPER)
        bg = cv.create_image(0, 0, image=cv.image, anchor="nw")
    except tk.TclError:
        bg = None

    def outlined(x, y, font):
        # contorno scuro per leggere il testo su qualunque sfondo: (id, dx, dy)
        ids = [(cv.create_text(x + dx, y + dy, font=font, fill="#00304c", anchor="n", justify="center"), dx, dy)
               for dx in (-3, 0, 3) for dy in (-3, 0, 3) if dx or dy]
        ids.append((cv.create_text(x, y, font=font, fill="#ffffff", anchor="n", justify="center"), 0, 0))
        return ids

    def put(ids, text, x, y):
        for i, dx, dy in ids:
            cv.itemconfig(i, text=text)
            cv.coords(i, x + dx, y + dy)

    # centrato nel quarto in alto a destra, un po' staccato dalla barra (coordinate schermo);
    # la data va su due righe perche' su una sola non starebbe nel quarto
    HOUR_Y, HOUR_SIZE, QUARTER = 68, 112, 392
    hour_font = tkfont.Font(family="DejaVu Sans", size=-HOUR_SIZE, weight="bold")
    ampm_font = tkfont.Font(family="DejaVu Sans", size=-40, weight="bold")
    hour = outlined(600, HOUR_Y, hour_font)
    ampm = outlined(600, HOUR_Y, ampm_font)     # AM/PM accanto all'ora, solo nel formato a 12 ore
    weekday = outlined(600, 200, ("DejaVu Sans", -34, "bold"))
    date = outlined(600, 256, ("DejaVu Sans", -34, "bold"))
    cv.place(x=0, y=0)
    win.deiconify()
    shown = [None, None]

    def show_time(text, suffix):
        gap = 10 if suffix else 0
        size = HOUR_SIZE
        hour_font.configure(size=-size)
        # ora e AM/PM insieme devono stare nel quarto: se serve, ora un po' piu' piccola
        while size > 60 and hour_font.measure(text) + gap + ampm_font.measure(suffix) > QUARTER:
            size -= 4
            hour_font.configure(size=-size)
        hw, sw = hour_font.measure(text), ampm_font.measure(suffix)
        left = 600 - (hw + gap + sw) / 2
        put(hour, text, left + hw / 2, HOUR_Y)
        # AM/PM sulla stessa linea di base delle cifre
        base = HOUR_Y + hour_font.metrics("ascent") - ampm_font.metrics("ascent")
        put(ampm, suffix, left + hw + gap + sw / 2, base)

    def tick():
        now = time.localtime()
        # il canvas e' in coordinate schermo, ovunque il window manager metta la finestra
        pos = (win.winfo_rootx(), win.winfo_rooty())
        if pos != shown[1]:
            cv.place(x=-pos[0], y=-pos[1])
            shown[1] = pos
        values = (time_parts(now), day_name(now), date_text(now))
        if values != shown[0]:
            show_time(*values[0])
            put(weekday, values[1], 600, 200)
            put(date, values[2], 600, 256)
            shown[0] = values
        root.after(1000, tick)

    tick()

    wp = {"pending": None, "applied": None, "bg": bg}

    def wallpaper_tick():
        try:
            sync_wallpaper(cv, wp)
        except Exception as e:        # uno sfondo illeggibile non deve fermare la barra
            print("sfondo:", e, flush=True)
            wp["applied"] = wp["pending"]
        root.after(3000, wallpaper_tick)

    wallpaper_tick()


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
items += [("photoframe", t("Photoframe"), lambda: press("photoframe")), (None, t("Desktop"), desktop),
          (None, t("Sistema"), system)]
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
if "--page=language" in sys.argv:              # riavviata dopo il cambio di lingua
    root.after(800, lambda: (system(), language_menu()))
root.mainloop()
