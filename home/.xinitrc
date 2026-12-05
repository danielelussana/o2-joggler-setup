xset s off -dpms
[ -f ~/.config/touch-cal.sh ] && sh ~/.config/touch-cal.sh
matchbox-window-manager -use_titlebar no -use_cursor no &
sleep 1
xwallpaper --center "$HOME/.local/share/wallpapers/wallpaper.png"
OFF=/tmp/joggler-stream.off   # creato dalla barra quando lo stream va tenuto chiuso
rm -f $OFF
python3 ~/bin/joggler-bar.py &
while true; do
  if [ -e $OFF ]; then sleep 1; continue; fi
  URL=$(cat ~/.config/joggler-stream.url)
  # curl: 7 = connessione rifiutata, 28 = timeout di uno stream vivo (ok)
  curl -s --connect-timeout 3 -m 1 -o /dev/null "$URL"; rc=$?
  if { [ $rc -eq 0 ] || [ $rc -eq 28 ]; } && [ ! -e $OFF ]; then
    mpv --no-config --ytdl=no --vo=x11 --hwdec=no --profile=low-latency --untimed --no-audio \
        --input-conf=$HOME/.config/mpv/touch-input.conf "$URL"
  fi
  n=0; while [ $n -lt 5 ] && [ ! -e $OFF ]; do sleep 1; n=$((n+1)); done
done
