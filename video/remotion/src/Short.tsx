import React from 'react';
import { AbsoluteFill, Loop, Sequence, OffthreadVideo, staticFile, useCurrentFrame, useVideoConfig, interpolate, spring, random } from 'remotion';

export type Word = { text: string; start: number; end: number };
export type ShotP = { id: number; tag: string; clip: string | null; clipStartFrame: number; clipUsable: number; from: number; to: number; move: 'in' | 'out' | 'pan' };
export type ShortProps = { durationInFrames: number; words: Word[]; shots: ShotP[]; draft: boolean };

const CAPTION_COLOR = '#EDFD00';
const FONT = '"LilitaOne", "Arial Black", sans-serif';
export const fontCss = `@font-face{font-family:LilitaOne;src:url(${staticFile('fonts/lilita-one-latin-400-normal.woff2')}) format('woff2');}`;

// ---------- Our own placeholder look: red sky, skyline, swaying black roots, drifting particles ----------
const Roots: React.FC<{ seed: number; f: number }> = ({ seed, f }) => {
  const paths = Array.from({ length: 7 }, (_, i) => {
    const x0 = random(`rx${seed}${i}`) * 1080;
    const fromTop = i % 2 === 0;
    const y0 = fromTop ? -20 : 1960;
    const len = 500 + random(`rl${seed}${i}`) * 700;
    const sway = Math.sin(f / 22 + i * 1.7) * 38;
    const x1 = x0 + sway + (random(`rd${seed}${i}`) - 0.5) * 260;
    const y1 = fromTop ? len : 1920 - len;
    const cx = (x0 + x1) / 2 + Math.cos(f / 30 + i) * 90;
    const cy = (y0 + y1) / 2;
    return { d: `M${x0},${y0} Q${cx},${cy} ${x1},${y1}`, w: 14 + random(`rw${seed}${i}`) * 26 };
  });
  return (
    <svg width="1080" height="1920" style={{ position: 'absolute', inset: 0 }}>
      {paths.map((p, i) => <path key={i} d={p.d} stroke="#050203" strokeWidth={p.w} fill="none" strokeLinecap="round" />)}
    </svg>
  );
};

const Placeholder: React.FC<{ shot: ShotP }> = ({ shot }) => {
  const f = useCurrentFrame();
  const s = shot.id;
  const skyline = Array.from({ length: 11 }, (_, i) => ({ x: i * 100 - 20, w: 90 + random(`sw${s}${i}`) * 40, h: 220 + random(`sh${s}${i}`) * 520 }));
  return (
    <AbsoluteFill style={{ background: 'linear-gradient(180deg,#3a0507 0%,#8a0f0f 42%,#c0331f 60%,#1a0405 61%,#0b0203 100%)' }}>
      <svg width="1080" height="1920" style={{ position: 'absolute', inset: 0 }}>
        {skyline.map((b, i) => <rect key={i} x={b.x} y={1170 - b.h} width={b.w} height={b.h} fill="#120304" />)}
        {skyline.map((b, i) => i % 2 === 0 && <rect key={'w' + i} x={b.x + 18} y={1170 - b.h + 40} width={14} height={20} fill="#ff6a3a" opacity={0.5 + 0.4 * Math.sin(f / 9 + i)} />)}
      </svg>
      {/* roots removed by user rule */}
      {Array.from({ length: 34 }, (_, i) => (
        <div key={i} style={{ position: 'absolute', borderRadius: '50%', background: 'rgba(255,230,220,0.55)',
          width: 5 + random(`pw${s}${i}`) * 9, height: 5 + random(`pw${s}${i}`) * 9, left: `${random(`px${s}${i}`) * 100}%`,
          top: `${(random(`py${s}${i}`) * 100 + f * (0.1 + random(`ps${i}`) * 0.3)) % 100}%` }} />
      ))}
      <div style={{ position: 'absolute', top: 120, left: 50, right: 50, fontFamily: 'Arial, sans-serif', fontWeight: 700, color: 'rgba(255,255,255,0.8)' }}>
        <div style={{ fontSize: 30, letterSpacing: 4 }}>DRAFT · NO CLIP YET</div>
        <div style={{ fontSize: 52, marginTop: 10 }}>record: {shot.tag}</div>
      </div>
    </AbsoluteFill>
  );
};

const Vignette: React.FC = () => (
  <AbsoluteFill style={{ background: 'radial-gradient(ellipse at center, transparent 45%, rgba(0,0,0,0.65) 100%)' }} />
);

const ShotView: React.FC<{ shot: ShotP }> = ({ shot }) => {
  const f = useCurrentFrame();
  const dur = shot.to - shot.from;
  const p = f / Math.max(1, dur - 1);
  const base = shot.move === 'out' ? interpolate(p, [0, 1], [1.2, 1.05]) : shot.move === 'pan' ? 1.14 : interpolate(p, [0, 1], [1.05, 1.2]);
  const dx = (shot.move === 'pan' ? interpolate(p, [0, 1], [-45, 45]) : 0) + Math.sin(f / 5 + shot.id) * 6;
  const dy = Math.cos(f / 6 + shot.id * 2) * 6;
  return (
    <AbsoluteFill style={{ transform: `translate(${dx}px, ${dy}px) scale(${base})` }}>
      {shot.clip
        ? (() => {
            const vid = <OffthreadVideo src={staticFile(shot.clip!)} startFrom={shot.clipStartFrame} muted style={{ width: '100%', height: '100%', objectFit: 'cover' }} />;
            return shot.clipUsable < dur ? <Loop durationInFrames={Math.max(1, shot.clipUsable)}>{vid}</Loop> : vid;
          })()
        : <Placeholder shot={shot} />}
    </AbsoluteFill>
  );
};

export const CaptionWord: React.FC<{ text: string }> = ({ text }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const sp = spring({ frame: f, fps, config: { damping: 12, stiffness: 260 }, durationInFrames: 8 });
  const scale = interpolate(sp, [0, 1], [0.7, 1]);
  return (
    <AbsoluteFill style={{ justifyContent: 'flex-start', alignItems: 'center' }}>
      <div style={{ marginTop: 1150, fontFamily: FONT, fontSize: 132, color: CAPTION_COLOR, textTransform: 'lowercase',
        transform: `scale(${scale})`, WebkitTextStroke: '14px #0a0a0a', paintOrder: 'stroke fill' as any,
        textShadow: '0 8px 0 rgba(0,0,0,0.55), 0 12px 24px rgba(0,0,0,0.6)', textAlign: 'center', padding: '0 60px', lineHeight: 1 }}>
        {text.replace(/[.,!?;:"“”]/g, '')}
      </div>
    </AbsoluteFill>
  );
};

export const Short: React.FC<ShortProps> = ({ words, shots }) => (
  <AbsoluteFill style={{ background: '#000' }}>
    <style>{fontCss}</style>
    {shots.map((s) => (
      <Sequence key={s.id} from={s.from} durationInFrames={Math.max(1, s.to - s.from)} layout="none"><ShotView shot={s} /></Sequence>
    ))}
    <Vignette />
    {words.map((w, i) => {
      const from = Math.round(w.start * 30);
      const next = words[i + 1];
      const endT = Math.min(next ? next.start : w.end + 0.4, w.end + 0.45);
      return (
        <Sequence key={i} from={from} durationInFrames={Math.max(3, Math.round(endT * 30) - from)} layout="none"><CaptionWord text={w.text} /></Sequence>
      );
    })}
  </AbsoluteFill>
);
