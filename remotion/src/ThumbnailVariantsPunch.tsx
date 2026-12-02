import React from 'react';
import {AbsoluteFill} from 'remotion';
import {FONT} from './theme';
import {Brand, Photo} from './ThumbnailVariants';

// Miniatures « lisibles sur téléphone » (plan de visibilité du 02/12/2026, pipeline/BOUCLE.md « Miniatures ») :
// une couleur franche, un objet central très gros, un chiffre géant, 2 à 4 mots en sans-serif très gras.
//   choc : panneau de couleur à gauche (chiffre géant + mots), photo bien éclairée plein cadre à droite.
//   duel : deux photos côte à côte, un chiffre chacune (rouge s'il est négatif), le contraste (« 69x ») au centre.
//   fleche : photo plein cadre, chiffre géant jaune cerné de noir, flèche rouge vers l'objet, mots sur bandeau.
export const PUNCH_VARIANTS = ['choc', 'duel', 'fleche'] as const;
export type PunchVariant = (typeof PUNCH_VARIANTS)[number];
export const isPunchVariant = (v?: string): v is PunchVariant => (PUNCH_VARIANTS as readonly string[]).includes(v ?? '');

export type ThumbPunchProps = {
  variant: PunchVariant;
  words?: string; // 2 à 4 mots ; *mot* = accent
  number?: string;
  numberLabel?: string;
  photo?: string;
  photoPosition?: string;
  color?: string; // couleur franche de la vidéo (panneau, bandeau)
  photo2?: string; // duel : seconde photo
  photo2Position?: string;
  number2?: string; // duel : chiffre de droite
  label2?: string; // duel : légende de droite
  arrow?: {x: number; y: number}; // fleche : pointe de la flèche (px sur 1280 x 720)
};

const BLACK = '#0B0B0B';
const YELLOW = '#FFD200';
const RED = '#E8372B';
const HEAVY = 'Inter, "Arial Black", sans-serif';

// Texte noir ou blanc selon la clarté de la couleur de fond.
const inkOn = (hex: string) => {
  const h = hex.replace('#', '');
  const [r, g, b] = [0, 2, 4].map((i) => parseInt(h.slice(i, i + 2), 16) / 255);
  return 0.2126 * r + 0.7152 * g + 0.0722 * b > 0.55 ? BLACK : '#FFFFFF';
};

// Taille du chiffre selon sa longueur, pour qu'il tienne dans la largeur donnée.
const fit = (text: string, width: number, max: number) => Math.min(max, Math.floor(width / (Math.max(text.length, 2) * 0.6)));

const Heavy: React.FC<{text: string; size: number; color: string; accent: string; style?: React.CSSProperties}> = ({text, size, color, accent, style}) => (
  <div style={{fontFamily: HEAVY, fontWeight: 900, fontSize: size, lineHeight: 0.98, letterSpacing: -size * 0.02, textTransform: 'uppercase', color, ...style}}>
    {text.split(/(\*[^*]+\*)/).map((p, i) => (p.startsWith('*') ? <span key={i} style={{color: accent}}>{p.slice(1, -1)}</span> : <React.Fragment key={i}>{p}</React.Fragment>))}
  </div>
);

const Outlined: React.FC<{text: string; size: number; fill?: string; style?: React.CSSProperties}> = ({text, size, fill = YELLOW, style}) => (
  <div
    style={{
      fontFamily: HEAVY,
      fontWeight: 900,
      fontSize: size,
      lineHeight: 1,
      letterSpacing: -size * 0.03,
      color: fill,
      WebkitTextStroke: `${Math.max(6, size * 0.045)}px ${BLACK}`,
      paintOrder: 'stroke fill',
      filter: `drop-shadow(0 ${size * 0.05}px ${size * 0.08}px rgba(0,0,0,0.55))`,
      ...style,
    }}
  >
    {text}
  </div>
);

const bright: React.CSSProperties = {filter: 'saturate(1.15) contrast(1.06) brightness(1.04)'};

// A : panneau de couleur + photo.
const Choc: React.FC<ThumbPunchProps> = ({words = '*Record* profits', number = '$1.5B', numberLabel, photo, photoPosition, color = YELLOW}) => {
  const ink = inkOn(color);
  const accent = ink === BLACK ? RED : YELLOW;
  const panel = 590;
  return (
    <AbsoluteFill style={{background: color, overflow: 'hidden'}}>
      <div style={{position: 'absolute', left: panel - 70, top: 0, width: 1280 - panel + 70, height: 720, clipPath: 'polygon(70px 0, 100% 0, 100% 100%, 0 100%)', background: BLACK}}>
        {photo ? <Photo file={photo} position={photoPosition} style={bright} /> : null}
      </div>
      <div style={{position: 'absolute', left: 48, top: 40, width: panel - 70, display: 'flex', flexDirection: 'column', gap: 10}}>
        <div style={{fontFamily: HEAVY, fontWeight: 900, fontSize: fit(number, panel - 80, 260), lineHeight: 0.95, letterSpacing: -6, color: ink}}>{number}</div>
        {numberLabel ? <div style={{fontFamily: HEAVY, fontWeight: 800, fontSize: 34, color: ink, opacity: 0.85, textTransform: 'uppercase', letterSpacing: 1}}>{numberLabel}</div> : null}
      </div>
      <Heavy text={words} size={86} color={ink} accent={accent} style={{position: 'absolute', left: 48, bottom: 48, width: panel - 90}} />
      <Brand />
    </AbsoluteFill>
  );
};

// B : deux photos, un chiffre chacune, le contraste au centre.
const Duel: React.FC<ThumbPunchProps> = ({words = '*69x*', number = '$1M', numberLabel = 'Ferrari', photo, photoPosition, photo2, photo2Position, number2 = '$15K', label2 = 'Toyota', color = YELLOW}) => (
  <AbsoluteFill style={{background: BLACK, overflow: 'hidden'}}>
    <div style={{position: 'absolute', left: 0, top: 0, width: 636, height: 720, overflow: 'hidden'}}>{photo ? <Photo file={photo} position={photoPosition} style={bright} /> : null}</div>
    <div style={{position: 'absolute', right: 0, top: 0, width: 636, height: 720, overflow: 'hidden'}}>{photo2 ? <Photo file={photo2} position={photo2Position} style={{...bright, filter: 'saturate(0.6) brightness(0.85)'}} /> : null}</div>
    <div style={{position: 'absolute', left: 636, top: 0, width: 8, height: 720, background: BLACK}} />
    <AbsoluteFill style={{background: 'linear-gradient(180deg, transparent 45%, rgba(0,0,0,0.65) 100%)'}} />
    {[
      {n: number, l: numberLabel, x: 40},
      {n: number2, l: label2, x: 684},
    ].map(({n, l, x}, i) => (
      <div key={i} style={{position: 'absolute', left: x, bottom: 36, width: 560, display: 'flex', flexDirection: 'column', gap: 8}}>
        {l ? <div style={{alignSelf: 'flex-start', background: i === 0 ? color : '#FFFFFF', color: i === 0 ? inkOn(color) : BLACK, fontFamily: HEAVY, fontWeight: 900, fontSize: 40, padding: '4px 14px', textTransform: 'uppercase'}}>{l}</div> : null}
        <Outlined text={n ?? ''} size={fit(n ?? '', 560, 150)} fill={/^[−-]/.test(n ?? '') ? '#FF5A4E' : i === 0 ? YELLOW : '#FFFFFF'} />
      </div>
    ))}
    <div style={{position: 'absolute', left: 640 - 150, top: 70, width: 300, display: 'flex', justifyContent: 'center'}}>
      <div style={{background: RED, borderRadius: 18, padding: '6px 26px', boxShadow: '0 10px 40px rgba(0,0,0,0.5)', transform: 'rotate(-4deg)'}}>
        <Heavy text={words} size={120} color="#FFFFFF" accent={YELLOW} />
      </div>
    </div>
    <Brand />
  </AbsoluteFill>
);

// C : photo plein cadre, chiffre cerné, flèche rouge.
const Fleche: React.FC<ThumbPunchProps> = ({words = 'Who *got paid?*', number = '$6.23', photo, photoPosition, arrow = {x: 900, y: 420}}) => {
  const from = {x: 600, y: 230};
  const ang = Math.atan2(arrow.y - from.y, arrow.x - from.x);
  const head = 70;
  const tip = (a: number) => `${arrow.x - head * Math.cos(ang + a)},${arrow.y - head * Math.sin(ang + a)}`;
  return (
    <AbsoluteFill style={{background: BLACK, overflow: 'hidden'}}>
      {photo ? <Photo file={photo} position={photoPosition} style={bright} /> : null}
      <AbsoluteFill style={{background: 'linear-gradient(110deg, rgba(0,0,0,0.55) 0%, rgba(0,0,0,0.1) 45%, transparent 70%)'}} />
      <svg width={1280} height={720} style={{position: 'absolute', inset: 0}}>
        <path d={`M ${from.x} ${from.y} Q ${(from.x + arrow.x) / 2} ${from.y - 60} ${arrow.x} ${arrow.y}`} fill="none" stroke={BLACK} strokeWidth={42} strokeLinecap="round" />
        <path d={`M ${from.x} ${from.y} Q ${(from.x + arrow.x) / 2} ${from.y - 60} ${arrow.x} ${arrow.y}`} fill="none" stroke={RED} strokeWidth={26} strokeLinecap="round" />
        <polygon points={`${arrow.x},${arrow.y} ${tip(0.5)} ${tip(-0.5)}`} fill={RED} stroke={BLACK} strokeWidth={6} strokeLinejoin="round" />
      </svg>
      <Outlined text={number} size={fit(number, 620, 210)} style={{position: 'absolute', left: 44, top: 40}} />
      <div style={{position: 'absolute', left: 0, bottom: 52, background: RED, padding: '10px 30px 10px 44px', maxWidth: 760}}>
        <Heavy text={words} size={78} color="#FFFFFF" accent={YELLOW} />
      </div>
      <Brand />
    </AbsoluteFill>
  );
};

export const ThumbnailVariantPunch: React.FC<ThumbPunchProps> = (p) => {
  if (p.variant === 'duel') return <Duel {...p} />;
  if (p.variant === 'fleche') return <Fleche {...p} />;
  return <Choc {...p} />;
};
