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
  [0, 0.7], [at('B3'), 0.5], [at('C3'), 1], [at('D4'), 0.8], [hit('D7', 26), 0.7], [hit('D8', 26), 1],
  [hit('E5', 14), 1], [hit('E5', 29), 0.8], [hit('E5', 41), 0.8], [at('F1'), 0.6], [at('G1'), 0.6],
  [hit('G3', 28), 1], [hit('G5', 10), 1], [hit('G6', 20), 0.5], [hit('G6', 44), 0.6],
  [hit('H2', 16), 1.1], [hit('H2', 34), 0.9], [hit('H2', 46), 0.8], [hit('E2', 42), 0.8],
  [hit('I2', 14), 1.1], [hit('I2', 30), 0.9], [hit('I2', 44), 1.1], [hit('I2', 56), 0.8], [at('I3'), 0.9],
];
const shake = (f: number) => IMPACTS.reduce((a, [t, g]) => (f >= t && f < t + 16 ? Math.max(a, g * Math.exp(-(f - t) / 5)) : a), 0);
const GROOVE: [number, number][] = [[at('D4'), at('D7')], [at('F1'), at('H2')], [at('E2'), at('I3')]];
const beat = (f: number) => (GROOVE.some(([a, b]) => f >= a && f < b) ? Math.exp(-(f % 10) / 2.6) : 0);
const FLASH = ['B3', 'C3', 'D4', 'F1', 'G1', 'I3'].map(at).concat([hit('E5', 14), hit('G3', 28), hit('G5', 10), hit('H2', 16), hit('I2', 14)]);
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

// Small source labels: no big titles, no captions.
const Label: React.FC<{text: string; dur: number}> = ({text, dur}) => (
  <div style={{position: 'absolute', left: 60, right: 60, top: 236, textAlign: 'center', opacity: interpolate(useCurrentFrame(), [0, 4, dur - 5, dur], [0, 1, 1, 0], clamp)}}>
    <span style={{display: 'inline-block', background: 'rgba(0,0,0,.5)', padding: '5px 16px', fontFamily: 'Deva, Lat', fontWeight: 500, fontSize: 29, lineHeight: 1.4, color: '#eef0f4'}}>{text}</span>
  </div>
);
const LABELS: [number, number, string][] = [
  [at('C4') - 14, 62, 'स्रोत: मीडिया रिपोर्ट्स · आधिकारिक पुष्टि नहीं'],
  [at('C6') + 2, at('F3b') + S('F3b').frames - at('C6') - 4, 'स्रोत: मीडिया रिपोर्ट्स · आधिकारिक पुष्टि नहीं'],
  [at('E1') + 4, 72, 'स्रोत: भारत सरकार'],
  [at('E4b'), 30, 'नाट्य रूपांतरण'],
  [at('H1') + 2, 96, 'स्रोत: भारत सरकार · नाट्य रूपांतरण'],
  [at('E2') + 26, 66, 'स्रोत: मीडिया रिपोर्ट्स'],
  [at('I1') + 6, 62, 'हमले की बात पाकिस्तान के PM ने भी मानी'],
];

// Nameplates: English name, Hindi place or type. Sits left, above the Shorts/Reels button area.
const PLATES: [string, number, string, number, string, string][] = [
  // from shot, offset, to shot (end of it), trim, name, detail
  ['A2', 4, 'A5', 0, 'AIR DEFENCE CONTROL ROOM', 'पाकिस्तान'],
  ['B3', 6, 'B5', 0, 'UNIDENTIFIED AIRCRAFT', 'रडार पर अज्ञात विमान'],
  ['B6', 4, 'B6', 0, 'HQ-9 LAUNCHER', 'एयर डिफ़ेंस सिस्टम · पाकिस्तान'],
  ['C3', 26, 'C4', 0, 'DECOY DRONE', 'बिना पायलट का नकली विमान'],
  ['A3', 4, 'A3', 0, 'AIR DEFENCE CONTROL ROOM', 'पाकिस्तान'],
  ['C5', 2, 'C5', 0, 'AIR DEFENCE SITES', 'पाकिस्तान'],
  ['F3b', 3, 'F3b', 0, 'AIR DEFENCE CONTROL ROOM', 'भारत'],
  ['D4', 4, 'D4', 0, 'SU-30MKI', 'भारतीय वायुसेना'],
  ['D2', 2, 'D3', 0, 'INDIAN AIR FORCE BASE', 'भारत'],
  ['D5', 2, 'D5', 0, 'SU-30MKI', 'भारतीय वायुसेना'],
  ['D6', 2, 'D7', 0, 'RAFALE', 'भारतीय वायुसेना'],
  ['D8', 3, 'D8', 0, 'SU-30MKI', 'भारतीय वायुसेना'],
  ['E1', 3, 'E1', 0, 'RAFALE + SU-30MKI', 'भारतीय वायुसेना'],
  ['E5', 3, 'E4b', 0, 'TERROR CAMP', 'पाकिस्तान और PoK · 7 मई 2025'],
  ['F1', 4, 'F1', 0, 'INCOMING DRONES', 'पाकिस्तान की ओर से'],
  ['F2', 3, 'F2', 0, 'INDIAN ARMY', 'कश्मीर, भारत'],
  ['F3', 1, 'F3', 0, 'AIR DEFENCE CONTROL ROOM', 'भारत'],
  ['F4', 3, 'F4', 0, 'KASHMIR VALLEY', 'भारत'],
  ['G1', 3, 'G3', 0, 'S-400', 'एयर डिफ़ेंस सिस्टम · भारत'],
  ['G4', 2, 'G5', 0, 'AKASH MISSILE', 'एयर डिफ़ेंस सिस्टम · भारत'],
  ['G6', 4, 'G6', 0, 'AIR INTERCEPTION', 'भारतीय वायुक्षेत्र'],
  ['H1', 2, 'H3', 0, 'AIR DEFENCE SITE', 'लाहौर, पाकिस्तान'],
  ['E2', 3, 'E2', 26, 'SU-30MKI', 'भारतीय वायुसेना'],
  ['E2', 25, 'E4', 0, 'BRAHMOS', 'सुपरसोनिक क्रूज़ मिसाइल · भारत'],
  ['I1', 2, 'I2', 0, 'NUR KHAN AIRBASE', 'रावलपिंडी, पाकिस्तान'],
];
const Plate: React.FC<{name: string; detail: string; dur: number}> = ({name, detail, dur}) => {
  const f = useCurrentFrame();
  const open = interpolate(f, [0, 5], [0, 1], {...clamp, easing: Easing.out(Easing.cubic)});
  const out = interpolate(f, [dur - 3, dur], [1, 0], clamp);
  return (
    <div style={{position: 'absolute', left: 60, top: 1270, display: 'flex', opacity: out, clipPath: `inset(0 ${(1 - open) * 100}% 0 0)`}}>
      <div style={{width: 9, background: RED}} />
      <div style={{background: 'linear-gradient(to right, rgba(6,8,12,.82), rgba(6,8,12,.6))', padding: '13px 30px 12px 22px', transform: `translateX(${(1 - open) * -40}px)`}}>
        <div style={{fontFamily: 'Lat', fontWeight: 700, fontSize: 48, lineHeight: 1.15, letterSpacing: 1.5, color: '#fff', whiteSpace: 'nowrap'}}>{name}</div>
        <div style={{fontFamily: 'Deva, Lat', fontWeight: 500, fontSize: 35, lineHeight: 1.4, color: '#dfe4ea', whiteSpace: 'nowrap'}}>{detail}</div>
      </div>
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
  for (const [a, b] of data.duck) g = Math.min(g, interpolate(f, [a * FPS - 3, a * FPS, b * FPS, b * FPS + 6], [high, low, low, high], clamp));
  return g;
};

export const Reel: React.FC<{narration: boolean; labels: boolean}> = ({narration, labels}) => {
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
      {labels && LABELS.map(([t, d, a]) => <Sequence key={t} from={t} durationInFrames={d}><Label text={a} dur={d} /></Sequence>)}
      {labels && PLATES.map(([a, o, b, trim, name, detail]) => {
        const from = at(a) + o;
        const dur = at(b) + S(b).frames - trim - from;
        return <Sequence key={from} from={from} durationInFrames={dur}><Plate name={name} detail={detail} dur={dur} /></Sequence>;
      })}
      {labels && <Sequence from={0} durationInFrames={60}><Notice dur={60} /></Sequence>}
      <Sequence from={at('I3') + 10}><EndCard /></Sequence>
      {labels && <Sequence from={at('I3')} durationInFrames={total - at('I3')}><Notice dur={total - at('I3')} /></Sequence>}
      <Audio src={R('music.wav')} volume={(x) => (narration ? duck(x, 0.36, 0.82) : 0.82)} />
      <Audio src={R('sfx.wav')} volume={(x) => (narration ? duck(x, 0.36, 1) : 1)} />
      {narration && data.lines.map((l) => <Sequence key={l.n} from={sec(l.at)}><Audio src={R(`vo/${String(l.n).padStart(2, '0')}.wav`)} volume={1.2} /></Sequence>)}
    </AbsoluteFill>
  );
};
