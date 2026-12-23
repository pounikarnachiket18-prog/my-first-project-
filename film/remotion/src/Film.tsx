import {AbsoluteFill, Audio, Easing, OffthreadVideo, Sequence, interpolate, staticFile, useCurrentFrame} from 'remotion';
import data from './data.json';

const FPS = 24;
const SHOTS = data.edl.shots;
const at = (id: string) => SHOTS.find((s) => s.id === id)!.start;
const sec = (s: number) => Math.round(s * FPS);
const fontCss = [['Deva', 700, 'NotoSansDevanagari-Bold'], ['Deva', 500, 'NotoSansDevanagari-Medium'], ['DevaSerif', 900, 'NotoSerifDevanagari-Black'], ['Lat', 700, 'NotoSans-Bold'], ['Lat', 500, 'NotoSans-Medium']]
  .map(([f, w, n]) => `@font-face{font-family:${f};font-weight:${w};src:url(${staticFile(`fonts/${n}.ttf`)})}`).join('');
const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
const SHADOW = '0 2px 6px rgba(0,0,0,.95), 0 0 26px rgba(0,0,0,.75)';

// Section changes fade up from black (frames); everything else is a hard cut.
const FADE_UP: Record<string, number> = {C5: 8, D1: 10, F1: 8, H1: 6, I1: 10, I3: 10};
// Cuts on an impact get a very short flash.
const FLASH = ['C3', 'E5', 'G3', 'H2'];

const Shot: React.FC<{id: string; fadeIn: number}> = ({id, fadeIn}) => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{opacity: fadeIn ? interpolate(f, [0, fadeIn], [0, 1], clamp) : 1}}>
      <OffthreadVideo muted src={staticFile(`shots/${id}.mp4`)} style={{width: 1080, height: 1920}} />
    </AbsoluteFill>
  );
};
const Flash = () => {
  const f = useCurrentFrame();
  return <AbsoluteFill style={{background: '#fff', opacity: interpolate(f, [0, 1, 6], [0.55, 0.3, 0], clamp)}} />;
};

const Title = () => {
  const f = useCurrentFrame();
  const o = interpolate(f, [0, 14, 62, 76], [0, 1, 1, 0], clamp);
  const ls = interpolate(f, [0, 76], [0.16, 0.24], clamp);
  return (
    <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center', opacity: o, background: 'radial-gradient(closest-side, rgba(0,0,0,.62), rgba(0,0,0,0))'}}>
      <div style={{fontFamily: 'DevaSerif', fontSize: 118, lineHeight: 1.22, color: '#f6efe4', textAlign: 'center', textShadow: SHADOW}}>ऑपरेशन<br />सिंदूर</div>
      <div style={{width: interpolate(f, [8, 30], [0, 420], {...clamp, easing: Easing.out(Easing.cubic)}), height: 4, background: '#c4161c', margin: '26px 0 24px'}} />
      <div style={{fontFamily: 'Lat', fontWeight: 700, fontSize: 34, letterSpacing: `${ls}em`, color: '#e9e2d6', textShadow: SHADOW, paddingLeft: `${ls}em`}}>THE ART OF DECEPTION</div>
    </AbsoluteFill>
  );
};

const Tag: React.FC<{a: string; b?: string; dur: number}> = ({a, b, dur}) => {
  const f = useCurrentFrame();
  const o = interpolate(f, [0, 7, dur - 8, dur], [0, 1, 1, 0], clamp);
  const w = interpolate(f, [0, 12], [0, 1], {...clamp, easing: Easing.out(Easing.cubic)});
  return (
    <div style={{position: 'absolute', left: 72, top: 250, opacity: o, display: 'flex', gap: 20}}>
      <div style={{width: 6, background: '#d3222a', transform: `scaleY(${w})`, transformOrigin: 'top'}} />
      <div style={{textShadow: SHADOW}}>
        <div style={{fontFamily: 'Deva, Lat', fontWeight: 700, fontSize: 42, color: '#fff', lineHeight: 1.35}}>{a}</div>
        {b ? <div style={{fontFamily: 'Deva, Lat', fontWeight: 500, fontSize: 29, color: '#d9dce2', lineHeight: 1.4}}>{b}</div> : null}
      </div>
    </div>
  );
};
const TAGS: [string, number, number, string, string?][] = [
  ['A2', 0.6, 5.2, 'पाकिस्तान वायु रक्षा कमांड सेंटर', 'नाट्य रूपांतरण'],
  ['C3', 3.0, 5.8, 'डिकॉय — बिना पायलट का नकली निशाना', 'स्रोत: मीडिया रिपोर्ट्स (रक्षा सूत्र)। आधिकारिक पुष्टि नहीं'],
  ['D1', 0.4, 4.6, 'भारतीय वायु सेना का एयर बेस', 'काल्पनिक दृश्य'],
  ['D7', 0.2, 3.3, 'राफ़ेल'],
  ['D8', 0.2, 2.6, 'सुखोई Su-30MKI'],
  ['E2', 0.4, 4.6, 'ब्रह्मोस', 'स्रोत: मीडिया रिपोर्ट्स'],
  ['F4', 0.2, 2.9, 'जम्मू-कश्मीर'],
  ['G1', 0.3, 3.1, 'S-400 वायु रक्षा प्रणाली'],
  ['G4', 0.2, 2.5, 'आकाश — स्वदेशी मिसाइल प्रणाली'],
  ['H1', 0.2, 4.4, 'पाकिस्तान का वायु रक्षा सिस्टम', 'चीन में बना · नाट्य रूपांतरण'],
  ['I1', 0.3, 4.6, 'नूर ख़ान एयर बेस', 'रावलपिंडी, पाकिस्तान'],
];

const Caption: React.FC<{text: string; dur: number}> = ({text, dur}) => {
  const f = useCurrentFrame();
  const o = interpolate(f, [0, 3, dur - 2, dur], [0, 1, 1, 0.0], clamp);
  return (
    <div style={{position: 'absolute', left: 90, right: 150, bottom: 455, textAlign: 'center', opacity: o, fontFamily: 'Deva, Lat', fontWeight: 700, fontSize: 56, lineHeight: 1.36, color: '#fff', textShadow: SHADOW, WebkitTextStroke: '1px rgba(0,0,0,.35)'}}>{text}</div>
  );
};
const Notice: React.FC<{dur: number}> = ({dur}) => {
  const f = useCurrentFrame();
  return (
    <div style={{position: 'absolute', left: 0, right: 0, top: 165, textAlign: 'center', fontFamily: 'Deva, Lat', fontWeight: 500, fontSize: 27, color: '#e6e6e6', textShadow: SHADOW, opacity: interpolate(f, [0, 8, dur - 10, dur], [0, 0.92, 0.92, 0], clamp)}}>सिनेमाई पुनर्निर्माण — वास्तविक फ़ुटेज नहीं</div>
  );
};

// Music and effects dip under the voice.
const duck = (f: number, low: number, high: number) => {
  let g = high;
  for (const l of data.lines) {
    const a = l.at * FPS, b = (l.at + l.dur) * FPS;
    g = Math.min(g, interpolate(f, [a - 7, a, b, b + 14], [high, low, low, high], clamp));
  }
  return g;
};

export const Film: React.FC<{narration: boolean}> = ({narration}) => {
  const f = useCurrentFrame();
  const total = data.edl.total;
  const dark = Math.max(interpolate(f, [0, 20], [1, 0], clamp), interpolate(f, [total - 26, total - 4], [0, 1], clamp));
  return (
    <AbsoluteFill style={{background: '#000'}}>
      <style>{fontCss}</style>
      {SHOTS.filter((s) => s.id !== 'BLACK').map((s) => {
        const d = FADE_UP[s.id] ?? 0;
        return <Sequence key={s.id} from={s.start} durationInFrames={s.frames} name={s.id}><Shot id={s.id} fadeIn={d} /></Sequence>;
      })}
      {FLASH.map((id) => <Sequence key={id} from={at(id)} durationInFrames={7}><Flash /></Sequence>)}
      <AbsoluteFill style={{background: 'linear-gradient(to top, rgba(0,0,0,0) 14%, rgba(0,0,0,.34) 26%, rgba(0,0,0,0) 42%)'}} />
      <AbsoluteFill style={{background: '#000', opacity: dark}} />
      {TAGS.map(([id, off, len, a, b]) => <Sequence key={id} from={at(id) + sec(off)} durationInFrames={sec(len)}><Tag a={a} b={b} dur={sec(len)} /></Sequence>)}
      {data.captions.map((c, i) => <Sequence key={i} from={sec(c.from)} durationInFrames={Math.max(4, sec(c.to) - sec(c.from))}><Caption text={c.text} dur={Math.max(4, sec(c.to) - sec(c.from))} /></Sequence>)}
      <Sequence from={0} durationInFrames={sec(4)}><Notice dur={sec(4)} /></Sequence>
      <Sequence from={at('I3')} durationInFrames={total - at('I3')}><Notice dur={total - at('I3')} /></Sequence>
      <Sequence from={at('B1') + sec(5)} durationInFrames={76}><Title /></Sequence>
      <Audio src={staticFile('music.wav')} volume={(x) => duck(x, 0.3, 0.72)} />
      <Audio src={staticFile('sfx.wav')} volume={(x) => duck(x, 0.42, 1)} />
      {narration ? data.lines.map((l) => <Sequence key={l.n} from={sec(l.at)}><Audio src={staticFile(`narration/${String(l.n).padStart(2, '0')}.wav`)} volume={1.15} /></Sequence>) : null}
    </AbsoluteFill>
  );
};
