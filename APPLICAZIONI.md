# O2 Joggler "openframe": applicazioni e configurazione

Documento di contesto da fornire a un'altra chat. Rilevato il 5 dicembre 2026, aggiornato il 9 dicembre 2026. Non contiene password.

## Dispositivo
| Voce | Valore |
|---|---|
| Hardware | O2 Joggler (OpenPeak), Intel Atom Z520 1.33 GHz, i686 (32 bit), 490 MB RAM + zram |
| Schermo | 800x480 touch (Cypress OpenPeak), retroilluminazione `/sys/class/backlight/openframe-bl/` (1-32) |
| Disco | chiavetta USB: `/` 3,7 GB (circa 2,2 GB liberi), `/boot` 44 MB |
| Sistema | Debian 13 (trixie) per OpenFrame ([openframe-linux](https://github.com/birdslikewires/openframe-linux/blob/main/README.md)), kernel `6.18.x-openframe` |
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
| Terminale | `~/bin/joggler-term` (Python, GTK3 + VTE): barra di scorrimento sempre visibile, colori da `~/.config/joggler-term` | |
| Tastiera | `matchbox-keyboard`, layout in `~/.matchbox/keyboard.xml` | 0.2 |
| Photoframe | `~/bin/photoframe.py` (pygame + Pillow): immagini di `~/public` a rotazione con dissolvenza, un tocco chiude | |
| Desktop | minimizza tutto e mostra sfondo e orologio | |
| Sistema | calibra touch, spegni schermo, applicazioni (con disco, memoria e da quanto è acceso), aggiornamenti, indirizzi (pagina iniziale del browser, stream), rete Wi-Fi (stato del collegamento; rete principale e di riserva con ripristino se non si collega), schermo, immagini (photoframe e sfondo), lingua e ora, colori del terminale, cartella condivisa, password utente, riavvia, spegni: vedi README | |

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
| `~/.local/share/wallpapers/` | `wallpaper-originale.png` (incluso nel repository), `wallpaper-precedente.png`; `wallpaper.png` è un collegamento a `~/public/wallpaper/wallpaper.png` |
| `~/.config/mpv/touch-input.conf` | doppio tocco o tasto destro chiude `mpv` |
| `/etc/systemd/system/kiosk.service` (+ `.d/`) | sessione kiosk |
| `/usr/local/sbin/of-wifi-failover` | script di failover |
| `/etc/netplan/network.yaml` | rete, con la chiave Wi-Fi derivata (PSK) al posto della password; root, 600. `/boot/network.yaml` viene tolto: vedi README, "Dove è salvata la password del Wi-Fi" |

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
- La rete si modifica in `/etc/netplan/network.yaml` (o da *Sistema > Rete Wi-Fi*): `joggler-netplan` non la riscrive da `/boot`.
- Repository di installazione: `o2-joggler-setup`.

## Aggiunte del 9 dicembre 2026
- Interfaccia in 6 lingue (`~/bin/joggler_i18n.py`, lingua in `~/.config/joggler-lang`, formato ora in `~/.config/joggler-clock`).
- Terminale `joggler-term` (GTK3 + VTE), file manager `pcmanfm` con icone `elementary-xfce`.
- Menu Sistema riorganizzato: aggiornamenti, schermo, immagini, lingua e ora, cartella condivisa.
- Sfondo in `~/public/wallpaper/` (ignorata dal photoframe), applicato e convertito in automatico.
- Wi-Fi: nessuna copia in `/boot`, password salvata come PSK (`joggler-wifi protect`, `joggler-netplan`).
- Pacchetti aggiunti: `gir1.2-vte-2.91`, `pcmanfm`, `elementary-xfce-icon-theme`.

## Aggiunte del 10 dicembre 2026
- Touch con driver `evdev` (`xserver-xorg-input-evdev`) e `/etc/X11/xorg.conf.d/50-joggler-touch.conf`: tocco lungo (700 ms, dito fermo entro 800 unità del touch, circa 20 pixel; il touch va da 0 a 32639) = tasto destro. La calibrazione (`~/bin/calibra`, `xinput_calibrator`) scrive ora le proprietà `Evdev Axis Calibration`.
