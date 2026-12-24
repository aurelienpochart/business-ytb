// Vidéo longue au format « dessin animé à personnages » (demande d'aurelien du 22/12/2026 :
// « fais la version améliorée et améliore encore à chaque vidéo »). Activé par "style": "cartoon" dans metadata.json.
// Même chaîne que les autres vidéos (script.md -> timeline.json, visuals.json, écran de fin), mais :
// - illustrations générées (videos/<v>/illus/<id>.png, pipeline/cartoon_assets.py) avec la distribution récurrente ;
// - plans courts : un plan qui dure plus de 6 s est recoupé automatiquement (contrechamp resserré) ;
// - transitions glissées + whoosh, bulle de 2 à 5 mots qui apparaît mot à mot, chiffres surlignés ;
// - cartes dessinées (calcul, barres, chiffre, duel, étapes) dans la même palette claire ;
// - pas de carte de chapitre, pas de HUD, pas d'ident ; écran de fin dessiné.
import React from 'react';
import {AbsoluteFill, Audio, Easing, Img, interpolate, OffthreadVideo, Sequence, spring, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {FONT} from './theme';
import {Segment, VideoProps, Visual} from './types';

export const INK = '#2B2118';
export const CREAM = '#FFF4DE';
export const PAPER = '#FFFBF2';
export const YELLOW = '#FFC83D';
export const CORAL = '#F0644B';
export const TEAL = '#1FA39A';
export const NAVY = '#2E4A7D';
const COLORS: Record<string, string> = {ink: INK, yellow: YELLOW, coral: CORAL, teal: TEAL, navy: NAVY, cream: CREAM};
const col = (c?: string) => (c ? COLORS[c] ?? c : INK);

const TRANS = 8; // images de transition glissée entre deux plans
const MAX_SHOT = 6; // s : au-delà, le plan est recoupé (règle « jamais plus de 6 s »)
const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;

const pop = (frame: number, fps: number, delay = 0, damping = 11) =>
  spring({frame: frame - delay * fps, fps, config: {damping, stiffness: 160, mass: 0.6}});

// ---------- éléments communs ----------

// Bulle : 2 à 5 mots, apparition mot à mot, chiffres ($ ¢ % ≈ x) surlignés en jaune.
export const Bubble: React.FC<{text: string; top?: number; size?: number; delay?: number}> = ({text, top = 56, size = 64, delay = 0.12}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const p = pop(frame, fps, delay);
  const words = text.replace(/≈ /g, '≈\u00a0').split(' ');
  return (
    <div style={{position: 'absolute', top, left: 0, right: 0, display: 'flex', justifyContent: 'center', pointerEvents: 'none'}}>
      <div style={{transform: `scale(${0.7 + 0.3 * p}) rotate(${(1 - p) * -2.5}deg)`, opacity: Math.min(1, p * 1.6), background: '#FFFFFF', border: `6px solid ${INK}`, borderRadius: 26, padding: '16px 34px', boxShadow: `0 10px 0 ${INK}`, fontFamily: FONT.title, fontWeight: 900, fontSize: size, letterSpacing: 1, color: INK, maxWidth: 1600, textAlign: 'center', lineHeight: 1.15}}>
        {words.map((w, k) => {
          const q = pop(frame, fps, delay + 0.05 + k * 0.07, 13);
          const hot = /[$¢%≈\d]/.test(w);
          return (
            <span key={k} style={{display: 'inline-block', transform: `translateY(${(1 - q) * 18}px) scale(${0.85 + 0.15 * q})`, opacity: Math.min(1, q * 2), ...(hot ? {background: YELLOW, padding: '0 10px', borderRadius: 10, margin: '0 4px'} : {margin: '0 7px'})}}>{w}</span>
          );
        })}
      </div>
    </div>
  );
};

export const Source: React.FC<{text?: string}> = ({text}) =>
  text ? (
    <div style={{position: 'absolute', left: 36, bottom: 28, fontFamily: FONT.title, fontWeight: 600, fontSize: 20, color: INK, background: 'rgba(255,244,222,0.88)', padding: '4px 12px', borderRadius: 8}}>Source: {text}</div>
  ) : null;

// Bulle de dialogue (24/12/2026, dissection The Infographics Show : les personnages PARLENT, l'histoire passe par
// eux). say = {text, x, y} : x, y = position de la bouche du personnage en fraction de l'image ; la bulle se place
// au-dessus, côté opposé au bord le plus proche, avec une pointe vers la bouche. delay en s.
export type Say = {text: string; x?: number; y?: number; delay?: number};
export const SpeechBubble: React.FC<Say> = ({text, x = 0.5, y = 0.45, delay = 0.35}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const p = pop(frame, fps, delay, 12);
  const W = 1920, H = 1080;
  const mx = x * W, my = y * H;
  const right = x < 0.5; // bulle à droite de la bouche si le personnage est à gauche
  const bw = Math.min(760, 120 + text.length * 22);
  const bx = Math.max(40, Math.min(W - bw - 40, right ? mx + 40 : mx - bw - 40));
  const by = Math.max(150, my - 330);
  const tailX = Math.max(bx + 50, Math.min(bx + bw - 50, mx + (right ? 60 : -60)));
  return (
    <AbsoluteFill style={{pointerEvents: 'none', opacity: Math.min(1, p * 1.8)}}>
      <svg width={W} height={H} style={{position: 'absolute', left: 0, top: 0}}>
        <path d={`M ${tailX - 34} ${by + 150} L ${mx + (right ? 18 : -18)} ${my - 26} L ${tailX + 34} ${by + 150} Z`} fill="#FFFFFF" stroke={INK} strokeWidth={6} strokeLinejoin="round" transform={`translate(0 ${(1 - p) * 20})`} />
      </svg>
      <div style={{position: 'absolute', left: bx, top: by, width: bw, transformOrigin: `${tailX - bx}px 100%`, transform: `scale(${0.6 + 0.4 * p}) rotate(${(1 - p) * (right ? 4 : -4)}deg)`, background: '#FFFFFF', border: `6px solid ${INK}`, borderRadius: 40, padding: '22px 30px', boxSizing: 'border-box', fontFamily: FONT.title, fontWeight: 800, fontSize: 50, lineHeight: 1.15, color: INK, textAlign: 'center', boxShadow: `0 8px 0 ${INK}`}}>
        {text}
      </div>
    </AbsoluteFill>
  );
};

// Fond des cartes : papier crème, trame de points discrète, halo chaud au centre.
// 24/12/2026 : fond bleu ciel vif (aurelien : « des couleurs moins ternes », style bonshommes).
const Paper: React.FC<{children: React.ReactNode}> = ({children}) => (
  <AbsoluteFill style={{background: `radial-gradient(ellipse at 50% 45%, #D9F3FF 0%, #8FD6FF 75%)`, fontFamily: FONT.title, color: INK}}>
    <AbsoluteFill style={{backgroundImage: `radial-gradient(rgba(43,33,24,0.07) 2px, transparent 2.5px)`, backgroundSize: '34px 34px'}} />
    {children}
  </AbsoluteFill>
);

// Vignette ronde d'une illustration (personnage qui réagit à côté d'une carte).
const Side: React.FC<{id: string; delay?: number; focus?: [number, number]}> = ({id, delay = 0.3, focus = [0.5, 0.45]}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const p = pop(frame, fps, delay);
  return (
    <div style={{position: 'absolute', right: 110, top: 300, width: 480, height: 480, borderRadius: 240, overflow: 'hidden', border: `8px solid ${INK}`, boxShadow: `0 12px 0 ${INK}`, transform: `scale(${p}) rotate(${(1 - p) * 8}deg)`, background: CREAM}}>
      <Img src={staticFile(`illus/${id}.png`)} style={{width: '200%', height: '200%', objectFit: 'cover', transform: `translate(${-focus[0] * 100 + 25}%, ${-focus[1] * 100 + 25}%)`}} />
    </div>
  );
};

// ---------- blocs ----------

type Move = 'in' | 'out' | 'left' | 'right' | 'up' | 'punch';
type SceneProps = {id: string; caption?: string; say?: Say; move?: Move; focus?: [number, number]; source?: string; anim?: number; dur: number; k: number};

const Shot: React.FC<{id: string; move: Move; focus: [number, number]; dur: number; base?: number}> = ({id, move, focus, dur, base = 1}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const u = Math.min(1, frame / Math.max(1, dur * fps));
  const e = Easing.inOut(Easing.sin)(u);
  let s = 1.03, x = 0, y = 0;
  if (move === 'in') s = 1.03 + 0.1 * e;
  if (move === 'out') s = 1.14 - 0.1 * e;
  if (move === 'left') { s = 1.1; x = 40 - 80 * e; }
  if (move === 'right') { s = 1.1; x = -40 + 80 * e; }
  if (move === 'up') { s = 1.1; y = 30 - 60 * e; }
  if (move === 'punch') s = 1.0 + 0.32 * pop(frame, fps, 0, 14) + 0.03 * e; // coup de zoom sur une révélation
  return (
    <AbsoluteFill style={{background: CREAM, overflow: 'hidden'}}>
      <Img src={staticFile(`illus/${id}.png`)} style={{width: '100%', height: '100%', objectFit: 'cover', transformOrigin: `${focus[0] * 100}% ${focus[1] * 100}%`, transform: `scale(${s * base}) translate(${x}px, ${y}px)`}} />
    </AbsoluteFill>
  );
};

// Plan animé (videos/<v>/anim/<id>.mp4, pipeline/cartoon_motion.py) : les personnages bougent vraiment.
// Ralenti au plus jusqu'à 0,67x pour couvrir le plan ; caméra presque fixe (le mouvement est dans l'image).
const AnimShot: React.FC<{id: string; seconds: number; dur: number}> = ({id, seconds, dur}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const rate = Math.max(0.67, Math.min(1, seconds / Math.max(0.1, dur)));
  const s = 1.02 + 0.03 * Math.min(1, frame / Math.max(1, dur * fps));
  return (
    <AbsoluteFill style={{background: CREAM, overflow: 'hidden'}}>
      <OffthreadVideo src={staticFile(`anim/${id}.mp4`)} muted playbackRate={rate} style={{width: '100%', height: '100%', objectFit: 'cover', transform: `scale(${s})`}} />
    </AbsoluteFill>
  );
};

const MOVES: Move[] = ['in', 'right', 'out', 'left', 'in', 'up'];

const Scene: React.FC<SceneProps> = ({id, caption, say, move, focus = [0.5, 0.45], source, anim, dur, k}) => {
  const {fps} = useVideoConfig();
  const m = move ?? MOVES[k % MOVES.length];
  if (anim) {
    // Le clip couvre jusqu'à anim / 0,67 s ; au-delà, on enchaîne sur l'illustration fixe en plan serré.
    const cover = Math.min(dur, anim / 0.67);
    return (
      <AbsoluteFill>
        <Sequence durationInFrames={Math.max(1, Math.round(cover * fps) + 1)} layout="none">
          <AnimShot id={id} seconds={anim} dur={cover} />
        </Sequence>
        {dur > cover + 0.3 ? (
          <Sequence from={Math.round(cover * fps)} layout="none">
            <Shot id={id} move="in" focus={focus} dur={dur - cover} base={1.22} />
          </Sequence>
        ) : null}
        {caption ? <Bubble text={caption} /> : null}
        {say ? <SpeechBubble {...say} /> : null}
        <Source text={source} />
      </AbsoluteFill>
    );
  }
  // Plan trop long : recoupé en contrechamps resserrés (même image, cadre plus serré sur le point d'intérêt).
  const parts = Math.max(1, Math.ceil(dur / MAX_SHOT));
  const each = dur / parts;
  return (
    <AbsoluteFill>
      {Array.from({length: parts}).map((_, j) => (
        <Sequence key={j} from={Math.round(j * each * fps)} durationInFrames={Math.max(1, Math.round(each * fps) + (j < parts - 1 ? 1 : 0))} layout="none">
          <Shot id={id} move={j === 0 ? m : MOVES[(k + j * 2) % MOVES.length]} focus={focus} dur={each} base={j === 0 ? 1 : 1.22 + 0.08 * (j % 2)} />
        </Sequence>
      ))}
      {caption ? <Bubble text={caption} /> : null}
      {say ? <SpeechBubble {...say} /> : null}
      <Source text={source} />
    </AbsoluteFill>
  );
};

// Calcul ligne par ligne ; option : grille de 100 pièces dont `hit` en corail.
const Calc: React.FC<{title?: string; rows: {label: string; value: string; color?: string}[]; coins?: {hit: number; label?: string}; side?: string; source?: string}> = ({title, rows, coins, side, source}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const step = 1.3;
  const cd = 0.3 + rows.length * step;
  const w = side ? 1060 : 1300;
  return (
    <Paper>
      <div style={{position: 'absolute', left: side ? 130 : (1920 - w) / 2, top: coins ? 150 : 250, width: w}}>
        {title ? <div style={{fontWeight: 900, fontSize: 56, marginBottom: 20, opacity: pop(frame, fps, 0)}}>{title}</div> : null}
        {rows.map((r, k) => {
          const p = pop(frame, fps, 0.3 + k * step);
          const last = k === rows.length - 1 && rows.length > 2;
          return (
            <div key={k} style={{display: 'flex', justifyContent: 'space-between', alignItems: 'baseline', borderBottom: `5px solid ${INK}`, borderTop: last ? `5px solid ${INK}` : undefined, padding: '20px 0', opacity: Math.min(1, p * 1.4), transform: `translateX(${(1 - p) * -60}px)`}}>
              <span style={{fontWeight: 800, fontSize: 50}}>{r.label}</span>
              <span style={{fontWeight: 900, fontSize: 108, color: col(r.color), transform: `scale(${0.6 + 0.4 * p})`, display: 'inline-block'}}>{r.value}</span>
            </div>
          );
        })}
        {coins ? (
          <div style={{marginTop: 36, transform: `scale(${pop(frame, fps, cd)})`, transformOrigin: 'left center'}}>
            <div style={{display: 'grid', gridTemplateColumns: `repeat(25, ${side ? 32 : 36}px)`, gap: 8}}>
              {Array.from({length: 100}).map((_, i) => (
                <div key={i} style={{width: side ? 32 : 36, height: side ? 32 : 36, borderRadius: 20, border: `3px solid ${INK}`, background: i < coins.hit ? CORAL : YELLOW, opacity: frame / fps > cd + i * 0.012 ? 1 : 0}} />
              ))}
            </div>
            {coins.label ? <div style={{fontWeight: 800, fontSize: 36, marginTop: 18, opacity: frame / fps > cd + 1.3 ? 1 : 0}}>{coins.label}</div> : null}
          </div>
        ) : null}
      </div>
      {side ? <Side id={side} delay={0.5} /> : null}
      <Source text={source} />
    </Paper>
  );
};

// Barres horizontales dessinées (valeurs relatives au max).
const CBars: React.FC<{title?: string; bars: {label: string; value: number; display: string; color?: string}[]; side?: string; source?: string}> = ({title, bars, side, source}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const max = Math.max(...bars.map((b) => b.value));
  const room = side ? 640 : 1150;
  const gap = bars.length > 3 ? 30 : 60;
  return (
    <Paper>
      <div style={{position: 'absolute', left: 170, top: bars.length > 3 ? 110 : 160, right: 170}}>
        {title ? <div style={{fontWeight: 900, fontSize: 58, marginBottom: 46, opacity: pop(frame, fps, 0)}}>{title}</div> : null}
        {bars.map((b, k) => {
          const p = interpolate(pop(frame, fps, 0.3 + k * 0.8, 14), [0, 1], [0, b.value / max]);
          return (
            <div key={k} style={{marginBottom: gap}}>
              <div style={{fontWeight: 800, fontSize: 38, marginBottom: 12, opacity: frame / fps > 0.2 + k * 0.8 ? 1 : 0}}>{b.label}</div>
              <div style={{display: 'flex', alignItems: 'center', gap: 28}}>
                <div style={{height: bars.length > 3 ? 80 : 104, width: Math.max(8, room * p), background: col(b.color ?? (k % 2 ? 'coral' : 'teal')), border: `6px solid ${INK}`, borderRadius: 18, boxShadow: `0 8px 0 ${INK}`}} />
                <div style={{fontWeight: 900, fontSize: bars.length > 3 ? 72 : 92, opacity: p > 0.02 ? 1 : 0}}>{b.display}</div>
              </div>
            </div>
          );
        })}
      </div>
      {side ? <Side id={side} delay={0.6} /> : null}
      <Source text={source} />
    </Paper>
  );
};

// Un chiffre énorme dans une étoile d'explosion dessinée, avec son étiquette.
const Big: React.FC<{number: string; label: string; kicker?: string; color?: string; side?: string; source?: string}> = ({number, label, kicker, color = 'coral', side, source}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const p = pop(frame, fps, 0.15, 9);
  const q = pop(frame, fps, 0.6);
  const cx = side ? 700 : 960;
  const spikes = 14;
  const pts = Array.from({length: spikes * 2}).map((_, i) => {
    const a = (i / (spikes * 2)) * Math.PI * 2 + frame / fps * 0.08;
    const r = i % 2 ? 300 : 380;
    return `${390 + Math.cos(a) * r},${190 + Math.sin(a) * r * 0.48}`;
  });
  return (
    <Paper>
      {kicker ? <div style={{position: 'absolute', top: 120, left: cx - 700, width: 1400, textAlign: 'center', fontWeight: 800, fontSize: 46, opacity: pop(frame, fps, 0)}}>{kicker}</div> : null}
      <svg width={780} height={380} viewBox="0 0 780 380" style={{position: 'absolute', left: cx - 390, top: 300, transform: `scale(${p})`}}>
        <polygon points={pts.join(' ')} fill={YELLOW} stroke={INK} strokeWidth={8} strokeLinejoin="round" />
      </svg>
      <div style={{position: 'absolute', left: cx - 700, width: 1400, top: 360, textAlign: 'center', fontWeight: 900, fontSize: 230, lineHeight: 1, color: col(color), transform: `scale(${p}) rotate(${(1 - p) * -6}deg)`, WebkitTextStroke: `6px ${INK}`, paintOrder: 'stroke fill'}}>{number}</div>
      <div style={{position: 'absolute', left: cx - 700, width: 1400, top: 760, textAlign: 'center', fontWeight: 900, fontSize: 64, opacity: Math.min(1, q * 1.5), transform: `translateY(${(1 - q) * 30}px)`}}>{label}</div>
      {side ? <Side id={side} delay={0.8} /> : null}
      <Source text={source} />
    </Paper>
  );
};

// Duel : deux colonnes (illustration ronde facultative, chiffre, étiquette), « VS » au milieu.
const Compare: React.FC<{left: {value: string; label: string; id?: string; color?: string}; right: {value: string; label: string; id?: string; color?: string}; title?: string; source?: string}> = ({left, right, title, source}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const col2 = (c: typeof left, k: number) => {
    const p = pop(frame, fps, 0.3 + k * 0.9);
    return (
      <div style={{position: 'absolute', left: k ? 1010 : 110, width: 800, top: title ? 230 : 170, textAlign: 'center', transform: `translateY(${(1 - p) * 80}px)`, opacity: Math.min(1, p * 1.5)}}>
        {c.id ? (
          <div style={{margin: '0 auto 26px', width: 380, height: 380, borderRadius: 190, overflow: 'hidden', border: `8px solid ${INK}`, boxShadow: `0 10px 0 ${INK}`}}>
            <Img src={staticFile(`illus/${c.id}.png`)} style={{width: '100%', height: '100%', objectFit: 'cover'}} />
          </div>
        ) : null}
        <div style={{fontWeight: 900, fontSize: c.id ? 130 : 190, color: col(c.color ?? (k ? 'coral' : 'teal')), WebkitTextStroke: `5px ${INK}`, paintOrder: 'stroke fill', lineHeight: 1}}>{c.value}</div>
        <div style={{fontWeight: 800, fontSize: 46, marginTop: 14}}>{c.label}</div>
      </div>
    );
  };
  const v = pop(frame, fps, 1.1, 8);
  return (
    <Paper>
      {title ? <div style={{position: 'absolute', top: 90, width: '100%', textAlign: 'center', fontWeight: 900, fontSize: 60}}>{title}</div> : null}
      {col2(left, 0)}
      {col2(right, 1)}
      <div style={{position: 'absolute', left: 960 - 80, top: 470, width: 160, height: 160, borderRadius: 80, background: YELLOW, border: `7px solid ${INK}`, display: 'flex', alignItems: 'center', justifyContent: 'center', fontWeight: 900, fontSize: 64, transform: `scale(${v}) rotate(${(1 - v) * 90}deg)`}}>VS</div>
      <Source text={source} />
    </Paper>
  );
};

// Étapes numérotées (2 à 5), une par une.
const Steps: React.FC<{title?: string; items: string[]; side?: string; source?: string}> = ({title, items, side, source}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  return (
    <Paper>
      <div style={{position: 'absolute', left: 170, top: 150, width: side ? 1000 : 1500}}>
        {title ? <div style={{fontWeight: 900, fontSize: 58, marginBottom: 40}}>{title}</div> : null}
        {items.map((it, k) => {
          const p = pop(frame, fps, 0.3 + k * 0.9);
          return (
            <div key={k} style={{display: 'flex', alignItems: 'center', gap: 34, marginBottom: 34, opacity: Math.min(1, p * 1.5), transform: `translateX(${(1 - p) * -70}px)`}}>
              <div style={{width: 96, height: 96, flex: 'none', borderRadius: 48, background: [TEAL, YELLOW, CORAL, NAVY, TEAL][k % 5], border: `6px solid ${INK}`, color: k === 3 ? '#fff' : INK, display: 'flex', alignItems: 'center', justifyContent: 'center', fontWeight: 900, fontSize: 52}}>{k + 1}</div>
              <div style={{fontWeight: 800, fontSize: 52}}>{it}</div>
            </div>
          );
        })}
      </div>
      {side ? <Side id={side} delay={0.4} /> : null}
      <Source text={source} />
    </Paper>
  );
};

// ---------- écran de fin ----------

const CartoonEnd: React.FC<{next?: VideoProps['next']; duration: number}> = ({next, duration}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const a = pop(frame, fps, 0.2);
  const b = pop(frame, fps, 0.6);
  const c = pop(frame, fps, 1.2);
  const out = interpolate(frame, [duration - 0.6 * fps, duration], [1, 0], clamp);
  return (
    <AbsoluteFill style={{opacity: out}}>
      <Paper>
        <div style={{position: 'absolute', top: 70, width: '100%', textAlign: 'center', fontWeight: 900, fontSize: 70, transform: `scale(${a})`}}>{next ? 'WATCH THIS NEXT' : 'THANKS FOR WATCHING'}</div>
        {next ? (
          <div style={{position: 'absolute', left: 960 - 520, top: 200, width: 1040, transform: `scale(${b}) rotate(${(1 - b) * -3}deg)`}}>
            <div style={{width: 1040, height: 585, borderRadius: 28, overflow: 'hidden', border: `8px solid ${INK}`, boxShadow: `0 14px 0 ${INK}`, background: INK}}>
              {next.thumbnail ? <Img src={staticFile(next.thumbnail)} style={{width: '100%', height: '100%', objectFit: 'cover'}} /> : null}
            </div>
            <div style={{marginTop: 34, textAlign: 'center', fontWeight: 800, fontSize: 44, lineHeight: 1.2}}>{next.title}</div>
          </div>
        ) : null}
        <div style={{position: 'absolute', left: 0, right: 0, bottom: 70, display: 'flex', justifyContent: 'center'}}>
          <div style={{transform: `scale(${c})`, background: CORAL, color: '#fff', border: `6px solid ${INK}`, boxShadow: `0 10px 0 ${INK}`, borderRadius: 60, padding: '18px 56px', fontWeight: 900, fontSize: 52}}>SUBSCRIBE</div>
        </div>
      </Paper>
    </AbsoluteFill>
  );
};

// ---------- montage ----------

export const CARTOON_BLOCKS: Record<string, React.FC<any>> = {calc: Calc, bars: CBars, big: Big, compare: Compare, steps: Steps};

const timeOf = (v: Visual, seg: Segment) => {
  if (!v.after) return seg.start;
  const i = seg.text.indexOf(v.after);
  if (i < 0) throw new Error(`« ${v.after} » introuvable dans ${seg.id}`);
  return seg.start + (seg.end - seg.start) * (i / seg.text.length);
};

// Transitions variées (24/12/2026, dissection : « ne jamais utiliser deux fois de suite la même transition ») :
// glissement, déchirure de papier (diagonale + bruit de papier), ouverture en cercle, zoom. Chacune a son bruit.
type TKind = 'slide' | 'rip' | 'iris' | 'zoom';
const TKINDS: TKind[] = ['slide', 'rip', 'slide', 'iris', 'slide', 'zoom', 'rip', 'iris'];
const TSFX: Record<TKind, string> = {slide: 'whoosh', rip: 'rip', iris: 'pop', zoom: 'whoosh-deep'};
export const transitionOf = (k: number, forced?: string): TKind => (forced as TKind) ?? TKINDS[k % TKINDS.length];
const Slide: React.FC<{k: number; kind?: TKind; children: React.ReactNode}> = ({k, kind = 'slide', children}) => {
  const frame = useCurrentFrame();
  const u = interpolate(frame, [0, TRANS], [1, 0], {...clamp, easing: Easing.out(Easing.cubic)});
  if (kind === 'rip') {
    // bord déchiré en dents de scie qui balaie l'écran en diagonale
    const edge = -300 + (1 - u) * 2700;
    const pts: string[] = [];
    for (let yy = 0; yy <= 1080; yy += 60) pts.push(`${edge - yy * 0.35 + ((yy / 60) % 2 ? 26 : -26)}px ${yy}px`);
    return <AbsoluteFill style={{clipPath: u <= 0 ? undefined : `polygon(0 0, ${pts.join(', ')}, 0 1080px)`}}>{children}</AbsoluteFill>;
  }
  if (kind === 'iris') {
    const r = (1 - u) * 1250;
    return <AbsoluteFill style={{clipPath: u <= 0 ? undefined : `circle(${r}px at 50% 50%)`}}>{children}</AbsoluteFill>;
  }
  if (kind === 'zoom') {
    return <AbsoluteFill style={{transform: `scale(${1 + 0.35 * u})`, opacity: 1 - u}}>{children}</AbsoluteFill>;
  }
  const dirs = [[1, 0], [0, 1], [-1, 0], [0, -1]];
  const [dx, dy] = dirs[k % 4];
  return <AbsoluteFill style={{transform: `translate(${dx * u * 1920}px, ${dy * u * 1080}px)`}}>{children}</AbsoluteFill>;
};

export const CartoonVideo: React.FC<VideoProps> = ({timeline, visuals, audio, next}) => {
  const {fps, durationInFrames} = useVideoConfig();
  const byId = new Map(timeline.segments.map((s) => [s.id, s]));
  const f = (t: number) => Math.round(t * fps);
  const narrationEnd = f(timeline.duration);
  const placed = visuals.map((v, i) => {
    const seg = byId.get(v.at);
    if (!seg) throw new Error(`Segment inconnu dans visuals.json : ${v.at}`);
    return {v, from: i === 0 ? 0 : f(timeOf(v, seg))};
  });
  return (
    <AbsoluteFill style={{background: CREAM}}>
      {placed.map(({v, from}, i) => {
        const to = i + 1 < placed.length ? placed[i + 1].from : narrationEnd;
        const dur = Math.max(1, to - from);
        const start = i === 0 ? 0 : from - TRANS;
        const len = dur + (i === 0 ? 0 : TRANS);
        const p = v.props as Record<string, any>;
        const Block = CARTOON_BLOCKS[v.type];
        if (v.type !== 'scene' && !Block) throw new Error(`Type de visuel inconnu (dessin animé) : ${v.type}`);
        return (
          <Sequence key={i} from={start} durationInFrames={len} name={`${v.at} ${v.type} ${p.id ?? ''}`}>
            <Slide k={i} kind={transitionOf(i, p.transition)}>
              <Sequence from={i === 0 ? 0 : TRANS} layout="none">
                {v.type === 'scene' ? <Scene {...(p as SceneProps)} dur={dur / fps} k={i} /> : <Block {...p} />}
                {v.type !== 'scene' && p.caption ? <Bubble text={p.caption} /> : null}
              </Sequence>
            </Slide>
            {i > 0 ? <Audio src={staticFile(p.cut ? 'sfx/whoosh-deep.wav' : `sfx/${TSFX[transitionOf(i, p.transition)]}.wav`)} volume={p.cut ? 0.45 : 0.22} /> : null}
            {p.sfx ? (
              <Sequence from={i === 0 ? 0 : TRANS + Math.round((p.sfxAt ?? 0.2) * fps)} layout="none">
                <Audio src={staticFile(`sfx/${p.sfx}.wav`)} volume={p.sfx === 'crowd' ? 0.45 : 0.35} />
              </Sequence>
            ) : null}
          </Sequence>
        );
      })}
      <Sequence from={narrationEnd} durationInFrames={durationInFrames - narrationEnd} name="fin">
        <CartoonEnd next={next} duration={durationInFrames - narrationEnd} />
        <Audio src={staticFile('sfx/pop.wav')} volume={0.35} />
      </Sequence>
      <Audio src={staticFile(audio)} />
    </AbsoluteFill>
  );
};
