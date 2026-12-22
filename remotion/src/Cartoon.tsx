// Prototype « dessin animé à personnages » (22/12/2026), d'après la dissection d'Economics Decoded :
// scène plein cadre dès la 1re seconde, illustrations générées avec personnages récurrents, palette claire,
// bulle de 2 à 5 mots, calcul montré ligne par ligne, bruitages sur chaque plan, musique coupée sur la révélation.
// Fichiers dans public/cartoon/ : cartoon.json, timeline.json, narration.wav, illus/*.png, music-a.mp3, music-b.mp3.
import React from 'react';
import {AbsoluteFill, Audio, Img, interpolate, Sequence, spring, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {FONT} from './theme';

export type CartoonLine = {text: string; scene?: string; card?: 'calc' | 'bars'; caption?: string | null; sfx?: string; source?: string; music?: 'cut'; pause_after?: number};
export type CartoonProps = {lines: CartoonLine[]; timeline: {duration: number; lines: {i: number; start: number; end: number}[]}};

const INK = '#2B2118';
const CREAM = '#FFF4DE';
const YELLOW = '#FFC83D';
const CORAL = '#F0644B';
const TEAL = '#1FA39A';

const pop = (frame: number, fps: number, delay = 0) => spring({frame: frame - delay * fps, fps, config: {damping: 11, stiffness: 160, mass: 0.6}});

// Mots en chiffres ($, ¢, %, ≈) surlignés en jaune dans la bulle.
const Caption: React.FC<{text: string}> = ({text}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const p = pop(frame, fps, 0.15);
  return (
    <div style={{position: 'absolute', top: 60, left: 0, right: 0, display: 'flex', justifyContent: 'center'}}>
      <div style={{transform: `scale(${0.6 + 0.4 * p}) rotate(${(1 - p) * -3}deg)`, opacity: Math.min(1, p * 1.5), background: '#FFFFFF', border: `6px solid ${INK}`, borderRadius: 26, padding: '18px 38px', boxShadow: `0 10px 0 ${INK}`, fontFamily: FONT.title, fontWeight: 900, fontSize: 64, letterSpacing: 1, color: INK}}>
        {text.replace(/≈ /g, '≈\u00a0').split(' ').map((w, k) => (
          <span key={k} style={/[$¢%≈\d]/.test(w) ? {background: YELLOW, padding: '0 10px', borderRadius: 10, margin: '0 4px'} : {margin: '0 6px'}}>{w}</span>
        ))}
      </div>
    </div>
  );
};

const Source: React.FC<{text: string}> = ({text}) => (
  <div style={{position: 'absolute', left: 36, bottom: 28, fontFamily: FONT.title, fontWeight: 600, fontSize: 20, color: INK, background: 'rgba(255,244,222,0.85)', padding: '4px 12px', borderRadius: 8}}>Source: {text}</div>
);

const Scene: React.FC<{id: string; k: number; dur: number}> = ({id, k, dur}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  const enter = pop(frame, fps);
  // Zoom lent permanent, sens alterné d'un plan à l'autre ; petite « secousse » d'entrée.
  const zoomIn = k % 2 === 0;
  const s = (zoomIn ? 1.02 + (t / Math.max(dur, 1)) * 0.09 : 1.11 - (t / Math.max(dur, 1)) * 0.08) * (1.04 - 0.04 * enter);
  const x = (k % 3 - 1) * 14 * (t / Math.max(dur, 1));
  return (
    <AbsoluteFill style={{background: CREAM, overflow: 'hidden'}}>
      <Img src={staticFile(`cartoon/illus/${id}.png`)} style={{width: '100%', height: '100%', objectFit: 'cover', transform: `scale(${s}) translateX(${x}px)`}} />
    </AbsoluteFill>
  );
};

const Calc: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const rows = [
    {d: 0.2, l: 'SNACKS & DRINKS SOLD', r: '$1.00', c: INK},
    {d: 1.6, l: 'COST OF THE FOOD ITSELF', r: '18¢', c: CORAL},
  ];
  const coin = pop(frame, fps, 2.4);
  return (
    <AbsoluteFill style={{background: CREAM, fontFamily: FONT.title, color: INK, justifyContent: 'center', alignItems: 'center'}}>
      <div style={{width: 1300}}>
        {rows.map((r, k) => {
          const p = pop(frame, fps, r.d);
          return (
            <div key={k} style={{display: 'flex', justifyContent: 'space-between', alignItems: 'baseline', borderBottom: `5px solid ${INK}`, padding: '26px 0', opacity: Math.min(1, p * 1.4), transform: `translateX(${(1 - p) * -60}px)`}}>
              <span style={{fontWeight: 800, fontSize: 56}}>{r.l}</span>
              <span style={{fontWeight: 900, fontSize: 120, color: r.c}}>{r.r}</span>
            </div>
          );
        })}
        <div style={{marginTop: 40, display: 'flex', gap: 30, alignItems: 'center', transform: `scale(${coin})`, transformOrigin: 'left center'}}>
          {/* 100 petites pièces, 18 en corail : la part de la nourriture */}
          <div style={{display: 'grid', gridTemplateColumns: 'repeat(25, 34px)', gap: 8}}>
            {Array.from({length: 100}).map((_, i) => (
              <div key={i} style={{width: 34, height: 34, borderRadius: 17, border: `3px solid ${INK}`, background: i < 18 ? CORAL : YELLOW, opacity: frame / fps > 2.4 + i * 0.012 ? 1 : 0}} />
            ))}
          </div>
        </div>
      </div>
    </AbsoluteFill>
  );
};

const Bars: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const bars = [
    {l: 'OF A TICKET DOLLAR', v: 0.5, t: '≈ 50¢', c: TEAL, d: 0.2},
    {l: 'OF A SNACK DOLLAR', v: 0.82, t: '≈ 82¢', c: CORAL, d: 1.0},
  ];
  return (
    <AbsoluteFill style={{background: CREAM, fontFamily: FONT.title, color: INK, padding: '120px 220px'}}>
      <div style={{fontWeight: 900, fontSize: 58, marginBottom: 60}}>WHAT THE THEATER KEEPS</div>
      {bars.map((b, k) => {
        const p = interpolate(pop(frame, fps, b.d), [0, 1], [0, b.v]);
        return (
          <div key={k} style={{marginBottom: 70}}>
            <div style={{fontWeight: 800, fontSize: 40, marginBottom: 16}}>{b.l}</div>
            <div style={{display: 'flex', alignItems: 'center', gap: 30}}>
              <div style={{height: 110, width: 1100 * p, background: b.c, border: `6px solid ${INK}`, borderRadius: 18, boxShadow: `0 8px 0 ${INK}`}} />
              <div style={{fontWeight: 900, fontSize: 96, opacity: p > 0.05 ? 1 : 0}}>{b.t}</div>
            </div>
          </div>
        );
      })}
    </AbsoluteFill>
  );
};

export const Cartoon: React.FC<CartoonProps> = ({lines, timeline}) => {
  const {fps} = useVideoConfig();
  const T = timeline.lines;
  const total = Math.ceil(timeline.duration * fps);
  const cut = lines.findIndex((l) => l.music === 'cut');
  const cutAt = cut >= 0 ? Math.round(T[cut].start * fps) : total;
  const resume = cut >= 0 ? Math.round((T[cut].end + (lines[cut].pause_after ?? 0.35)) * fps) : total;
  return (
    <AbsoluteFill style={{background: CREAM}}>
      {lines.map((l, i) => {
        const from = i === 0 ? 0 : Math.round(T[i].start * fps);
        const to = i + 1 < lines.length ? Math.round(T[i + 1].start * fps) : total;
        const dur = (to - from) / fps;
        return (
          <Sequence key={i} from={from} durationInFrames={Math.max(1, to - from)} name={`l${i}`}>
            {l.card === 'calc' ? <Calc /> : l.card === 'bars' ? <Bars /> : l.scene ? <Scene id={l.scene} k={i} dur={dur} /> : null}
            {l.caption ? <Caption text={l.caption} /> : null}
            {l.source ? <Source text={l.source} /> : null}
            {l.sfx ? <Audio src={staticFile(`sfx/${l.sfx}.wav`)} volume={l.sfx === 'crowd' ? 0.5 : 0.35} /> : null}
          </Sequence>
        );
      })}
      {/* Musique d'ouverture (claire), coupée net sur la révélation, puis thème d'enquête discret. */}
      <Sequence from={0} durationInFrames={cutAt}>
        <Audio src={staticFile('cartoon/music-a.mp3')} volume={(f) => interpolate(f, [0, 10], [0, 0.16], {extrapolateRight: 'clamp'})} />
      </Sequence>
      <Sequence from={resume} durationInFrames={total - resume}>
        <Audio src={staticFile('cartoon/music-b.mp3')} volume={(f) => interpolate(f, [0, 20, total - resume - 30, total - resume], [0, 0.12, 0.12, 0], {extrapolateRight: 'clamp'})} />
      </Sequence>
      <Audio src={staticFile('cartoon/narration.wav')} />
    </AbsoluteFill>
  );
};
