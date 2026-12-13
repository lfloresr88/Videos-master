import React from 'react';
import {useCurrentFrame,interpolate,Easing} from 'remotion';
import {evolvePath} from '@remotion/paths';
import {C} from './brand';
import {sp,clamp,FONT} from './prims';
const Svg:React.FC<{children:React.ReactNode}>=({children})=><svg viewBox="0 0 1080 1920" width="1080" height="1920" style={{position:'absolute',left:0,top:0}}>{children}</svg>;
const glass:React.CSSProperties={background:'rgba(255,255,255,.14)',border:'3px solid rgba(255,255,255,.42)',backdropFilter:'blur(8px)',boxShadow:'0 30px 70px rgba(0,10,60,.4)'};
const T:React.FC<{x:number;y:number;t:string;size?:number;color?:string;w?:number}>=({x,y,t,size=40,color='#fff',w=800})=><text x={x} y={y} textAnchor="middle" fontFamily={FONT} fontWeight={w} fontSize={size} fill={color}>{t}</text>;

/** 1 · Tipografía cinética sincronizada con la voz. times = segundos locales de cada línea */
export const KTipo:React.FC<{times:number[]}>=({times})=>{const f=useCurrentFrame();
  const L=[['SOMOS LO QUE',0],['HACEMOS',1],['CON LO QUE',0],['HICIERON',1],['DE NOSOTROS',0]] as const;
  return <div style={{position:'absolute',inset:0}}>{L.map(([w,hi],i)=>{const a=sp(f-times[i]*30,0,9,200);return <div key={i} style={{position:'absolute',left:0,right:0,top:500+i*150,textAlign:'center',fontFamily:FONT,fontWeight:800,fontSize:hi?150:112,color:hi?C.mint:'#fff',opacity:clamp(a*1.6),transform:`scale(${.35+.65*a}) translateX(${(1-a)*(i%2?260:-260)}px)`,filter:`blur(${(1-a)*12}px)`,letterSpacing:-3,textShadow:'0 10px 40px rgba(0,0,0,.28)'}}>{w}</div>;})}</div>;};
/** 2 · Frase complicada: un garabato enredado que se va soltando */
export const KEnredo:React.FC=()=>{const f=useCurrentFrame();
  const knot=Array.from({length:90}).map((_,i)=>{const a=i/90*Math.PI*10;const r=40+i*3.2;return `${i?'L':'M'} ${540+Math.cos(a)*r*(1-clamp((f-45)/50)*.9)+ (i*clamp((f-45)/50)*7-300*clamp((f-45)/50))} ${960+Math.sin(a*1.3)*r*.8*(1-clamp((f-45)/50)*.95)}`;}).join(' ');
  const e=evolvePath(clamp(f/40),knot);
  return <div style={{position:'absolute',inset:0}}><Svg><path d={knot} fill="none" stroke={C.mint} strokeWidth={16} strokeLinecap="round" strokeLinejoin="round" strokeDasharray={e.strokeDasharray} strokeDashoffset={e.strokeDashoffset}/>
  <circle cx={540} cy={960} r={24+4*Math.sin(f/5)} fill="#fff" opacity={clamp(1-(f-45)/20)}/></Svg></div>;};
/** 3 · Tarjetas de vidrio con ícono (manera de hablar, cariño, reaccionar…) */
const Ico:React.FC<{k:string}>=({k})=>{
  const s={stroke:'#fff',strokeWidth:7,fill:'none',strokeLinecap:'round' as const,strokeLinejoin:'round' as const};
  if(k==='hablar')return <g {...s}><path d="M-34 -28 h68 a10 10 0 0 1 10 10 v34 a10 10 0 0 1 -10 10 h-34 l-22 20 v-20 h-12 a10 10 0 0 1 -10 -10 v-34 a10 10 0 0 1 10 -10z"/></g>;
  if(k==='cariño')return <path d="M0 34 C-56 -4 -44 -44 -20 -44 C-8 -44 0 -34 0 -28 C0 -34 8 -44 20 -44 C44 -44 56 -4 0 34Z" fill={C.red} stroke="#fff" strokeWidth={5}/>;
  if(k==='reaccionar')return <path d="M10 -48 L-26 6 H-2 L-10 48 L28 -8 H4Z" fill={C.yellow} stroke="#fff" strokeWidth={5} strokeLinejoin="round"/>;
  if(k==='molestia')return <g {...s}><circle r={42}/><path d="M-22 -14 L-6 -6 M22 -14 L6 -6 M-18 22 Q0 8 18 22"/></g>;
  return <g {...s}><path d="M0 44 V-6 M0 -6 L-34 -40 M0 -6 L34 -40"/></g>;};
export const KTarjetas:React.FC<{times:number[]}>=({times})=>{const f=useCurrentFrame();
  const it=[['hablar','HABLAR'],['cariño','EXPRESAR CARIÑO'],['reaccionar','REACCIONAR'],['molestia','ENOJARNOS'],['decidir','DECIDIR']];
  const th=clamp(1-(f-(times[0]*30-8))/8);
  return <div style={{position:'absolute',inset:0}}><svg viewBox="0 0 1080 1920" width="1080" height="1920" style={{position:'absolute',opacity:th}}><g transform={`translate(540 900) scale(${sp(f,0)})`}>{[[-150,150,18],[-100,100,28],[-40,50,40]].map(([x,y,r],i)=><circle key={i} cx={x} cy={y} r={r} fill="#fff" opacity={.9}/>)}<ellipse cx={90} cy={-60} rx={190} ry={140} fill="#fff"/><text x={90} y={-10} textAnchor="middle" fontFamily={FONT} fontWeight={800} fontSize={150} fill={C.blue}>?</text></g></svg>{it.map(([k,l],i)=>{const a=sp(f-times[i]*30,0,12,130);return <div key={i} style={{...glass,position:'absolute',left:110,right:110,top:500+i*165,height:135,borderRadius:48,display:'flex',alignItems:'center',gap:36,padding:'0 44px',opacity:clamp(a*2),transform:`translateX(${(1-a)*(i%2?420:-420)}px)`,fontFamily:FONT,fontWeight:800,fontSize:58,color:'#fff'}}>
    <svg width={110} height={110} viewBox="-60 -60 120 120"><Ico k={k}/></svg>{l}<div style={{marginLeft:'auto',width:26,height:26,borderRadius:13,background:C.mint,opacity:clamp((f-times[i]*30)/6)}}/></div>;})}</div>;};
/** 4 · Red de influencias: ENTORNO → PADRES / AMIGOS / GENTE alrededor de YO */
export const KRed:React.FC<{t:{entorno:number;padres:number;amigos:number;gente:number;apr:number;pers:number}}>=({t})=>{const f=useCurrentFrame();const cx=540,cy=960;
  const n=[['PADRES',-330,-320,t.padres],['AMIGOS',330,-340,t.amigos],['GENTE',-330,330,t.gente],['ESCUELA',330,350,t.gente+.6]] as const;
  const big=sp(f-t.pers*30,0,10,120);
  return <div style={{position:'absolute',inset:0}}><Svg>
    <circle cx={cx} cy={cy} r={470*sp(f-t.entorno*30,0,16,60)} fill="rgba(39,252,170,.10)" stroke="rgba(39,252,170,.55)" strokeWidth={5} strokeDasharray="6 22"/>
    {n.map(([l,dx,dy,s],i)=>{const p=clamp((f-s*30)/16);const pulse=((f/28+i*.27)%1);return <g key={i}><line x1={cx} y1={cy} x2={cx+dx*p} y2={cy+dy*p} stroke="#fff" strokeWidth={5} opacity={.6}/>{p>=1&&<circle cx={cx+dx*(1-pulse)} cy={cy+dy*(1-pulse)} r={11} fill={C.mint}/>}
      <g transform={`translate(${cx+dx} ${cy+dy}) scale(${sp(f-s*30,0,10,160)})`}><rect x={-130} y={-44} width={260} height={88} rx={44} fill="rgba(255,255,255,.18)" stroke="#fff" strokeWidth={5}/><T x={0} y={14} t={l} size={38}/></g></g>;})}
    {Array.from({length:7}).map((_,i)=>{const s0=(t.apr+i*.3)*30;const p=clamp((f-s0)/26);const a=i/7*Math.PI*2;const sx=cx+Math.cos(a)*520,sy=cy+Math.sin(a)*520;return p>0&&p<1?<rect key={i} x={sx+(cx-sx)*p-22} y={sy+(cy-sy)*p-22} width={44} height={44} rx={10} fill={[C.mint,C.yellow,'#fff',C.blue][i%4]} transform={`rotate(${p*220} ${sx+(cx-sx)*p} ${sy+(cy-sy)*p})`}/>:null;})}
    <g transform={`translate(${cx} ${cy}) scale(${(sp(f,0)*(1+.05*Math.sin(f/6)))*(1+.28*big)})`}><circle r={130} fill={C.mint} stroke="#fff" strokeWidth={9}/><T x={0} y={34} t="YO" size={92} color={C.navy}/></g>
  </Svg></div>;};
/** 5 · Sin darnos cuenta: ojo que se cierra con piezas cayendo */
export const KOjo:React.FC=()=>{const f=useCurrentFrame();const lid=clamp((f-108)/16);
  return <div style={{position:'absolute',inset:0}}><Svg>
    <g transform="translate(540 900)"><path d={`M-300 0 Q0 ${-260*(1-lid)} 300 0 Q0 ${260*(1-lid)} -300 0Z`} fill="#fff" stroke={C.mint} strokeWidth={10}/>
      {lid<.9&&<circle cx={Math.sin(f/14)*50} r={110*(1-lid)} fill={C.blue} stroke={C.navy} strokeWidth={8}/>}
      <path d={`M-300 0 Q0 ${260*lid-10} 300 0`} fill="none" stroke={C.mint} strokeWidth={12} strokeLinecap="round" opacity={lid}/></g>
    {Array.from({length:8}).map((_,i)=>{const p=((f+i*9)/70)%1;return <rect key={i} x={170+i*100+Math.sin(i)*30} y={1120+p*420} width={38} height={38} rx={9} fill={[C.mint,C.yellow,'#fff',C.blue][i%4]} opacity={lid>.8?1-p:0} transform={`rotate(${p*200} ${190+i*100} ${1140+p*420})`}/>;})}
    <g opacity={clamp((f-120)/10)}><T x={820} y={620} t="z" size={110} color={C.mint}/><T x={880} y={540} t="z" size={80} color="#fff"/></g></Svg></div>;};
/** 6 · Dona de preguntas: ¿cuánto entorno? ¿cuánto personalidad? */
export const KDona:React.FC=()=>{const f=useCurrentFrame();const r=250,cx=540,cy=900,circ=2*Math.PI*r;const p=clamp(f/45);const sw=Math.sin(f/12)*.04;
  return <div style={{position:'absolute',inset:0}}><Svg>
    <circle cx={cx} cy={cy} r={r} fill="none" stroke="rgba(255,255,255,.2)" strokeWidth={80}/>
    <circle cx={cx} cy={cy} r={r} fill="none" stroke={C.mint} strokeWidth={80} strokeLinecap="round" strokeDasharray={`${circ*(.5+sw)*p} ${circ}`} transform={`rotate(-90 ${cx} ${cy})`}/>
    <circle cx={cx} cy={cy} r={r} fill="none" stroke={C.yellow} strokeWidth={80} strokeLinecap="round" strokeDasharray={`${circ*(.46-sw)*p} ${circ}`} transform={`rotate(${-90+360*(.52+sw)*p} ${cx} ${cy})`}/>
    <g transform={`translate(${cx} ${cy}) scale(${sp(f,30)})`}><T x={0} y={60} t="?" size={230}/></g>
    {[['ENTORNO',C.mint,300],['PERSONALIDAD',C.yellow,780]].map(([l,c,x],i)=><g key={i} transform={`translate(${x} 1260) scale(${sp(f,34+i*10)})`}><circle cx={-130} cy={0} r={0}/><rect x={-210} y={-50} width={420} height={100} rx={50} fill="rgba(255,255,255,.16)" stroke={c as string} strokeWidth={6}/><T x={0} y={14} t={l as string} size={i?34:40}/></g>)}
  </Svg></div>;};
