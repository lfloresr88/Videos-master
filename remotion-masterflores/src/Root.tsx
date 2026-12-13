import React from 'react';
import {Composition,staticFile} from 'remotion';
import {Video2,V2_FRAMES} from './Video2';
import {Video3,V3_FRAMES} from './Video3';
import {Estilos,ESTILOS_FRAMES} from './Estilos';
const css=`@font-face{font-family:Poppins;font-weight:400;src:url(${staticFile('fonts/Poppins-Regular.ttf')})}
@font-face{font-family:Poppins;font-weight:500;src:url(${staticFile('fonts/Poppins-Medium.ttf')})}
@font-face{font-family:Poppins;font-weight:600;src:url(${staticFile('fonts/Poppins-SemiBold.ttf')})}
@font-face{font-family:Poppins;font-weight:800;src:url(${staticFile('fonts/Poppins-ExtraBold.ttf')})}`;
const V:React.FC=()=><><style>{css}</style><Video2/></>;
const V3:React.FC=()=><><style>{css}</style><Video3/></>;
const E:React.FC=()=><><style>{css}</style><Estilos/></>;
export const RemotionRoot:React.FC=()=><><Composition id="Video2" component={V} durationInFrames={V2_FRAMES} fps={30} width={1080} height={1920}/>
<Composition id="Video3" component={V3} durationInFrames={V3_FRAMES} fps={30} width={1080} height={1920}/>
<Composition id="Estilos" component={E} durationInFrames={ESTILOS_FRAMES} fps={30} width={1080} height={1920}/></>;

