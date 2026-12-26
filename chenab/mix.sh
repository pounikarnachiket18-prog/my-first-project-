#!/bin/bash
# voice (5% faster, 0.3 s in) over ducked music + effects -> out/mix.wav
cd "$(dirname "$0")"
VO="highpass=f=75,equalizer=f=3200:t=q:w=1.2:g=2.5,acompressor=threshold=-24dB:ratio=3:attack=5:release=120:makeup=2,loudnorm=I=-15:TP=-2:LRA=6,aresample=48000,adelay=300:all=1,apad,atrim=0:105.75,asplit=2"
ffmpeg -v error -y -i audio/narration.mp3 -i out/music.wav -i out/sfx.wav -filter_complex "[0]atempo=1.05,$VO[v][k];[k]asplit=2[k1][k2];[1]aresample=48000,volume=.85,equalizer=f=2500:t=q:w=1:g=-3[m];[2]aresample=48000,volume=.68[s];[m][k1]sidechaincompress=threshold=.03:ratio=7:attack=25:release=420[md];[s][k2]sidechaincompress=threshold=.03:ratio=4:attack=10:release=260[sd];[v]pan=stereo|c0=c0|c1=c0,asplit=2[vs][vo];[md][sd]amix=2:normalize=0,asplit=2[bg][bo];[vs][bg]amix=2:normalize=0[o]" -map "[o]" -t 105.75 out/mix.wav -map "[vo]" -t 105.75 out/st_voice.wav -map "[bo]" -t 105.75 out/st_bg.wav
