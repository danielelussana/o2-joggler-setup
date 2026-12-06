# O2 Joggler "openframe": applicazioni e configurazione

Documento di contesto da fornire a un'altra chat. Rilevato il 5 dicembre 2026. Non contiene password.

## Dispositivo
| Voce | Valore |
|---|---|
| Hardware | O2 Joggler (OpenPeak), Intel Atom Z520 1.33 GHz, i686 (32 bit), 490 MB RAM + zram |
| Schermo | 800x480 touch (Cypress OpenPeak), retroilluminazione `/sys/class/backlight/openframe-bl/` (1-32) |
| Disco | chiavetta USB: `/` 3,7 GB (circa 2,2 GB liberi), `/boot` 44 MB |
| Sistema | applicazioni, spegni schermo, pagina iniziale del browser, indirizzo dello stream, reti Wi-Fi (con ripristino se non si collega), calibrazione touch, password utente, colori del terminale, riavvia, spegni | |
| Repository apt extra | `kernel.openbeak.net` e `linux.openbeak.net` |
| Rete | `eth0` (r8169), `wlan0` (Ralink RT2770, rt2800usb); netplan + systemd-networkd |
| Fuso | Europe/Rome |
| Accesso | SSH, utente `of`, sudo senza password (`/etc/sudoers.d/of-nopasswd`) |

Gli indirizzi sono assegnati via DHCP.

## Applicazioni in esecuzione
| Processo | RAM circa | Ruolo |
|---|---|---|
| `Xorg :0 -nocursor vt1` | 55 MB | server grafico, avviato da `kiosk.service` tramite `startx` |
| `matchbox-window-manager` | 11 MB | window manager senza barre del titolo né cursore |
| `python3 ~/bin/joggler-bar.py` | 23 MB | barra touch, desktop con orologio, risparmio schermo |
| `sh ~/.xinitrc` | 2 MB | ciclo che avvia `mpv` quando lo stream risponde |
| `of-wifi-failover` (bash) | 4 MB | preferenza Wi-Fi primaria / riserva |
| `wpa_supplicant` (netplan, wlan0) | 10 MB | Wi-Fi |
| `sshd`, `cron`, `dbus`, `systemd-networkd`, `-resolved`, `-timesyncd`, `-journald`, `-logind`, `-udevd` | | sistema |

## Applicazioni avviabili dalla barra (non sempre in esecuzione)
| Pulsante | Programma | Versione |
|---|---|---|
| Stream | `mpv`, flusso MJPEG via HTTP (URL in `~/.config/joggler-stream.url`) | 0.40.0 |
| Browser | `~/bin/joggler-browser` (Python, GTK3 + WebKitGTK): barra con indietro, avanti, ricarica, home e indirizzo (tastiera a schermo al tocco); pagina iniziale da `~/.config/netsurf/Choices`. `netsurf-gtk` resta installato | |
| Terminale | `xterm -fa DejaVuSansMono -fs 14` | 398 |
| Tastiera | `matchbox-keyboard`, layout in `~/.matchbox/keyboard.xml` | 0.2 |
| Photoframe | `~/bin/photoframe.py` (pygame + Pillow): immagini di `~/public` a rotazione con dissolvenza, un tocco chiude | |
| Desktop | minimizza tutto e mostra sfondo e orologio | |
| Sistema | applicazioni, spegni schermo, pagina iniziale del browser, indirizzo dello stream, reti Wi-Fi (con ripristino se non si collega), calibrazione touch, password utente, colori del terminale, riavvia, spegni | |

Altri strumenti installati: `htop`, `mpg123`, `alsa-utils`, `gxmessage`, `xwallpaper`, `xdotool`.

## Servizi abilitati
- `kiosk.service` (personalizzato, con drop-in `10-stop.conf` per fermare `xinit`).
- `of-wifi-failover.service` (personalizzato).
- Di OpenFrame (pacchetto `openframe-scripts`): `of-expand`, `of-identifier`, `of-netplan`, `of-provision`.
- Standard: `ssh`, `cron`, `networking`, `systemd-resolved`, `systemd-timesyncd`, `wpa_supplicant`, `zramswap`.
- Timer: `apt-daily`, `apt-daily-upgrade`, `dpkg-db-backup`, `e2scrub_all`, `fstrim`, `logrotate`.

## File personalizzati
| Percorso sul Joggler | Contenuto |
|---|---|
| `~/.xinitrc` | niente blank X, wallpaper, barra, ciclo dello stream |
| `~/bin/joggler-bar.py` | barra (originale in `.orig`) |
| `~/joggler.conf` | orari notte, luminosità, tempi; riletto a caldo |
| `~/.matchbox/keyboard.xml` | tastiera a schermo |
| `~/.local/share/wallpapers/` | sfondi (non inclusi nel repository) |
| `~/.config/mpv/touch-input.conf` | doppio tocco o tasto destro chiude `mpv` |
| `/etc/systemd/system/kiosk.service` (+ `.d/`) | sessione kiosk |
| `/usr/local/sbin/of-wifi-failover` | script di failover |
| `/boot/network.yaml` | rete, con password: sorgente copiata in `/etc/netplan/` a ogni avvio da `of-netplan` |

## Comportamento
- **Wi-Fi:** una rete primaria e una di riserva, definite in `/etc/of-wifi-failover.conf` nella versione del repository (nello script installato prima del repository sono scritte direttamente nel file). Il failover agisce solo se `eth0` non è collegata: controlla ogni 20 s, cambia dopo 3 errori, ritenta la primaria dopo 5-30 minuti.
- **Schermo:** notte 19:00-9:30 (luminosità 16, spento dopo 60 s). Giorno: 32, attenuato a 8 dopo 120 s, spento dopo 600 s; lo stream in primo piano lo tiene acceso.
- **Stream:** `/tmp/joggler-stream.off` lo sospende.

## Aggiunte del 5 dicembre 2026 (sera)
- Share Samba `public` (`/home/of/public`), senza credenziali; servizi `smbd` e `nmbd`; `/home/of` ha permessi 711.
- Pacchetti aggiunti: `samba`, `python3-pygame`, `python3-pil`.
- `/usr/local/sbin/joggler-wifi`: helper per il cambio rete; nomi delle reti in `/etc/of-wifi-failover.conf`.
- mDNS in sola risoluzione per i nomi `.local`.
- Colori del terminale in `~/.config/joggler-term`.

## Vincoli per chi modifica
- Un'installazione apt corposa può esaurire la memoria: installare pochi pacchetti alla volta.
- CPU lenta e poca RAM: evitare browser moderni, Electron e decodifiche pesanti; `mpv` usa `--vo=x11 --hwdec=no`.
- Architettura i686.
- Dopo modifiche a interfaccia o `.xinitrc`: `sudo systemctl restart kiosk`.
- Una modifica a `/etc/netplan/network.yaml` si perde al riavvio: modificare `/boot/network.yaml`.
- Repository di installazione: `o2-joggler-setup`.
