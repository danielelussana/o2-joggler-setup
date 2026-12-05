# o2-joggler-setup

[English](#english) · [Italiano](#italiano)

## English

Customisations for an O2 Joggler running OpenFrame (Debian 13): touch kiosk interface, clock desktop, screen power saving, on-screen keyboard, video stream viewer and Wi-Fi failover. The interface texts, code comments and the full inventory ([APPLICAZIONI.md](APPLICAZIONI.md)) are in Italian.

### Install
Start from a fresh OpenFrame installation, connected to the network, logged in as user `of`:

```bash
sudo apt-get update && sudo apt-get install -y git
git clone https://github.com/danielelussana/o2-joggler-setup.git   # a private repository needs a token
cd o2-joggler-setup
./install.sh
```

The installer has only been syntax-checked, not yet run on a fresh system.

### Manual steps
1. **Wi-Fi:** adapt `examples/network.yaml.example`, save it as `/boot/network.yaml` with your own networks and passwords, then reboot. A mistake can leave the device offline, so keep an Ethernet cable at hand.
2. **Wi-Fi failover:** set the same network names in `/etc/of-wifi-failover.conf`, then `sudo systemctl restart of-wifi-failover`.
3. **Stream:** put the address in `~/.config/joggler-stream.url`.
4. **Touch:** press the *Calibra* button.
5. **Screen:** adjust `~/joggler.conf`.
6. **Wallpaper (optional):** copy an 800x480 PNG to `~/.local/share/wallpapers/wallpaper.png`.

### Layout
- `home/`: files copied to the home directory of `of`
- `system/`: systemd units and system scripts
- `examples/`: templates to adapt

Not included: passwords, network addresses of the author, SSH keys, browser data, wallpapers. The OpenFrame base image must be installed separately.

### License
[GNU AGPL v3](LICENSE) or later. Third-party components keep their own licenses.

## Italiano

Personalizzazioni di un O2 Joggler con OpenFrame (Debian 13): interfaccia kiosk touch, desktop con orologio, risparmio schermo, tastiera a schermo, visualizzazione di un flusso video e failover Wi-Fi. L'inventario completo è in [APPLICAZIONI.md](APPLICAZIONI.md).

### Installazione
Partendo da OpenFrame appena installato, connesso in rete, come utente `of`:

```bash
sudo apt-get update && sudo apt-get install -y git
git clone https://github.com/danielelussana/o2-joggler-setup.git   # se il repository è privato serve un token
cd o2-joggler-setup
./install.sh
```

Dell'installer è stata controllata solo la sintassi: non è ancora stato eseguito su un sistema pulito.

### Passi manuali
1. **Wi-Fi:** adattare `examples/network.yaml.example`, salvarlo come `/boot/network.yaml` con le proprie reti e password, poi riavviare. Un errore può lasciare il dispositivo offline: tenere a portata un cavo ethernet.
2. **Failover Wi-Fi:** inserire gli stessi nomi di rete in `/etc/of-wifi-failover.conf`, poi `sudo systemctl restart of-wifi-failover`.
3. **Stream:** scrivere l'indirizzo in `~/.config/joggler-stream.url`.
4. **Touch:** premere il pulsante *Calibra*.
5. **Schermo:** regolare `~/joggler.conf`.
6. **Sfondo (facoltativo):** copiare un PNG 800x480 in `~/.local/share/wallpapers/wallpaper.png`.

### Struttura
- `home/`: file copiati nella home di `of`
- `system/`: unit systemd e script di sistema
- `examples/`: modelli da adattare

Non inclusi: password, indirizzi di rete dell'autore, chiavi SSH, dati del browser, sfondi. L'immagine di base OpenFrame va installata a parte.

### Licenza
[GNU AGPL v3](LICENSE) o successiva. I componenti di terzi mantengono le proprie licenze.
