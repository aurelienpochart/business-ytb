// Miniature du format dessin animé (22/12/2026), d'après la miniature d'Economics Decoded à 1,9 M (s'inspirer, pas copier) :
// la scène elle-même plein cadre, un titre de 2 à 4 mots qui nomme le secret, 2 ou 3 étiquettes fléchées sur les objets.
// thumbnail.json : {"variant": "cartoon", "image": "thumb", "words": "THE *POPCORN* TRICK", "titleAt": "top",
//   "labels": [{"text": "82¢ PROFIT", "x": 60, "y": 470, "tx": 330, "ty": 400}]}  (px sur 1280 x 720 ; x,y = coin de l'étiquette, tx,ty = pointe de la flèche)
import React from 'react';
import {AbsoluteFill, Img, staticFile} from 'remotion';
import {FONT} from './theme';

const INK = '#2B2118';
const YELLOW = '#FFC83D';
const CORAL = '#F0644B';

export type ThumbCartoonProps = {
  variant: 'cartoon';
  image?: string;
  words?: string;
  titleAt?: 'top' | 'bottom';
  focus?: [number, number];
  zoom?: number;
  labels?: {text: string; x: number; y: number; tx?: number; ty?: number; color?: string}[];
};

export const isCartoonVariant = (v: unknown): v is 'cartoon' => v === 'cartoon';

const Arrow: React.FC<{x1: number; y1: number; x2: number; y2: number}> = ({x1, y1, x2, y2}) => {
  // Courbe douce de l'étiquette vers l'objet, pointe pleine.
  const mx = (x1 + x2) / 2 + (y2 - y1) * 0.25;
  const my = (y1 + y2) / 2 - (x2 - x1) * 0.25;
  const a = Math.atan2(y2 - my, x2 - mx);
  const h = 44;
  const p1 = `${x2 - h * Math.cos(a - 0.45)},${y2 - h * Math.sin(a - 0.45)}`;
  const p2 = `${x2 - h * Math.cos(a + 0.45)},${y2 - h * Math.sin(a + 0.45)}`;
  return (
    <g>
      <path d={`M${x1},${y1} Q${mx},${my} ${x2},${y2}`} fill="none" stroke={INK} strokeWidth={20} strokeLinecap="round" />
      <path d={`M${x1},${y1} Q${mx},${my} ${x2},${y2}`} fill="none" stroke="#fff" strokeWidth={10} strokeLinecap="round" />
      <polygon points={`${x2},${y2} ${p1} ${p2}`} fill="#fff" stroke={INK} strokeWidth={7} strokeLinejoin="round" />
    </g>
  );
};

export const ThumbnailCartoon: React.FC<ThumbCartoonProps> = ({image = 'thumb', words = '', titleAt = 'top', focus = [0.5, 0.5], zoom = 1, labels = []}) => {
  const parts = words.split(/(\*[^*]+\*)/).filter(Boolean);
  return (
    <AbsoluteFill style={{background: '#FFF4DE', overflow: 'hidden', fontFamily: FONT.title}}>
      <Img src={staticFile(`illus/${image}.png`)} style={{width: '100%', height: '100%', objectFit: 'cover', transformOrigin: `${focus[0] * 100}% ${focus[1] * 100}%`, transform: `scale(${zoom})`}} />
      {words ? (
        <div style={{position: 'absolute', left: 0, right: 0, [titleAt]: 22, textAlign: 'center', fontWeight: 900, fontSize: 104, lineHeight: 1, letterSpacing: -2, color: '#fff', WebkitTextStroke: `14px ${INK}`, paintOrder: 'stroke fill', textShadow: `0 8px 0 ${INK}`}}>
          {parts.map((p, k) => (p.startsWith('*') ? <span key={k} style={{color: YELLOW}}>{p.slice(1, -1)}</span> : <span key={k}>{p}</span>))}
        </div>
      ) : null}
      <svg width={1280} height={720} style={{position: 'absolute', inset: 0}}>
        {labels.filter((l) => l.tx !== undefined && l.ty !== undefined).map((l, k) => (
          <Arrow key={k} x1={l.x + 120} y1={l.y + (l.ty! > l.y ? 70 : 0)} x2={l.tx!} y2={l.ty!} />
        ))}
      </svg>
      {labels.map((l, k) => (
        <div key={k} style={{position: 'absolute', left: l.x, top: l.y, background: '#fff', border: `6px solid ${INK}`, borderRadius: 16, boxShadow: `0 7px 0 ${INK}`, padding: '6px 18px', fontWeight: 900, fontSize: 44, color: l.color ?? CORAL, whiteSpace: 'nowrap'}}>{l.text}</div>
      ))}
    </AbsoluteFill>
  );
};
