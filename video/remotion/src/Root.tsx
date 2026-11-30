import React from 'react';
import { Composition } from 'remotion';
import { Short, ShortProps } from './Short';
import { StillStreet, StillInterior, StillCharacter, StillMonster } from './Stills';

export const Root: React.FC = () => (
  <>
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
  <Composition id="StillStreet" component={StillStreet} width={1080} height={1920} fps={30} durationInFrames={1} />
  <Composition id="StillInterior" component={StillInterior} width={1080} height={1920} fps={30} durationInFrames={1} />
  <Composition id="StillCharacter" component={StillCharacter} width={1080} height={1920} fps={30} durationInFrames={1} />
  <Composition id="StillMonster" component={StillMonster} width={1080} height={1920} fps={30} durationInFrames={1} />
  </>
);
