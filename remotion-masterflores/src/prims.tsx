import React from 'react';
import {spring,useCurrentFrame,interpolate,Easing} from 'remotion';
import {C,FPS} from './brand';
export const FONT='Poppins, sans-serif';
export const useSp=(delay=0,damping=11,stiffness=140)=>{const f=useCurrentFrame();return spring({frame:f-delay,fps:FPS,config:{damping,stiffness,mass:.8}});};
export const sp=(f:number,delay=0,damping=11,stiffness=140)=>spring({frame:f-delay,fps:FPS,config:{damping,stiffness,mass:.8}});
export const clamp=(v:number,a=0,b=1)=>Math.max(a,Math.min(b,v));
/** Título palabra por palabra con resorte. */
export const Title:React.FC<{text:string;y?:number;size?:number;color?:string;hi?:string[];sub?:string}>=({text,y=330,size=96,color=C.navy,hi=[],sub})=>{
  const f=useCurrentFrame();const ws=text.split(' ');
  return <div style={{position:'absolute',left:60,right:60,top:y,textAlign:'center',fontFamily:FONT,fontWeight:800,fontSize:size,lineHeight:1.08,color,letterSpacing:-1}}>
    {ws.map((w,i)=>{const a=sp(f,i*3);return <span key={i} style={{display:'inline-block',marginRight:size*.28,opacity:clamp(a*1.4),transform:`translateY(${(1-a)*50}px) scale(${.7+.3*a})`,color:hi.includes(w)?C.blue:color}}>{w}</span>;})}
    {sub&&<div style={{fontWeight:500,fontSize:size*.38,color:C.gray,marginTop:18,opacity:clamp(sp(f,ws.length*3+4)*1.4)}}>{sub}</div>}
  </div>;
};
export const Chip:React.FC<{x:number;y:number;text:string;delay?:number;fill?:string;color?:string;size?:number;rot?:number}>=({x,y,text,delay=0,fill=C.mint,color=C.navy,size=44,rot=0})=>{
  const f=useCurrentFrame();const a=sp(f,delay,9,160);
  return <div style={{position:'absolute',left:x,top:y,transform:`translate(-50%,-50%) scale(${a}) rotate(${rot}deg)`,background:fill,color,fontFamily:FONT,fontWeight:800,fontSize:size,padding:`${size*.32}px ${size*.7}px`,borderRadius:999,whiteSpace:'nowrap',boxShadow:'0 14px 30px rgba(11,42,107,.18)'}}>{text}</div>;
};
/** Personaje Master flores (blob). */
export const Blob:React.FC<{x:number;y:number;s?:number;mood?:'happy'|'wow'|'neutral'|'sad'|'think';arm?:number;coat?:boolean;glasses?:boolean;color?:string;look?:number;bob?:number;flip?:boolean}>=({x,y,s=1,mood='happy',arm,coat,glasses,color=C.mint,look=0,bob=0,flip})=>{
  const e=7,lx=look*7;
  return <g transform={`translate(${x},${y+bob}) scale(${(flip?-1:1)*s},${s})`}>
    <ellipse cx={0} cy={118} rx={62} ry={12} fill="rgba(11,42,107,.12)"/>
    <rect x={-34} y={70} width={26} height={48} rx={10} fill={C.navy}/><rect x={8} y={70} width={26} height={48} rx={10} fill={C.navy}/>
    {arm!==undefined&&<><line x1={-48} y1={-6} x2={-92} y2={-6-arm*70} stroke={color} strokeWidth={20} strokeLinecap="round"/><line x1={48} y1={-6} x2={92} y2={-6-arm*70} stroke={color} strokeWidth={20} strokeLinecap="round"/></>}
    <rect x={-52} y={-50} width={104} height={130} rx={44} fill={coat?'#FFFFFF':color} stroke={C.navy} strokeWidth={6}/>
    {coat&&<rect x={-12} y={-50} width={24} height={130} fill={color} stroke={C.navy} strokeWidth={4}/>}
    <circle cx={0} cy={-100} r={64} fill={C.pale} stroke={C.navy} strokeWidth={6}/>
    <circle cx={-24+lx} cy={-106} r={e} fill={C.ink}/><circle cx={24+lx} cy={-106} r={e} fill={C.ink}/>
    {glasses&&<><circle cx={-24+lx} cy={-106} r={21} fill="none" stroke={C.ink} strokeWidth={5}/><circle cx={24+lx} cy={-106} r={21} fill="none" stroke={C.ink} strokeWidth={5}/><line x1={-3+lx} y1={-106} x2={3+lx} y2={-106} stroke={C.ink} strokeWidth={5}/></>}
    {mood==='happy'&&<path d="M-18 -78 Q0 -60 18 -78" stroke={C.ink} strokeWidth={5} fill="none" strokeLinecap="round"/>}
    {mood==='wow'&&<ellipse cx={0} cy={-72} rx={10} ry={13} fill={C.ink}/>}
    {mood==='neutral'&&<line x1={-14} y1={-72} x2={14} y2={-72} stroke={C.ink} strokeWidth={5} strokeLinecap="round"/>}
    {mood==='sad'&&<path d="M-18 -66 Q0 -84 18 -66" stroke={C.ink} strokeWidth={5} fill="none" strokeLinecap="round"/>}
    {mood==='think'&&<path d="M-14 -72 Q4 -80 16 -70" stroke={C.ink} strokeWidth={5} fill="none" strokeLinecap="round"/>}
  </g>;
};
/** Cerebro en dos hemisferios con red neuronal viva. */
export const Brain:React.FC<{x:number;y:number;s?:number;glow?:number;color?:string;frame:number}>=({x,y,s=1,glow=1,color=C.blue,frame})=>{
  const nodes=[[-90,-40],[-50,-95],[0,-60],[50,-100],[95,-45],[-100,20],[-45,10],[10,15],[60,25],[100,30],[-60,75],[0,80],[55,78]];
  const edges=[[0,1],[1,2],[2,3],[3,4],[0,5],[5,6],[1,6],[2,7],[6,7],[7,8],[3,8],[4,9],[8,9],[6,10],[7,11],[8,12],[10,11],[11,12],[2,6],[7,3]];
  return <g transform={`translate(${x},${y}) scale(${s})`}>
    <path d="M-12 -118 C-70 -150 -150 -110 -152 -40 C-175 -10 -160 50 -120 70 C-110 118 -50 130 -12 112 Z" fill={C.pale} stroke={color} strokeWidth={7} strokeLinejoin="round"/>
    <path d="M12 -118 C70 -150 150 -110 152 -40 C175 -10 160 50 120 70 C110 118 50 130 12 112 Z" fill={C.pale2} stroke={color} strokeWidth={7} strokeLinejoin="round"/>
    <line x1={0} y1={-114} x2={0} y2={112} stroke={color} strokeWidth={4} opacity={.5}/>
    {edges.map(([a,b],i)=>{const p=(Math.sin(frame/9-i*.7)+1)/2;return <line key={i} x1={nodes[a][0]} y1={nodes[a][1]} x2={nodes[b][0]} y2={nodes[b][1]} stroke={C.green} strokeWidth={3+3*p*glow} opacity={.35+.65*p*glow}/>;})}
    {nodes.map(([nx,ny],i)=>{const p=(Math.sin(frame/7+i*1.3)+1)/2;return <circle key={i} cx={nx} cy={ny} r={6+5*p*glow} fill={C.mint} stroke={C.green} strokeWidth={2.5}/>;})}
  </g>;
};
export const Ring:React.FC<{x:number;y:number;r:number;frame:number;color?:string;n?:number}>=({x,y,r,frame,color=C.mint,n=3})=>
  <g>{Array.from({length:n}).map((_,i)=>{const p=((frame/40)+i/n)%1;return <circle key={i} cx={x} cy={y} r={r*(.6+p*1.1)} fill="none" stroke={color} strokeWidth={8*(1-p)+1} opacity={1-p}/>;})}</g>;
