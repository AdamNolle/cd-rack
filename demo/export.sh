#!/bin/sh
set -eu
out=../renders
movie="$out/assembly_instructions.mp4"
ffmpeg -loglevel error -y -i build/master.mp4 -i build/audio.wav -map 0:v -map 1:a \
  -c:v libx264 -crf 17 -preset slow -pix_fmt yuv420p -movflags +faststart \
  -c:a aac -b:a 192k -t 28 "$movie"
ffmpeg -loglevel error -y -ss 1 -i "$movie" -frames:v 1 -vf scale=1280:720 -q:v 2 "$out/assembly_cover.jpg"
ffmpeg -loglevel error -y -i "$movie" -vf 'select=eq(mod(n\,240)\,108)*not(between(n\,480\,719)),scale=640:360,tile=2x3' -frames:v 1 "$out/instructions_contact_sheet.png"
ffmpeg -loglevel error -y -i "$movie" -filter_complex \
  'fps=10,scale=640:360:flags=lanczos,split[a][b];[a]palettegen=max_colors=160[p];[b][p]paletteuse=dither=bayer:bayer_scale=4' \
  -loop 0 "$out/assembly_instructions.gif"
cp "$out/assembly_instructions.gif" "$out/assembly_clip_together.gif"
ffmpeg -loglevel error -y -ss 9 -i "$movie" -vf scale=1280:720 -frames:v 1 -q:v 2 ../prototype/ring540/assembly.jpg
