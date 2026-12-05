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
  # lo stream risponde se arriva almeno un byte; i nomi .local possono richiedere diversi secondi
  n=$(curl -s --connect-timeout 12 -m 15 "$URL" | head -c 1 | wc -c)
  if [ "$n" -gt 0 ] && [ ! -e $OFF ]; then
    mpv --no-config --ytdl=no --vo=x11 --hwdec=no --profile=low-latency --untimed --no-audio \
        --input-conf=$HOME/.config/mpv/touch-input.conf "$URL"
  fi
  n=0; while [ $n -lt 5 ] && [ ! -e $OFF ]; do sleep 1; n=$((n+1)); done
done
