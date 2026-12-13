import React from 'react';
import {AbsoluteFill,Audio,OffthreadVideo,Sequence,staticFile,useCurrentFrame,interpolate,Img,Easing} from 'remotion';
import {C,FPS} from './brand';
import {FONT,sp,clamp} from './prims';
import rawWords from './words2.json';
import {SQ,SHand,SWho,S83,SSci,SEeg,SWow,STl,SPrep,SFree,SBorn,SPar,SRaise,SInfl,SPie} from './scenes2';
export const G=2.0,TP=7.15;export const DUR=40.0+G;
const words=rawWords.map(w=>({w:w.w,s:w.s>=TP?w.s+G:w.s,e:w.s>=TP?w.e+G:Math.min(w.e,TP)}));export const END=0;export const V2_FRAMES=Math.round(DUR*FPS)+END;
const norm=(s:string)=>s.toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g,'').replace(/[^a-z0-9]/g,'');
const when=(w:string,after=0,nth=1)=>{let c=0;for(const x of words){if(x.s>=after&&norm(x.w)===norm(w)){c++;if(c===nth)return x.s;}}throw new Error('no '+w);};
const SC:[number,React.FC][]=[[0,SQ],[when('hagamos'),SHand],[when('pregunto'),SWho],[when('En'),S83],[when('neurocientifico'),SSci],[when('experimento'),SEeg],[when('sorprendente'),SWow],[when('Antes',10),STl],[when('su',20),SPrep],[when('Esto'),SFree],[when('No',27),SBorn],[when('quienes'),SPar],[when('ni',30),SRaise],[when('todo'),SInfl],[when('Entonces'),SPie]];
const FACE:[number,number][]=[[0,TP-.05],[TP+G+.05,when('moverla')+.55],[when('Entonces')-.1,DUR+2]];
const CROP=490; // recorte vertical del video original (encuadre)
const faceAt=(t:number)=>Math.max(0,...FACE.map(([a,b])=>clamp((t-a)/.3)*(1-clamp((t-b+.3)/.3))));
const ease=(x:number)=>x*x*(3-2*x);
const Bg:React.FC=()=>{const f=useCurrentFrame();return <AbsoluteFill style={{background:'#fff'}}>
  <svg viewBox="0 0 1080 1920" width="1080" height="1920" style={{position:'absolute'}}>
    <defs><pattern id="dots" width="54" height="54" patternUnits="userSpaceOnUse"><circle cx="4" cy="4" r="3.2" fill="#0F69F7" opacity=".13"/></pattern></defs>
    <rect width="1080" height="1920" fill="url(#dots)"/>
    <circle cx={1010+Math.sin(f/50)*10} cy={120} r={300} fill={C.deco} opacity={.16}/><circle cx={40} cy={1000+Math.cos(f/60)*14} r={240} fill={C.blue} opacity={.08}/>
  </svg></AbsoluteFill>;};
const Subs:React.FC<{y:number;dark:boolean}>=({y,dark})=>{const f=useCurrentFrame();const t=f/FPS;
  // chunks de 3 palabras / 18 caracteres
  const ch:typeof words[]=[];let cur:typeof words=[];for(const w of words){if(cur.length&&(cur[cur.length-1].s<TP&&w.s>=TP||cur.length>=3||cur.map(x=>x.w).join(' ').length+w.w.length>18)){ch.push(cur);cur=[];}cur.push(w);}if(cur.length)ch.push(cur);
  let c=null as any;for(const k of ch){if(k[0].s-.05<=t&&t<k[k.length-1].e+.3)c=k;}if(!c)return null;
  return <div style={{position:'absolute',left:0,right:0,top:y,display:'flex',justifyContent:'center',gap:16,fontFamily:FONT,fontWeight:700,fontSize:58,letterSpacing:-.5}}>
    {c.map((w:any,i:number)=>{const on=w.s<=t&&t<w.e+.08;return <span key={i} style={{color:dark?(on?C.mint:'#fff'):(on?C.blue:C.navy),WebkitTextStroke:dark?'10px #06204f':'10px #fff',paintOrder:'stroke fill'}}>{w.w}</span>;})}</div>;};
export const Video2:React.FC=()=>{const f=useCurrentFrame();const t=f/FPS;const p=ease(faceAt(t));
  const idx=SC.reduce((a,[s],i)=>t>=s?i:a,0);
  const scale=1-.07*p,ty=-425*p+0;
  const inEnd=f>=Math.round(DUR*FPS);const endA=sp(f,Math.round(DUR*FPS)+6,12,100);
  return <AbsoluteFill style={{background:'#fff'}}>
    <Bg/>
    <Sequence from={0} durationInFrames={Math.round(TP*FPS)} layout="none"><Audio src={staticFile('cut2b.mp4')} volume={1.22}/></Sequence><Sequence from={Math.round((TP+G)*FPS)} layout="none"><Audio src={staticFile('cut2b.mp4')} startFrom={Math.round(TP*FPS)} volume={1.22}/></Sequence>
    {/* escenas */}
    <div style={{position:'absolute',left:0,top:0,width:1080,height:1920,transform:`translate(${-64.8+(37.8+64.8)*p}px,${-175.2+(-391.4+175.2)*p}px) scale(${1.12-.19*p})`,transformOrigin:'0 0',opacity:inEnd?0:1}}>
      {SC.map(([s,Comp],i)=>{const a=Math.round(s*FPS),b=i<SC.length-1?Math.round(SC[i+1][0]*FPS)+8:Math.round(DUR*FPS)+2;
        return <Sequence key={i} from={a} durationInFrames={b-a} layout="none"><SceneWrap last={i===SC.length-1}><Comp/></SceneWrap><Audio src={staticFile('pop.wav')} volume={.5}/></Sequence>;})}
    </div>
    {/* cámara */}
    {p>0.001&&<div style={{position:'absolute',left:0,top:880+(1-p)*1040,width:1080,height:1040,overflow:'hidden',borderTop:`10px solid ${C.mint}`,boxShadow:'0 -20px 40px rgba(11,42,107,.2)'}}>
      <Sequence from={0} durationInFrames={Math.round(TP*FPS)} layout="none"><OffthreadVideo src={staticFile('cut2b.mp4')} muted style={{position:'absolute',left:0,top:-CROP,width:1080,height:1920}}/></Sequence><Sequence from={Math.round((TP+G)*FPS)} layout="none"><OffthreadVideo src={staticFile('cut2b.mp4')} startFrom={Math.round(TP*FPS)} muted style={{position:'absolute',left:0,top:-CROP,width:1080,height:1920}}/></Sequence></div>}
    {!inEnd&&<Subs y={lerpY(p)} dark={p>.5}/>}
  </AbsoluteFill>;};
const lerpY=(p:number)=>1400+(930-1400)*p;
const SceneWrap:React.FC<{children:React.ReactNode;last?:boolean}>=({children})=>{const f=useCurrentFrame();const a=sp(f,0,14,170);
  return <><div style={{position:'absolute',inset:0,opacity:clamp(f/5),transform:`translateX(${(1-a)*90}px)`}}>{children}</div>
    {f<12&&<div style={{position:'absolute',top:0,bottom:0,width:520,left:interpolate(f,[0,12],[-600,1200]),background:`linear-gradient(100deg,transparent,${C.mint}cc,transparent)`,transform:'skewX(-14deg)',pointerEvents:'none'}}/>}</>;};
