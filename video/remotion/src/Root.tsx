import React from 'react';
import { Composition } from 'remotion';
import { Short, ShortProps } from './Short';

export const Root: React.FC = () => (
  <Composition
    id="Short"
    component={Short}
    width={1080}
    height={1920}
    fps={30}
    durationInFrames={30 * 70}
    defaultProps={{ durationInFrames: 30 * 70, words: [], shots: [], draft: true } as ShortProps}
    calculateMetadata={({ props }) => ({ durationInFrames: props.durationInFrames })}
  />
);
