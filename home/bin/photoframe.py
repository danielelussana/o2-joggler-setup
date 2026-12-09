#!/usr/bin/python3
# Cornice digitale: mostra a rotazione le immagini di ~/public con dissolvenza.
# Un tocco sullo schermo chiude.
import configparser, os, random, sys, time

os.environ.setdefault("SDL_VIDEO_X11_WMCLASS", "photoframe")
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")
import pygame
from PIL import Image, ImageOps
from joggler_i18n import t

H = os.path.expanduser("~")
FOLDER = H + "/public"
CONFIG = H + "/joggler.conf"
EXTENSIONS = (".jpg", ".jpeg", ".png", ".gif", ".bmp", ".webp", ".tif", ".tiff")
Image.MAX_IMAGE_PIXELS = 40_000_000      # i file arrivano da una share senza password


def settings():
    ini = configparser.ConfigParser(inline_comment_prefixes=("#", ";"), interpolation=None)
    seconds, fade, shuffle = 10.0, 1.5, True
    try:
        ini.read(CONFIG, encoding="utf-8")
        seconds = max(2.0, ini.getfloat("photoframe", "secondi", fallback=seconds))
        fade = min(5.0, max(0.0, ini.getfloat("photoframe", "dissolvenza", fallback=fade)))
        shuffle = ini.get("photoframe", "casuale", fallback="si").strip().lower() not in ("no", "0", "false")
    except (configparser.Error, ValueError, UnicodeError):
        pass
    return seconds, fade, shuffle


def images():
    """Solo file immagine; niente file nascosti ne' collegamenti simbolici."""
    found = []
    for base, dirs, files in os.walk(FOLDER):
        dirs[:] = [d for d in dirs if not d.startswith(".")
                   and not (base == FOLDER and d == "wallpaper")]   # sfondo del desktop
        for name in files:
            path = os.path.join(base, name)
            if not name.startswith(".") and name.lower().endswith(EXTENSIONS) and not os.path.islink(path):
                found.append(path)
    return sorted(found)


def load(path, size):
    """Immagine adattata allo schermo su fondo nero, oppure None se illeggibile."""
    try:
        with Image.open(path) as im:
            im.draft("RGB", (max(size), max(size)))      # JPEG grandi: decodifica ridotta
            im = ImageOps.exif_transpose(im)
            im.thumbnail(size)
            im = im.convert("RGBA")
        picture = pygame.image.frombuffer(im.tobytes(), im.size, "RGBA")
        frame = pygame.Surface(size).convert()
        frame.fill((0, 0, 0))
        frame.blit(picture, ((size[0] - im.width) // 2, (size[1] - im.height) // 2))
        return frame
    except Exception as e:                               # file rotto, enorme o ancora in copia
        print("immagine saltata:", os.path.basename(path), type(e).__name__, flush=True)
        return None


def wait(seconds):
    """Attende restando reattivo; esce al tocco."""
    end = time.monotonic() + seconds
    while True:
        for event in pygame.event.get():
            if event.type in (pygame.QUIT, pygame.MOUSEBUTTONUP, pygame.KEYDOWN):
                pygame.quit()
                sys.exit(0)
        left = end - time.monotonic()
        if left <= 0:
            return
        time.sleep(min(0.05, left))


def transition(screen, old, new, fade):
    start = time.monotonic()
    while fade:
        t = (time.monotonic() - start) / fade            # a tempo: la durata non dipende dalla CPU
        if t >= 1:
            break
        screen.blit(old, (0, 0))
        new.set_alpha(int(255 * t))
        screen.blit(new, (0, 0))
        pygame.display.flip()
        wait(0.01)
    new.set_alpha(None)
    screen.blit(new, (0, 0))
    pygame.display.flip()


def notice(size):
    frame = pygame.Surface(size).convert()
    frame.fill((0, 0, 0))
    font = pygame.font.SysFont("dejavusans", 28)
    for i, text in enumerate((t("Nessuna immagine"), t("Copia le foto nella cartella condivisa \"public\""),
                              t("Tocca per chiudere"))):
        line = font.render(text, True, (255, 255, 255))
        frame.blit(line, line.get_rect(center=(size[0] // 2, size[1] // 2 - 60 + i * 60)))
    return frame


def main():
    pygame.display.init()
    pygame.font.init()
    screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
    pygame.mouse.set_visible(False)
    size = screen.get_size()
    current = screen.copy()
    shown, queue = None, []
    while True:
        seconds, fade, shuffle = settings()
        available = images()                             # riletta a ogni giro: le foto nuove entrano da sole
        queue = [p for p in queue if p in available]
        if not queue:
            queue = available[:]                       # gia' in ordine alfabetico
            if shuffle:
                random.shuffle(queue)
            if shuffle and len(queue) > 1 and queue[0] == shown:
                queue.append(queue.pop(0))
        frame = None
        while queue and frame is None:
            path = queue.pop(0)
            if path == shown and len(available) == 1:
                wait(seconds)
                break
            frame = load(path, size)
            if frame:
                shown = path
        if frame is None:
            if available and shown in available:
                wait(1)
                continue
            frame, shown = notice(size), None
        transition(screen, current, frame, fade)
        current = frame
        wait(seconds if shown else 5)


if __name__ == "__main__":
    main()
