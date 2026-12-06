#!/usr/bin/env bash
# Applica le personalizzazioni a un O2 Joggler con OpenFrame (Debian 13).
# Da eseguire sul Joggler come utente "of" (con sudo):  ./install.sh
# Non tocca la rete: vedi network.yaml.example.
set -euo pipefail
SRC="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
[[ $EUID -ne 0 ]] || { echo "eseguire come utente normale, non root" >&2; exit 1; }
[[ "$(id -un)" == of ]] || { echo "i file di sistema si aspettano l'utente 'of'" >&2; exit 1; }

echo "== pacchetti"
sudo apt-get update
# un pacchetto alla volta: con 490 MB di RAM un'installazione grossa puo' esaurire la memoria
for pkg in \
    xinit xserver-xorg-core xserver-xorg-input-libinput xserver-xorg-video-fbdev x11-utils x11-xserver-utils \
    matchbox-window-manager matchbox-keyboard python3-tk libxss1 xdotool xwallpaper xterm \
    netsurf-gtk python3-gi gir1.2-gtk-3.0 gir1.2-webkit2-4.1 mpv curl samba python3-pygame python3-pil \
    xinput xinput-calibrator fonts-dejavu-core mpg123 alsa-utils htop; do
    sudo apt-get install -y --no-install-recommends "$pkg"
done

echo "== file utente"
backup="$HOME/joggler-backup-$(date +%Y%m%d-%H%M%S)"
(cd "$SRC/home" && find . -type f -print0) | while IFS= read -r -d '' f; do
    f="${f#./}"
    # le impostazioni locali non vengono sovrascritte
    [[ "$f" == joggler.conf && -e "$HOME/$f" ]] && continue
    if [[ -e "$HOME/$f" ]]; then
        mkdir -p "$backup/$(dirname "$f")"
        cp -p "$HOME/$f" "$backup/$f"
    fi
    mkdir -p "$HOME/$(dirname "$f")"
    cp "$SRC/home/$f" "$HOME/$f"
done
chmod +x "$HOME/bin/joggler-bar.py" "$HOME/bin/calibra" "$HOME/bin/photoframe.py" "$HOME/bin/joggler-browser"
mkdir -p "$HOME/public"

mkdir -p "$HOME/.config/netsurf"
[[ -e "$HOME/.config/netsurf/Choices" ]] || cp "$SRC/examples/netsurf-Choices" "$HOME/.config/netsurf/Choices"
[[ -e "$HOME/.config/joggler-stream.url" ]] || cp "$SRC/examples/joggler-stream.url" "$HOME/.config/joggler-stream.url"

echo "== file di sistema"
sudo install -D -m 644 "$SRC/system/etc/systemd/system/kiosk.service" /etc/systemd/system/kiosk.service
sudo install -D -m 644 "$SRC/system/etc/systemd/system/kiosk.service.d/10-stop.conf" /etc/systemd/system/kiosk.service.d/10-stop.conf
sudo install -D -m 644 "$SRC/system/etc/systemd/system/of-wifi-failover.service" /etc/systemd/system/of-wifi-failover.service
sudo install -D -m 755 "$SRC/system/usr/local/sbin/of-wifi-failover" /usr/local/sbin/of-wifi-failover
sudo install -D -m 755 "$SRC/system/usr/local/sbin/joggler-wifi" /usr/local/sbin/joggler-wifi
# mDNS: risoluzione dei nomi .local / resolve .local names
sudo install -D -m 644 "$SRC/system/etc/systemd/resolved.conf.d/mdns.conf" /etc/systemd/resolved.conf.d/mdns.conf
for i in eth0 wlan0; do
    sudo install -D -m 644 "$SRC/system/etc/systemd/network/mdns.conf" "/etc/systemd/network/10-netplan-$i.network.d/mdns.conf"
done
sudo systemctl restart systemd-resolved
sudo networkctl reload
[[ -e /etc/of-wifi-failover.conf ]] || sudo install -m 644 "$SRC/examples/of-wifi-failover.conf" /etc/of-wifi-failover.conf
# share pubblica / public share
[[ ! -e /etc/samba/smb.conf || -e /etc/samba/smb.conf.orig ]] || sudo cp /etc/samba/smb.conf /etc/samba/smb.conf.orig
sudo install -m 644 "$SRC/system/etc/samba/smb.conf" /etc/samba/smb.conf
chmod 711 "$HOME"
sudo systemctl enable smbd nmbd
sudo systemctl restart smbd nmbd
sudo timedatectl set-timezone Europe/Rome

sudo systemctl daemon-reload
sudo systemctl enable kiosk.service of-wifi-failover.service
sudo systemctl restart of-wifi-failover.service kiosk.service

echo "Wi-Fi failover: set the network names in /etc/of-wifi-failover.conf, then: sudo systemctl restart of-wifi-failover"
echo "Fatto. Backup dei file sostituiti (se c'erano): $backup"
