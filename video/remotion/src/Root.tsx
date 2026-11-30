import React from 'react';
import { Composition, staticFile } from 'remotion';
import { Short, ShortProps } from './Short';

const FPS = 30;
export const Root: React.FC = () => (
  <Composition
    id="Short"
    component={Short}
    width={1080}
    height={1920}
    fps={FPS}
    durationInFrames={FPS * 90}
    defaultProps={{ timing: null, shots: [], clips: {}, musicVolume: 1 } as ShortProps}
    calculateMetadata={async () => {
      const [timing, shots, clips] = await Promise.all(
        ['timing.json', 'shots.json', 'clips.json'].map((f) => fetch(staticFile(f)).then((r) => r.json()))
      );
      return {
        durationInFrames: Math.ceil((timing.duration + 1.2) * FPS),
        props: { timing, shots, clips, musicVolume: 1 },
      };
    }}
  />
);
