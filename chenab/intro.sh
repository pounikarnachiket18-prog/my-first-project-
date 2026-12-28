#!/bin/bash
# put a 1 s voice line at the very start over the passing-train shot; the end card gives up 1 s so the reel stays 40 s.  intro.sh LINE.mp3 REEL.mp4 OUT.mp4
cd "$(dirname "$0")"
ffmpeg -v error -y -i out/chenab-bridge-final.mp4 -i "$2" -i "$1" -ss 2.583 -t 1.25 -i out/sfx.wav -ss 5.25 -t 1.25 -i out/music.wav -filter_complex "
[0:v]trim=start_frame=62:end_frame=92,setpts=N/30/TB,fps=30,format=yuv420p,setsar=1[a];[1:v]trim=end_frame=1170,setpts=N/30/TB,fps=30,format=yuv420p,setsar=1[b];[a][b]concat=n=2:v=1[v];
[2:a]aresample=48000,atrim=0.06:1.06,asetpts=PTS-STARTPTS,pan=stereo|c0=c0|c1=c0,volume=9dB,afade=t=out:st=0.93:d=0.07,apad=whole_dur=1[l];
[3:a]aresample=48000,atempo=1.25,volume=.42,afade=t=in:d=0.02,apad=whole_dur=1[s];[4:a]aresample=48000,atempo=1.25,volume=.30,afade=t=in:d=0.02,apad=whole_dur=1[m];
[l][s][m]amix=3:normalize=0,atrim=0:1,aformat=channel_layouts=stereo:sample_fmts=fltp:sample_rates=48000[p];
[1:a]atrim=0:39,asetpts=PTS-STARTPTS,afade=t=in:d=0.01,afade=t=out:st=38.72:d=0.28,aformat=channel_layouts=stereo:sample_fmts=fltp:sample_rates=48000[q];
[p][q]concat=n=2:v=0:a=1,aresample=192000,alimiter=limit=.8:level=false:attack=2:release=60,aresample=48000[o]" -map '[v]' -map '[o]' -c:v libx264 -crf 18 -preset veryfast -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart "$3"
