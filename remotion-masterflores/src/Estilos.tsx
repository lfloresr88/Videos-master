import React from 'react';
import {AbsoluteFill,Sequence,useCurrentFrame,interpolate,Easing} from 'remotion';
import {evolvePath} from '@remotion/paths';
import {C} from './brand';
import {FONT,sp,clamp} from './prims';
const L=105; // 3.5 s por estilo
const Tag:React.FC<{n:number;name:string;dark?:boolean}>=({n,name,dark})=><div style={{position:'absolute',left:50,top:70,fontFamily:FONT,fontWeight:800,fontSize:34,color:dark?'#fff':C.navy,background:dark?'rgba(255,255,255,.16)':C.mint,padding:'10px 26px',borderRadius:30}}>ESTILO {n} · {name}</div>;

// 1. Tipografía cinética
const K1:React.FC=()=>{const f=useCurrentFrame();const W=['SOMOS','LO QUE','HACEMOS','CON LO QUE','HICIERON','DE NOSOTROS'];const hi=[2,4];
  return <AbsoluteFill style={{background:`linear-gradient(170deg,${C.blue},#05398C)`}}>
    <svg width="1080" height="1920" style={{position:'absolute'}}>{Array.from({length:18}).map((_,i)=><circle key={i} cx={(i*173)%1080} cy={(i*331+f*(2+i%4))%1920} r={4+i%5*2} fill="#fff" opacity={.16}/>)}</svg>
    <Tag n={1} name="Tipografía cinética" dark/>
    {W.map((w,i)=>{const a=sp(f,i*12,9,200);const out=i<W.length-1?clamp((f-(i+1)*12-8)/10):0;const y=250+i*235;
      return <div key={i} style={{position:'absolute',left:0,right:0,top:y,textAlign:'center',fontFamily:FONT,fontWeight:800,fontSize:i===5?118:150,color:hi.includes(i)?C.mint:'#fff',opacity:clamp(a*1.5),transform:`scale(${.4+.6*a}) translateX(${(1-a)*(i%2?300:-300)}px)`,filter:`blur(${(1-a)*14}px)`,letterSpacing:-3,textShadow:'0 10px 40px rgba(0,0,0,.25)'}}>{w}</div>;})}
  </AbsoluteFill>;};
// 2. Pizarra / boceto a mano
const K2:React.FC=()=>{const f=useCurrentFrame();
  const pth=[ 'M 540 560 m -90 0 a 90 90 0 1 0 180 0 a 90 90 0 1 0 -180 0','M 540 650 L 540 900','M 540 720 L 440 820','M 540 720 L 640 820','M 540 900 L 470 1060','M 540 900 L 610 1060'];
  const arrows=[['M 200 520 Q 330 540 420 580','PADRES',150,480],['M 880 520 Q 750 540 660 580','AMIGOS',880,480],['M 200 1000 Q 330 960 430 920','ENTORNO',170,1060],['M 880 1000 Q 750 960 650 920','ÉPOCA',890,1060]] as const;
  return <AbsoluteFill style={{background:'#FBF8F0'}}><svg width="1080" height="1920" style={{position:'absolute'}}>
    {Array.from({length:30}).map((_,i)=><line key={i} x1={0} x2={1080} y1={i*64+30} y2={i*64+30} stroke="#CFE0F5" strokeWidth={2}/>)}
    {pth.map((d,i)=>{const e=evolvePath(clamp((f-i*8)/20),d);return <path key={i} d={d} fill={i===0?'#fff':'none'} stroke={C.navy} strokeWidth={14} strokeLinecap="round" strokeDasharray={e.strokeDasharray} strokeDashoffset={e.strokeDashoffset}/>;})}
    <path d="M 515 555 q 10 14 25 14 M 560 555 l 0 0" stroke={C.navy} strokeWidth={10} fill="none" strokeLinecap="round" opacity={clamp((f-30)/6)}/>
    {arrows.map(([d,l,x,y],i)=>{const e=evolvePath(clamp((f-30-i*10)/18),d);return <g key={i}><path d={d} fill="none" stroke={C.blue} strokeWidth={9} strokeLinecap="round" strokeDasharray={e.strokeDasharray} strokeDashoffset={e.strokeDashoffset}/><text x={x} y={y} textAnchor="middle" fontFamily={FONT} fontWeight={800} fontSize={44} fill={C.blue} opacity={clamp((f-34-i*10)/8)}>{l}</text></g>;})}
    <text x={540} y={1300} textAnchor="middle" fontFamily={FONT} fontWeight={800} fontSize={88} fill={C.navy} opacity={clamp((f-70)/10)}>¿QUÉ HAGO <tspan fill={C.blue}>YO</tspan>?</text>
    <rect x={250} y={1330} width={580*clamp((f-78)/14)} height={22} rx={11} fill={C.mint}/>
  </svg><Tag n={2} name="Boceto a mano"/></AbsoluteFill>;};
// 3. Red de influencias
const K3:React.FC=()=>{const f=useCurrentFrame();const nodes=[['PADRES',-330,-330],['AMIGOS',330,-340],['CULTURA',-350,330],['ESCUELA',340,350],['ÉPOCA',0,-560],['EXPERIENCIAS',0,570]];const cx=540,cy=960;
  return <AbsoluteFill style={{background:'#fff'}}><svg width="1080" height="1920" style={{position:'absolute'}}>
    {nodes.map(([l,dx,dy],i)=>{const p=clamp((f-8-i*7)/18);const pulse=((f/30+i*.3)%1);return <g key={i}>
      <line x1={cx} y1={cy} x2={cx+dx*p} y2={cy+dy*p} stroke={C.blue} strokeWidth={6} opacity={.55}/>
      {p>=1&&<circle cx={cx+(dx)*(1-pulse)} cy={cy+(dy)*(1-pulse)} r={11} fill={C.mint}/>}
      <g transform={`translate(${cx+dx} ${cy+dy}) scale(${sp(f,12+i*7)})`}><rect x={-125} y={-42} width={250} height={84} rx={42} fill="#fff" stroke={C.blue} strokeWidth={6}/><text textAnchor="middle" y={14} fontFamily={FONT} fontWeight={800} fontSize={36} fill={C.navy}>{l}</text></g></g>;})}
    <g transform={`translate(${cx} ${cy}) scale(${sp(f,0)*(1+.04*Math.sin(f/6))})`}><circle r={150} fill={C.mint} stroke={C.navy} strokeWidth={9}/><text textAnchor="middle" y={34} fontFamily={FONT} fontWeight={800} fontSize={100} fill={C.navy}>YO</text></g>
  </svg><Tag n={3} name="Red / mapa de ideas"/></AbsoluteFill>;};
// 4. Tarjetas de vidrio sobre azul profundo
const K4:React.FC=()=>{const f=useCurrentFrame();const cards=[['Lo que hicieron','de nosotros',C.mint],['Lo que hacemos','con eso',C.yellow]];
  return <AbsoluteFill style={{background:`radial-gradient(circle at 70% 20%,#1F7BFF,#0C41CB 45%,#05398C)`}}>
    <svg width="1080" height="1920" style={{position:'absolute'}}>{Array.from({length:26}).map((_,i)=><circle key={i} cx={(i*257)%1080} cy={1920-((i*211+f*(3+i%5))%1920)} r={3+i%4*2} fill="#fff" opacity={.25}/>)}</svg>
    <Tag n={4} name="Vidrio + partículas" dark/>
    {cards.map(([a,b,c],i)=>{const s=sp(f,i*22,13,110);return <div key={i} style={{position:'absolute',left:90,right:90,top:420+i*520,height:420,borderRadius:56,background:'rgba(255,255,255,.14)',border:'3px solid rgba(255,255,255,.45)',backdropFilter:'blur(10px)',boxShadow:'0 40px 90px rgba(0,10,60,.45)',transform:`translateY(${(1-s)*500}px) rotate(${(1-s)*(i?6:-6)}deg) scale(${.9+.1*s})`,opacity:clamp(s*2),fontFamily:FONT,padding:'70px 70px'}}>
      <div style={{fontWeight:600,fontSize:58,color:'#fff'}}>{a}</div><div style={{fontWeight:800,fontSize:96,color:c as string,lineHeight:1.1}}>{b}</div></div>;})}
    <div style={{position:'absolute',left:540,top:960,transform:`translate(-50%,-50%) scale(${sp(f,50,8,160)})`,background:C.mint,color:C.navy,fontFamily:FONT,fontWeight:800,fontSize:80,borderRadius:70,width:140,height:140,display:'flex',alignItems:'center',justifyContent:'center',boxShadow:'0 20px 50px rgba(0,0,0,.3)'}}>→</div>
  </AbsoluteFill>;};
// 5. Tarjeta 3D que gira
const K5:React.FC=()=>{const f=useCurrentFrame();const rot=interpolate(f,[10,50],[0,180],{extrapolateLeft:'clamp',extrapolateRight:'clamp',easing:Easing.inOut(Easing.cubic)});
  const face=(txt:string,sub:string,bg:string,col:string,back?:boolean)=><div style={{position:'absolute',inset:0,borderRadius:60,background:bg,backfaceVisibility:'hidden',transform:back?'rotateY(180deg)':'none',display:'flex',flexDirection:'column',justifyContent:'center',alignItems:'center',fontFamily:FONT,textAlign:'center',boxShadow:'0 40px 80px rgba(11,42,107,.35)',padding:50}}><div style={{fontWeight:600,fontSize:50,color:col,opacity:.8}}>{sub}</div><div style={{fontWeight:800,fontSize:104,color:col,lineHeight:1.05}}>{txt}</div></div>;
  return <AbsoluteFill style={{background:'linear-gradient(180deg,#EAF2FF,#fff)',perspective:1600}}>
    <div style={{position:'absolute',left:140,top:520,width:800,height:880,transformStyle:'preserve-3d',transform:`rotateY(${rot}deg) rotateX(${Math.sin(f/18)*4}deg)`}}>{face('LO QUE HICIERON DE MÍ','el pasado',C.navy,'#fff')}{face('LO QUE HAGO CON ESO','el presente',C.mint,C.navy,true)}</div>
    <div style={{position:'absolute',left:140,top:1450,width:800,height:36,borderRadius:'50%',background:'rgba(11,42,107,.18)',filter:'blur(20px)'}}/>
    <Tag n={5} name="Tarjeta 3D que gira"/></AbsoluteFill>;};
// 6. Infografía con cifras
const K6:React.FC=()=>{const f=useCurrentFrame();const p=clamp(f/45);const r=300,cx=540,cy=820,circ=2*Math.PI*r;
  return <AbsoluteFill style={{background:'#fff'}}><svg width="1080" height="1920" style={{position:'absolute'}}>
    <circle cx={cx} cy={cy} r={r} fill="none" stroke={C.pale2} strokeWidth={70}/>
    <circle cx={cx} cy={cy} r={r} fill="none" stroke={C.mint} strokeWidth={70} strokeLinecap="round" strokeDasharray={`${circ*.62*p} ${circ}`} transform={`rotate(-90 ${cx} ${cy})`}/>
    <circle cx={cx} cy={cy} r={r} fill="none" stroke={C.blue} strokeWidth={70} strokeLinecap="round" strokeDasharray={`${circ*.34*p} ${circ}`} transform={`rotate(${-90+360*.66*p} ${cx} ${cy})`}/>
    <text x={cx} y={cy+40} textAnchor="middle" fontFamily={FONT} fontWeight={800} fontSize={150} fill={C.navy}>{Math.round(62*p)}%</text>
    <text x={cx} y={cy+120} textAnchor="middle" fontFamily={FONT} fontWeight={600} fontSize={42} fill={C.gray}>lo que decidimos</text>
    {[['Entorno',C.blue,'34%'],['Decisión',C.mint,'62%']].map(([l,c,v],i)=><g key={i} transform={`translate(${80+i*500} 1330) scale(${sp(f,40+i*8)})`}><rect width={420} height={150} rx={40} fill="#fff" stroke={c as string} strokeWidth={8}/><text x={210} y={62} textAnchor="middle" fontFamily={FONT} fontWeight={600} fontSize={38} fill={C.gray}>{l}</text><text x={210} y={120} textAnchor="middle" fontFamily={FONT} fontWeight={800} fontSize={64} fill={C.navy}>{v}</text></g>)}
  </svg><Tag n={6} name="Infografía con cifras"/></AbsoluteFill>;};
export const ESTILOS_FRAMES=L*6;
export const Estilos:React.FC=()=><AbsoluteFill>{[K1,K2,K3,K4,K5,K6].map((K,i)=><Sequence key={i} from={i*L} durationInFrames={L}><K/></Sequence>)}</AbsoluteFill>;
