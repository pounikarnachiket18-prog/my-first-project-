import {AbsoluteFill, Audio, Easing, Img, OffthreadVideo, Sequence, interpolate, random, staticFile, useCurrentFrame} from 'remotion';
import data from './reel.json';

// ACTION CUT: 144 BPM, 1 beat = 10 frames. Every cut sits on a beat.
const FPS = 24;
const SHOTS = data.edl.shots;
const S = (id: string) => SHOTS.find((s) => s.id === id)!;
const at = (id: string) => S(id).start;
const sec = (s: number) => Math.round(s * FPS);
// Output frame inside a shot where its Blender source reaches a given frame.
const hit = (id: string, src: number) => { const i = S(id).src.findIndex((x) => x >= src); return at(id) + (i < 0 ? S(id).frames - 1 : i); };
const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
const R = (p: string) => staticFile(`reel/${p}`);
const fontCss = [['Deva', 700, 'NotoSansDevanagari-Bold'], ['Deva', 500, 'NotoSansDevanagari-Medium'], ['DevaSerif', 900, 'NotoSerifDevanagari-Black'], ['Lat', 700, 'NotoSans-Bold'], ['Lat', 500, 'NotoSans-Medium']]
  .map(([f, w, n]) => `@font-face{font-family:${f};font-weight:${w};src:url(${staticFile(`fonts/${n}.ttf`)})}`).join('');
const RED = '#e5202b';
const SHADOW = '0 3px 8px rgba(0,0,0,.95), 0 0 30px rgba(0,0,0,.7)';

const IMPACTS: [number, number][] = [
  [0, 0.7], [at('B3'), 0.5], [at('C3'), 1], [at('D4'), 0.8], [hit('D7', 42), 0.7], [hit('D8', 41), 1],
  [hit('E5', 20), 1], [hit('E5', 37), 0.8], [hit('E5', 50), 0.8], [at('F1'), 0.6], [at('G1'), 0.6],
  [hit('G3', 28), 1], [hit('G5', 10), 1], [hit('G6', 20), 0.5], [hit('G6', 44), 0.6],
  [hit('H2', 16), 1.1], [hit('H2', 34), 0.9], [hit('H2', 46), 0.8], [hit('E2', 42), 0.8],
  [hit('I2', 14), 1.1], [hit('I2', 30), 0.9], [hit('I2', 44), 1.1], [hit('I2', 56), 0.8], [at('I3'), 0.9],
];
const shake = (f: number) => IMPACTS.reduce((a, [t, g]) => (f >= t && f < t + 16 ? Math.max(a, g * Math.exp(-(f - t) / 5)) : a), 0);
const GROOVE: [number, number][] = [[at('D4'), at('D7')], [at('F1'), at('H2')], [at('E2'), at('I3')]];
const beat = (f: number) => (GROOVE.some(([a, b]) => f >= a && f < b) ? Math.exp(-(f % 10) / 2.6) : 0);
const FLASH = ['B3', 'C3', 'D4', 'F1', 'G1', 'I3'].map(at).concat([hit('E5', 20), hit('G3', 28), hit('G5', 10), hit('H2', 16), hit('I2', 14)]);
// Whip into these cuts: a fast blurred slide.
const WHIP: Record<string, 1 | -1> = {A5: 1, B6: -1, C5: 1, D3: -1, D6: 1, E1: -1, F2: 1, G2: -1, G4: 1, H1: -1, E3: 1, E4: -1, I1: 1};

const Shot: React.FC<{id: string}> = ({id}) => {
  const f = useCurrentFrame();
  const w = WHIP[id] ? interpolate(f, [0, 4], [1, 0], {...clamp, easing: Easing.out(Easing.cubic)}) : 0;
  return (
    <AbsoluteFill style={{transform: `translateX(${w * WHIP[id]! * 420 || 0}px) scale(${1 + w * 0.8})`, filter: w > 0.02 ? 'url(#whip)' : undefined}}>
      <OffthreadVideo muted src={R(`shots/${id}.mp4`)} style={{width: 1080, height: 1920}} />
    </AbsoluteFill>
  );
};
const Picture = () => {
  const f = useCurrentFrame();
  const k = shake(f);
  const n = (i: string) => random(`${i}${f}`) * 2 - 1;
  return (
    <AbsoluteFill style={{transform: `translate(${n('x') * 26 * k}px, ${n('y') * 30 * k}px) rotate(${n('r') * 0.9 * k}deg) scale(${1.012 + 0.05 * k + 0.028 * beat(f)})`}}>
      {SHOTS.filter((s) => s.id !== 'BLACK').map((s) => <Sequence key={s.id} from={s.start} durationInFrames={s.frames} name={s.id}><Shot id={s.id} /></Sequence>)}
    </AbsoluteFill>
  );
};
const Flash = () => <AbsoluteFill style={{background: '#fff', opacity: interpolate(useCurrentFrame(), [0, 1, 6], [0.6, 0.32, 0], clamp)}} />;

// Big word that slams down from oversize onto the beat.
const Slam: React.FC<{a: string; b?: string; dur: number; size?: number; y?: number; deva?: boolean}> = ({a, b, dur, size = 170, y = 300, deva}) => {
  const f = useCurrentFrame();
  const s = interpolate(f, [0, 4, 6, dur], [2.3, 0.96, 1, 1.05], {...clamp, easing: Easing.out(Easing.quad)});
  const o = interpolate(f, [0, 2, dur - 4, dur], [0, 1, 1, 0], clamp);
  return (
    <div style={{position: 'absolute', left: 60, right: 60, top: y, textAlign: 'center', opacity: o, transform: `scale(${s})`}}>
      <div style={{fontFamily: deva ? 'DevaSerif, Lat' : 'Lat, Deva', fontWeight: deva ? 900 : 700, fontSize: size, lineHeight: 1.2, letterSpacing: deva ? 0 : '-0.02em', color: '#fff', textShadow: SHADOW}}>{a}</div>
      {b ? <div style={{display: 'inline-block', marginTop: 8, background: 'rgba(0,0,0,.6)', borderLeft: `6px solid ${RED}`, padding: '6px 18px', fontFamily: 'Deva, Lat', fontWeight: 500, fontSize: 30, lineHeight: 1.4, color: '#eef0f4'}}>{b}</div> : null}
    </div>
  );
};
type SlamT = [number, number, string, string?, {size?: number; deva?: boolean; y?: number}?];
const SLAMS: SlamT[] = [
  [6, 38, 'ऑपरेशन सिंदूर', 'THE ART OF DECEPTION', {deva: true, size: 132, y: 330}],
  [at('C4') - 14, 62, 'डिकॉय!', 'स्रोत: मीडिया रिपोर्ट्स · आधिकारिक पुष्टि नहीं', {deva: true, size: 190}],
  [at('D7') + 10, 48, 'RAFALE', 'राफ़ेल'],
  [at('D8') + 12, 46, 'Su-30MKI', 'सुखोई', {size: 160}],
  [at('E1') + 4, 50, 'भारत सरकार का दावा', undefined, {size: 66}],
  [at('F1') + 4, 40, 'जवाबी हमला', undefined, {deva: true, size: 132}],
  [at('G1') + 2, 72, 'S-400', undefined, {size: 210}],
  [at('G4') + 2, 56, 'आकाश', 'स्वदेशी मिसाइल प्रणाली', {deva: true, size: 190}],
  [at('H1') + 2, 60, 'लाहौर', 'चीन में बना सिस्टम, पाकिस्तान के पास · नाट्य रूपांतरण', {deva: true, size: 170}],
  [at('E2') + 26, 66, 'BRAHMOS', 'स्रोत: मीडिया रिपोर्ट्स', {size: 172}],
  [at('I1') + 6, 62, 'नूर ख़ान एयर बेस', 'हमले की बात पाकिस्तान के PM ने भी मानी', {deva: true, size: 108}],
];

const HOT = /डिकॉय|नकली|राफ़ेल|सुखोई|ब्रह्मोस|आकाश|एस-चार|नूर|मिसाइल|धोखा|ज़मीन|पाकिस्तान|ड्रोन|नहीं$|लाहौर|नाकाम|आतंकी|निशान।?$/;
const Caption: React.FC<{text: string}> = ({text}) => {
  const f = useCurrentFrame();
  return (
    <div style={{position: 'absolute', left: 80, right: 150, bottom: 500, textAlign: 'center', transform: `scale(${interpolate(f, [0, 2, 4], [0.72, 1.09, 1], clamp)})`, fontFamily: 'Deva, Lat', fontWeight: 700, fontSize: 82, lineHeight: 1.28, textShadow: SHADOW, WebkitTextStroke: '10px rgba(0,0,0,.82)', paintOrder: 'stroke fill'}}>
      {text.split(' ').map((w, i) => <span key={i} style={{color: HOT.test(w) ? '#ffd21f' : '#fff'}}>{i ? ' ' : ''}{w}</span>)}
    </div>
  );
};
const Notice: React.FC<{dur: number}> = ({dur}) => (
  <div style={{position: 'absolute', left: 0, right: 0, top: 236, textAlign: 'center', fontFamily: 'Deva, Lat', fontWeight: 500, fontSize: 29, color: '#f0f0f0', textShadow: SHADOW, opacity: interpolate(useCurrentFrame(), [0, 4, dur - 6, dur], [0, 1, 1, 0], clamp)}}>सिनेमाई पुनर्निर्माण · वास्तविक फ़ुटेज नहीं</div>
);
const EndCard = () => {
  const f = useCurrentFrame();
  const s = interpolate(f, [0, 4, 6], [1.8, 0.97, 1], clamp);
  return (
    <AbsoluteFill style={{alignItems: 'center', top: 300, opacity: interpolate(f, [0, 2], [0, 1], clamp), transform: `scale(${s})`}}>
      <div style={{background: '#d3121c', borderRadius: 34, padding: '34px 52px 30px', display: 'flex', flexDirection: 'column', alignItems: 'center', boxShadow: '0 18px 60px rgba(0,0,0,.6)'}}>
        <Img src={R('brand/brain.png')} style={{height: 150}} />
        <Img src={R('brand/wordmark.png')} style={{width: 460, marginTop: 14}} />
        <div style={{fontFamily: 'Lat', fontWeight: 700, fontSize: 44, color: '#fff', marginTop: 16}}>Follow Just KnowIt</div>
      </div>
    </AbsoluteFill>
  );
};

const duck = (f: number, low: number, high: number) => {
  let g = high;
  for (const l of data.lines) g = Math.min(g, interpolate(f, [l.at * FPS - 3, l.at * FPS, (l.at + l.dur) * FPS, (l.at + l.dur) * FPS + 6], [high, low, low, high], clamp));
  return g;
};

export const Reel = () => {
  const f = useCurrentFrame();
  const total = data.edl.total;
  return (
    <AbsoluteFill style={{background: '#000'}}>
      <style>{fontCss}</style>
      <svg width={0} height={0}><filter id="whip"><feGaussianBlur stdDeviation="46 0" /></filter></svg>
      <Picture />
      {FLASH.map((t) => <Sequence key={t} from={t} durationInFrames={7}><Flash /></Sequence>)}
      <AbsoluteFill style={{background: 'linear-gradient(to bottom, rgba(0,0,0,.42) 0%, rgba(0,0,0,0) 27%)'}} />
      <AbsoluteFill style={{background: '#000', opacity: interpolate(f, [total - 6, total - 1], [0, 1], clamp)}} />
      {SLAMS.map(([t, d, a, b, o]) => <Sequence key={t} from={t} durationInFrames={d}><Slam a={a} b={b} dur={d} {...o} /></Sequence>)}
      {data.captions.map((c, i) => { const a = sec(c.from), d = Math.max(4, sec(c.to) - a); return <Sequence key={i} from={a} durationInFrames={d}><Caption text={c.text} /></Sequence>; })}
      <Sequence from={0} durationInFrames={60}><Notice dur={60} /></Sequence>
      <Sequence from={at('I3') + 10}><EndCard /></Sequence>
      <Sequence from={at('I3')} durationInFrames={total - at('I3')}><Notice dur={total - at('I3')} /></Sequence>
      <Sequence from={0} durationInFrames={at('I3') + 10}><Img src={R('brand/wordmark.png')} style={{position: 'absolute', right: 64, top: 176, width: 190, opacity: f >= at('BLACK') && f < at('C3') ? 0 : 0.8, filter: 'drop-shadow(0 2px 5px rgba(0,0,0,.8))'}} /></Sequence>
      <Audio src={R('music.wav')} volume={(x) => duck(x, 0.34, 0.82)} />
      <Audio src={R('sfx.wav')} volume={(x) => duck(x, 0.5, 1)} />
      {data.lines.map((l) => <Sequence key={l.n} from={sec(l.at)}><Audio src={R(`vo/${String(l.n).padStart(2, '0')}.wav`)} volume={1.2} /></Sequence>)}
    </AbsoluteFill>
  );
};
