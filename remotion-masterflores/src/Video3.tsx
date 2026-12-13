import React from 'react';
import {AbsoluteFill,Audio,OffthreadVideo,Sequence,staticFile,useCurrentFrame,interpolate} from 'remotion';
import {C,FPS} from './brand';
import {FONT,clamp} from './prims';
import words from './words3.json';
import {KTipo,KEnredo,KTarjetas,KRed,KOjo,KDona} from './scenes3';
export const DUR3=42.7;export const V3_FRAMES=Math.round(DUR3*FPS);
const norm=(s:string)=>s.toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g,'').replace(/[^a-z0-9]/g,'');
const when=(w:string,after=0,nth=1)=>{let c=0;for(const x of words){if(x.s>=after&&norm(x.w)===norm(w)){c++;if(c===nth)return x.s;}}throw new Error('no '+w);};
const rel=(s:number,t0:number)=>s-t0;
const S0=0,S1=when('aunque'),S2=when('pensemos'),S3=when('incluso'),S4=when('curioso'),S5=when('Entonces');
const SC:[number,React.ReactNode][]=[
 [S0,<KTipo times={[0,when('hacemos'),when('con'),when('hicieron'),when('de',2.3)]}/>],
 [S1,<KEnredo/>],
 [S2,<KTarjetas times={[when('hablar')-S2,when('expresar')-S2,when('reaccionar')-S2,when('molestamos')-S2,when('decisiones')-S2]}/>],
 [S3,<KRed t={{entorno:when('entorno')-S3,padres:when('padres')-S3,amigos:when('amigos')-S3,gente:when('personas')-S3,apr:when('aprendiendo')-S3,pers:when('personalidad')-S3}}/>],
 [S4,<KOjo/>],
 [S5,<KDona/>]];
const HIDE_SUBS:[number,number][]=[[0,S1],[S2,S3],[when('padres'),when('relacionamos')]];
const FACE:[number,number][]=[[0,when('crecimos')+.75],[when('y',26)-.05,when('sin')+.05],[S5-.2,DUR3+2]];
const CROP=490;
const faceAt=(t:number)=>Math.max(0,...FACE.map(([a,b])=>clamp((t-a)/.3)*(1-clamp((t-b+.3)/.3))));
const ease=(x:number)=>x*x*(3-2*x);
const Bg:React.FC=()=>{const f=useCurrentFrame();return <AbsoluteFill style={{background:'radial-gradient(circle at 75% 15%,#1F7BFF,#0C41CB 42%,#05398C)'}}>
  <svg viewBox="0 0 1080 1920" width="1080" height="1920" style={{position:'absolute'}}>
    {Array.from({length:30}).map((_,i)=><circle key={i} cx={(i*257)%1080} cy={1920-((i*211+f*(2+i%5))%1920)} r={3+i%4*2} fill="#fff" opacity={.18}/>)}
    <circle cx={60} cy={1500+Math.sin(f/50)*20} r={300} fill={C.deco} opacity={.12}/></svg></AbsoluteFill>;};
const Subs:React.FC<{y:number}>=({y})=>{const f=useCurrentFrame();const t=f/FPS;
  if(HIDE_SUBS.some(([a,b])=>t>=a-.05&&t<b))return null;
  const ch:typeof words[]=[];let cur:typeof words=[];for(const w of words){if(cur.length&&(cur.length>=3||cur.map(x=>x.w).join(' ').length+w.w.length>18)){ch.push(cur);cur=[];}cur.push(w);}if(cur.length)ch.push(cur);
  let c=null as any;for(const k of ch){if(k[0].s-.05<=t&&t<k[k.length-1].e+.3)c=k;}if(!c)return null;
  return <div style={{position:'absolute',left:0,right:0,top:y,display:'flex',justifyContent:'center',gap:16,fontFamily:FONT,fontWeight:700,fontSize:58,letterSpacing:-.5}}>
    {c.map((w:any,i:number)=>{const on=w.s<=t&&t<w.e+.08;return <span key={i} style={{color:on?C.mint:'#fff',WebkitTextStroke:'10px #06204f',paintOrder:'stroke fill'}}>{w.w}</span>;})}</div>;};
const SceneWrap:React.FC<{children:React.ReactNode}>=({children})=>{const f=useCurrentFrame();
  return <><div style={{position:'absolute',inset:0,opacity:clamp(f/5),transform:`scale(${.94+.06*clamp(f/8)})`,transformOrigin:'540px 960px'}}>{children}</div>
    {f<12&&<div style={{position:'absolute',top:0,bottom:0,width:520,left:interpolate(f,[0,12],[-600,1200]),background:`linear-gradient(100deg,transparent,${C.mint}aa,transparent)`,transform:'skewX(-14deg)',pointerEvents:'none'}}/>}</>;};
export const Video3:React.FC=()=>{const f=useCurrentFrame();const t=f/FPS;const p=ease(faceAt(t));
  return <AbsoluteFill>
    <Bg/><Audio src={staticFile('cut3.mp4')} volume={1.22}/>
    <div style={{position:'absolute',left:0,top:0,width:1080,height:1920,transform:`translate(${-64.8+(37.8+64.8)*p}px,${-175.2+(-391.4+175.2)*p}px) scale(${1.12-.19*p})`,transformOrigin:'0 0'}}>
      {SC.map(([s,node],i)=>{const a=Math.round(s*FPS),b=i<SC.length-1?Math.round(SC[i+1][0]*FPS)+8:V3_FRAMES;
        return <Sequence key={i} from={a} durationInFrames={b-a} layout="none"><SceneWrap>{node}</SceneWrap><Audio src={staticFile('pop.wav')} volume={.5}/></Sequence>;})}
    </div>
    {p>0.001&&<div style={{position:'absolute',left:0,top:880+(1-p)*1040,width:1080,height:1040,overflow:'hidden',borderTop:`10px solid ${C.mint}`,boxShadow:'0 -20px 40px rgba(0,10,60,.3)'}}>
      <OffthreadVideo src={staticFile('cut3.mp4')} muted style={{position:'absolute',left:0,top:-CROP,width:1080,height:1920}}/></div>}
    <Subs y={1400+(790-1400)*p}/>
  </AbsoluteFill>;};
