import React from 'react';
import { Composition } from 'remotion';
import { Short, ShortProps } from './Short';
import { Story3D } from './three/Story3D';
import { ShotA, ShotB, ShotC, ShotD } from './three/Shots3D';
import { AvatarFront, AvatarThreeQ, AvatarSide, AvatarClose } from './Avatar';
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
  <Composition id="AvatarNeutral" component={AvatarClose} width={1080} height={1920} fps={30} durationInFrames={1} defaultProps={{ e: "neutral" }} />
  <Composition id="AvatarFear" component={AvatarClose} width={1080} height={1920} fps={30} durationInFrames={1} defaultProps={{ e: "fear" }} />
  <Composition id="AvatarTalkA" component={AvatarClose} width={1080} height={1920} fps={30} durationInFrames={1} defaultProps={{ e: "talkA" }} />
  <Composition id="AvatarTalkB" component={AvatarClose} width={1080} height={1920} fps={30} durationInFrames={1} defaultProps={{ e: "talkB" }} />
  <Composition id="AvatarCreepy" component={AvatarClose} width={1080} height={1920} fps={30} durationInFrames={1} defaultProps={{ e: "creepy" }} />
  <Composition id="AvatarFront" component={AvatarFront} width={1080} height={1920} fps={30} durationInFrames={1} />
  <Composition id="AvatarThreeQ" component={AvatarThreeQ} width={1080} height={1920} fps={30} durationInFrames={1} />
  <Composition id="AvatarSide" component={AvatarSide} width={1080} height={1920} fps={30} durationInFrames={1} />
  <Composition id="ShotA" component={ShotA} width={1080} height={1920} fps={30} durationInFrames={1} />
  <Composition id="ShotB" component={ShotB} width={1080} height={1920} fps={30} durationInFrames={1} />
  <Composition id="ShotC" component={ShotC} width={1080} height={1920} fps={30} durationInFrames={1} />
  <Composition id="ShotD" component={ShotD} width={1080} height={1920} fps={30} durationInFrames={150} />
  <Composition id="Story3D" component={Story3D} width={1080} height={1920} fps={30} durationInFrames={900} defaultProps={{ durationInFrames: 900, words: [], shots: [], sets: [], town: 'marlow' } as any} calculateMetadata={({ props }: any) => ({ durationInFrames: props.durationInFrames })} />
  </>
);
