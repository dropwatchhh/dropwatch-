import React from 'react';
import { AbsoluteFill, Audio, Sequence, OffthreadVideo, staticFile, useCurrentFrame, useVideoConfig, interpolate, spring, random } from 'remotion';

type Word = { text: string; start: number; end: number; line: number };
type Line = { i: number; text: string; start: number; end: number };
type Shot = { id: string; line: number; frac: number; title: string; camera: string; move: string };
export type ShortProps = {
  timing: { duration: number; words: Word[]; lines: Line[] } | null;
  shots: Shot[];
  clips: Record<string, string>; // shotId -> filename in public/clips
  musicVolume: number;
};

const CAPTION_COLOR = '#EDFD00'; // sampled from the reference
const FONT = '"LilitaOne", "Arial Black", sans-serif';

const fontCss = `@font-face{font-family:LilitaOne;src:url(${staticFile('fonts/lilita-one-latin-400-normal.woff2')}) format('woff2');}`;

// ---- placeholder look: dark fog gradient + drifting particles, labelled with the shot to record ----
const Placeholder: React.FC<{ shot: Shot; index: number; dur: number }> = ({ shot, index, dur }) => {
  const f = useCurrentFrame();
  const hue = [205, 215, 195][index % 3];
  const t = f / Math.max(1, dur);
  const dots = Array.from({ length: 28 }, (_, i) => i);
  return (
    <AbsoluteFill style={{ background: `linear-gradient(180deg, hsl(${hue} 25% 12%) 0%, hsl(${hue} 18% 28%) 55%, hsl(${hue} 10% 8%) 100%)` }}>
      {dots.map((i) => (
        <div key={i} style={{
          position: 'absolute', borderRadius: '50%', background: 'rgba(235,240,245,0.35)',
          width: 6 + random(`w${index}${i}`) * 10, height: 6 + random(`w${index}${i}`) * 10,
          left: `${random(`x${index}${i}`) * 100}%`,
          top: `${(random(`y${index}${i}`) * 100 + f * (0.15 + random(`s${i}`) * 0.3)) % 100}%`,
        }} />
      ))}
      <AbsoluteFill style={{ background: `radial-gradient(circle at 50% ${40 + t * 10}%, rgba(255,255,255,0.10), transparent 55%)` }} />
      <div style={{ position: 'absolute', top: 150, left: 60, right: 60, color: 'rgba(255,255,255,0.75)', fontFamily: 'Arial, sans-serif', fontWeight: 700 }}>
        <div style={{ fontSize: 34, letterSpacing: 4 }}>PLACEHOLDER · {shot.id}</div>
        <div style={{ fontSize: 56, marginTop: 14, lineHeight: 1.1 }}>{shot.title}</div>
        <div style={{ fontSize: 34, marginTop: 14, fontWeight: 400, opacity: 0.85 }}>{shot.camera}</div>
      </div>
    </AbsoluteFill>
  );
};

const Vignette: React.FC = () => (
  <AbsoluteFill style={{ background: 'radial-gradient(ellipse at center, transparent 45%, rgba(0,0,0,0.65) 100%)', pointerEvents: 'none' }} />
);

// ---- one shot: slow push/pull + subtle handheld shake (camera feel of the reference) ----
const ShotView: React.FC<{ shot: Shot; index: number; dur: number; clip?: string }> = ({ shot, index, dur, clip }) => {
  const f = useCurrentFrame();
  const p = f / Math.max(1, dur - 1);
  const base = shot.move === 'out' ? interpolate(p, [0, 1], [1.18, 1.04]) : shot.move === 'pan' ? 1.12 : interpolate(p, [0, 1], [1.04, 1.18]);
  const dx = (shot.move === 'pan' ? interpolate(p, [0, 1], [-40, 40]) : 0) + Math.sin(f / 5 + index) * 5;
  const dy = Math.cos(f / 6 + index * 2) * 5;
  return (
    <AbsoluteFill style={{ transform: `translate(${dx}px, ${dy}px) scale(${base})` }}>
      {clip ? <OffthreadVideo src={staticFile(`clips/${clip}`)} muted style={{ width: '100%', height: '100%', objectFit: 'cover' }} /> : <Placeholder shot={shot} index={index} dur={dur} />}
    </AbsoluteFill>
  );
};

// ---- single-word pop-in caption, lowercase, lime-yellow, heavy outline ----
const CaptionWord: React.FC<{ text: string }> = ({ text }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const s = spring({ frame: f, fps, config: { damping: 12, stiffness: 260 }, durationInFrames: 8 });
  const scale = interpolate(s, [0, 1], [0.7, 1]);
  return (
    <AbsoluteFill style={{ justifyContent: 'flex-start', alignItems: 'center' }}>
      <div style={{
        marginTop: 1150, fontFamily: FONT, fontSize: 132, color: CAPTION_COLOR, textTransform: 'lowercase',
        transform: `scale(${scale})`, WebkitTextStroke: '14px #0a0a0a', paintOrder: 'stroke fill' as any,
        textShadow: '0 8px 0 rgba(0,0,0,0.55), 0 12px 24px rgba(0,0,0,0.6)', textAlign: 'center', padding: '0 60px', lineHeight: 1,
      }}>{text.replace(/[.,!?;:"“”]/g, '')}</div>
    </AbsoluteFill>
  );
};

export const Short: React.FC<ShortProps> = ({ timing, shots, clips, musicVolume }) => {
  const { fps, durationInFrames } = useVideoConfig();
  if (!timing) return <AbsoluteFill style={{ background: '#000' }} />;

  // shot start times from (line start + frac * line length)
  const starts = shots.map((s) => {
    const L = timing.lines[s.line];
    return L.start + s.frac * (L.end - L.start);
  });
  const frames = starts.map((t) => Math.round(t * fps));
  const total = durationInFrames;

  return (
    <AbsoluteFill style={{ background: '#000' }}>
      <style>{fontCss}</style>
      {shots.map((s, i) => {
        const from = i === 0 ? 0 : frames[i];
        const to = i + 1 < shots.length ? frames[i + 1] : total;
        return (
          <Sequence key={s.id} from={from} durationInFrames={Math.max(1, to - from)} layout="none">
            <ShotView shot={s} index={i} dur={to - from} clip={clips[s.id]} />
          </Sequence>
        );
      })}
      <Vignette />
      {timing.words.map((w, i) => {
        const from = Math.round(w.start * fps);
        const next = timing.words[i + 1];
        const endT = Math.min(next ? next.start : w.end + 0.4, w.end + 0.45);
        const dur = Math.max(3, Math.round(endT * fps) - from);
        return (
          <Sequence key={i} from={from} durationInFrames={dur} layout="none">
            <CaptionWord text={w.text} />
          </Sequence>
        );
      })}
      <Audio src={staticFile('voice.wav')} />
      <Audio src={staticFile('music.wav')} volume={(f) => musicVolume * interpolate(f, [total - 45, total], [1, 0], { extrapolateLeft: 'clamp' })} />
    </AbsoluteFill>
  );
};
