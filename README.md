# o2-joggler-setup

[English](#english) · [Italiano](#italiano)

## English

Customisations for an O2 Joggler: a touch kiosk interface with a top bar, a web browser with address bar, a terminal, a file manager, a clock desktop, screen power saving, an on-screen keyboard, a video stream viewer, a photo frame, a public file share, on-screen settings and Wi-Fi failover. The interface is available in Italian, English, French, German, Spanish and Portuguese. Code comments and the full inventory ([APPLICAZIONI.md](APPLICAZIONI.md)) are in Italian.

| Desktop | System menu |
|---|---|
| ![Desktop with clock and wallpaper](docs/screenshot-desktop.png) | ![System menu](docs/screenshot-system.png) |

### Based on OpenFrame
This project is **not** an operating system. It builds on the Debian image for OpenFrame devices by birdslikewires: [openframe-linux](https://github.com/birdslikewires/openframe-linux/blob/main/README.md). Install that image first, following its instructions; this repository only adds the interface and settings on top of it. OpenFrame's own components keep their own licences.

### Credits
- **Wallpaper** (`home/.local/share/wallpapers/wallpaper-originale.png`): made by the author of this repository.
- **Sample photos for the photo frame** (`examples/photoframe/`): Kyoto, the author's Siberian cat.

### Install
Start from a fresh OpenFrame installation, connected to the network, logged in as user `of`:

```bash
sudo apt-get update && sudo apt-get install -y git
git clone https://github.com/danielelussana/o2-joggler-setup.git
cd o2-joggler-setup
./install.sh
```

The installer has only been syntax-checked, not yet run on a fresh system.

### Manual steps
1. **Wi-Fi:** before the first boot, put your networks in `/boot/network.yaml` as OpenFrame expects (template: `examples/network.yaml.example`). `install.sh` then removes the file from `/boot` (see below). Later changes are made from *System > Wi-Fi network*.
2. **Wi-Fi failover:** set the same network names in `/etc/of-wifi-failover.conf`, then `sudo systemctl restart of-wifi-failover`.
3. **Touch:** press *System > Calibrate touch*. A long touch (0.7 s, finger still) acts as the right mouse button, for context menus such as the file manager's: `/etc/X11/xorg.conf.d/50-joggler-touch.conf` switches the touchscreen to the `evdev` driver, because `libinput` has no such option. Short taps register when the finger is lifted.
4. Everything else can be set from the *System* menu.

### The System menu
The *System* button on the bar opens:

| Button | What it does |
|---|---|
| Calibrate touch | runs the touchscreen calibration |
| Screen off | turns the backlight off until the next touch |
| Apps | open applications with their memory use and a *Close* button; disk space, free memory and uptime |
| Updates | looks for system updates and installs them, showing progress; tells when a restart is needed |
| Addresses | browser home page and stream address |
| Wi-Fi network | current connection (network, IP address, signal, speed); choice of the main and the fallback network, with automatic rollback if the new network does not connect |
| Screen | day and night brightness, dimming and switch-off delays, night start and end |
| Pictures | photo frame: seconds per photo, fade, random or alphabetical order; wallpaper chosen from thumbnails of the photos in the share, plus *Original* and *Previous* |
| Language & time | interface language, 12/24-hour clock, time zone |
| Terminal colors | colour scheme of the terminal |
| Shared folder | turns the public share on or off |
| User password | changes the password of user `of` |
| Restart, Shut down | ask for a second tap before acting |

Screen and photo frame values are saved in `~/joggler.conf`, which can also be edited by hand and is re-read without restarting.

### Where the Wi-Fi password is stored
OpenFrame reads the networks from `/boot/network.yaml` and, at every boot, its `of-netplan` service copies that file to `/etc/netplan/` and then writes it back to `/boot`. `/boot` is a FAT partition without permissions: anyone holding the USB stick can read the passwords in clear text.

This setup changes that:
- the networks are kept **only** in `/etc/netplan/network.yaml`, readable by root only (mode 600);
- instead of the password, the file holds the **WPA2 key derived from it (PSK, 64 hex digits)**, the same value `wpa_passphrase` produces. The password cannot be recovered from it, but the key is enough to join that network, so the file must stay private. WPA3-only (SAE) networks need the real password and are not supported this way;
- `of-netplan` is replaced, through the drop-in `/etc/systemd/system/of-netplan.service.d/10-joggler.conf`, by `/usr/local/sbin/joggler-netplan`, which applies the configuration without copying it to `/boot`. Deleting the drop-in restores OpenFrame's behaviour;
- `install.sh` converts existing passwords (`joggler-wifi protect`) and erases `/boot/network.yaml` with `shred`. On flash memory, old copies may survive in blocks the stick has remapped;
- while the system runs, netplan also writes the key to `/run/netplan/wpa-wlan0.conf` (RAM only, root only).

### Public share and photo frame
Images copied to the `public` share (`\\DEVICE\public`) are shown by the *Photoframe* button; tap to close. The `public/wallpaper` folder is skipped: the desktop uses the newest `wallpaper.*` saved there, converted to 800x480 automatically.
**Warning:** the share needs no password: anyone on the local network can read, upload and delete files. Never expose it to untrusted networks; it can be turned off from *System > Shared folder*. Some Windows editions block guest access.

### Layout
- `home/`: files copied to the home directory of `of`
- `system/`: systemd units and system scripts
- `examples/`: templates to adapt and sample photos

Not included: passwords, the author's network names and addresses, SSH keys, browser data.

### License
[GNU AGPL v3](LICENSE) or later, for code and documentation. Third-party components keep their own licences.

## Italiano

Personalizzazioni di un O2 Joggler: interfaccia kiosk touch con barra in alto, browser con barra degli indirizzi, terminale, file manager, desktop con orologio, risparmio schermo, tastiera a schermo, visualizzazione di un flusso video, cornice digitale, cartella condivisa pubblica, impostazioni a schermo e failover Wi-Fi. L'interfaccia è in italiano, inglese, francese, tedesco, spagnolo e portoghese. L'inventario completo è in [APPLICAZIONI.md](APPLICAZIONI.md).

| Desktop | Menu Sistema |
|---|---|
| ![Desktop con orologio e sfondo](docs/screenshot-desktop.png) | ![Menu Sistema](docs/screenshot-system.png) |

### Basato su OpenFrame
Questo progetto **non** è un sistema operativo. Si appoggia all'immagine Debian per i dispositivi OpenFrame di birdslikewires: [openframe-linux](https://github.com/birdslikewires/openframe-linux/blob/main/README.md). Va installata prima quell'immagine, seguendo le sue istruzioni; questo repository aggiunge solo interfaccia e impostazioni. I componenti di OpenFrame mantengono le proprie licenze.

### Crediti
- **Sfondo** (`home/.local/share/wallpapers/wallpaper-originale.png`): realizzato dall'autore di questo repository.
- **Foto di esempio del photoframe** (`examples/photoframe/`): Kyoto, la gatta siberiana dell'autore.

### Installazione
Partendo da OpenFrame appena installato, connesso in rete, come utente `of`:

```bash
sudo apt-get update && sudo apt-get install -y git
git clone https://github.com/danielelussana/o2-joggler-setup.git
cd o2-joggler-setup
./install.sh
```

Dell'installer è stata controllata solo la sintassi: non è ancora stato eseguito su un sistema pulito.

### Passi manuali
1. **Wi-Fi:** prima del primo avvio, scrivere le reti in `/boot/network.yaml` come prevede OpenFrame (modello: `examples/network.yaml.example`). `install.sh` poi toglie il file da `/boot` (vedi sotto). I cambi successivi si fanno da *Sistema > Rete Wi-Fi*.
2. **Failover Wi-Fi:** inserire gli stessi nomi di rete in `/etc/of-wifi-failover.conf`, poi `sudo systemctl restart of-wifi-failover`.
3. **Touch:** premere *Sistema > Calibra touch*. Un tocco lungo (0,7 s, dito fermo) vale come tasto destro del mouse, per i menu contestuali come quelli del file manager: `/etc/X11/xorg.conf.d/50-joggler-touch.conf` passa il touch al driver `evdev`, perché `libinput` non ha questa opzione. I tocchi brevi valgono quando si alza il dito.
4. Tutto il resto si regola dal menu *Sistema*.

### Il menu Sistema
Il pulsante *Sistema* della barra apre:

| Pulsante | Cosa fa |
|---|---|
| Calibra touch | avvia la calibrazione dello schermo touch |
| Spegni schermo | spegne la retroilluminazione fino al tocco successivo |
| Applicazioni | applicazioni aperte con la memoria usata e il tasto *Chiudi*; spazio su disco, memoria libera e da quanto è acceso |
| Aggiornamenti | cerca gli aggiornamenti di sistema e li installa mostrando l'avanzamento; avvisa se serve un riavvio |
| Indirizzi | pagina iniziale del browser e indirizzo dello stream |
| Rete Wi-Fi | collegamento in corso (rete, indirizzo IP, segnale, velocità); scelta della rete principale e di quella di riserva, con ripristino automatico se la nuova rete non si collega |
| Schermo | luminosità di giorno e di notte, tempi di attenuazione e spegnimento, inizio e fine della notte |
| Immagini | photoframe: secondi per foto, dissolvenza, ordine casuale o alfabetico; sfondo scelto tra le miniature delle foto della cartella condivisa, più *Originale* e *Precedente* |
| Lingua e ora | lingua dell'interfaccia, ora a 12 o 24 ore, fuso orario |
| Colori terminale | combinazione di colori del terminale |
| Cartella condivisa | attiva o disattiva la share pubblica |
| Password utente | cambia la password dell'utente `of` |
| Riavvia, Spegni | chiedono un secondo tocco prima di agire |

I valori di schermo e photoframe sono salvati in `~/joggler.conf`, modificabile anche a mano e riletto senza riavviare.

### Dove è salvata la password del Wi-Fi
OpenFrame legge le reti da `/boot/network.yaml` e, a ogni avvio, il suo servizio `of-netplan` copia il file in `/etc/netplan/` e poi lo riscrive in `/boot`. `/boot` è una partizione FAT senza permessi: chi ha in mano la chiavetta USB legge le password in chiaro.

Questa configurazione lo cambia:
- le reti stanno **solo** in `/etc/netplan/network.yaml`, leggibile solo da root (permessi 600);
- al posto della password il file contiene la **chiave WPA2 derivata (PSK, 64 cifre esadecimali)**, lo stesso valore che produce `wpa_passphrase`. Dalla chiave non si risale alla password, ma basta per collegarsi a quella rete: il file va comunque tenuto riservato. Le reti solo WPA3 (SAE) richiedono la password vera e così non sono supportate;
- `of-netplan` viene sostituito, con il drop-in `/etc/systemd/system/of-netplan.service.d/10-joggler.conf`, da `/usr/local/sbin/joggler-netplan`, che applica la configurazione senza copiarla in `/boot`. Cancellando il drop-in si torna al comportamento di OpenFrame;
- `install.sh` converte le password già presenti (`joggler-wifi protect`) e cancella `/boot/network.yaml` con `shred`. Sulle memorie flash possono restare vecchie copie nei blocchi che la chiavetta ha rimappato;
- mentre il sistema è acceso, netplan scrive la chiave anche in `/run/netplan/wpa-wlan0.conf` (solo in RAM, solo root).

### Cartella pubblica e cornice digitale
Le immagini copiate nella share `public` (`\\DISPOSITIVO\public`) vengono mostrate dal pulsante *Photoframe*; un tocco chiude. La cartella `public/wallpaper` viene saltata: il desktop usa l'ultimo `wallpaper.*` salvato lì, adattato da solo a 800x480.
**Attenzione:** la share è senza password: chiunque nella rete locale può leggere, caricare e cancellare file. Non esporla a reti non fidate; si spegne da *Sistema > Cartella condivisa*. Alcune edizioni di Windows bloccano l'accesso come ospite.

### Struttura
- `home/`: file copiati nella home di `of`
- `system/`: unit systemd e script di sistema
- `examples/`: modelli da adattare e foto di esempio

Non inclusi: password, nomi e indirizzi delle reti dell'autore, chiavi SSH, dati del browser.

### Licenza
[GNU AGPL v3](LICENSE) o successiva, per codice e documentazione. I componenti di terzi mantengono le proprie licenze.
