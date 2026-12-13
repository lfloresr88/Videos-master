import React from 'react';
import {useCurrentFrame,interpolate,Easing} from 'remotion';
import {C} from './brand';
import {Title,Chip,Blob,Brain,Ring,sp,clamp,FONT} from './prims';
const Svg:React.FC<{children:React.ReactNode}>=({children})=><svg viewBox="0 0 1080 1920" width="1080" height="1920" style={{position:'absolute',left:0,top:0}}>{children}</svg>;
const T:React.FC<{x:number;y:number;t:string;size?:number;color?:string;w?:number;anchor?:'middle'|'start'}>=({x,y,t,size=40,color=C.navy,w=800,anchor='middle'})=><text x={x} y={y} textAnchor={anchor} fontFamily={FONT} fontWeight={w} fontSize={size} fill={color}>{t}</text>;
const ground=(y:number)=><g><rect x={0} y={y} width={1080} height={14} fill={C.pale2}/><rect x={0} y={y+14} width={1080} height={700} fill={C.pale}/></g>;

export const SQ:React.FC=()=>{const f=useCurrentFrame();return <div style={{position:'absolute',inset:0}}>
  <Svg><Ring x={540} y={900} r={230} frame={f}/><Brain x={540} y={900} s={1.7} frame={f}/>{ground(1250)}<Blob x={540} y={1130} s={1.3} mood="wow" look={Math.sin(f/20)}/></Svg>
  <Title text="¿TU CEREBRO DECIDE ANTES QUE TÚ?" y={470} size={78} hi={['CEREBRO']}/>
</div>;};
export const SHand:React.FC=()=>{const f=useCurrentFrame();const a=.55+.45*Math.sin(f/4);return <div style={{position:'absolute',inset:0}}>
  <Svg>{ground(1250)}<Ring x={540} y={880} r={150} frame={f} color={C.blue}/><Blob x={540} y={1090} s={2.3} arm={a}/>
  {[0,1,2].map(i=>{const p=((f/22)+i/3)%1;return <path key={i} d={`M ${700+p*70} ${700-p*30} q 40 -20 50 -60`} stroke={C.mint} strokeWidth={14} fill="none" strokeLinecap="round" opacity={1-p}/>;})}</Svg>
  <Title text="MUEVE TU MANO" y={470} size={100} hi={['MANO']}/>
</div>;};
export const SWho:React.FC=()=>{const f=useCurrentFrame();const q=1+.07*Math.sin(f/4);return <div style={{position:'absolute',inset:0}}>
  <Svg>{ground(1250)}<g transform={`translate(540 860) scale(${q})`}><text textAnchor="middle" fontFamily={FONT} fontWeight={800} fontSize={520} fill={C.mint} stroke={C.navy} strokeWidth={10} paintOrder="stroke" y={170}>?</text></g>
  <Blob x={250} y={1130} s={1.4} mood="think" look={1}/><Brain x={840} y={1090} s={.75} frame={f}/><path d="M 330 1080 Q 560 1000 740 1070" stroke={C.navy} strokeWidth={6} strokeDasharray="4 16" strokeLinecap="round" fill="none"/></Svg>
  <Title text="¿FUISTE TÚ?" y={470} size={110} hi={['TÚ?']}/>
</div>;};
export const S83:React.FC=()=>{const f=useCurrentFrame();const flip=interpolate(f,[0,14],[0,1],{extrapolateRight:'clamp',easing:Easing.out(Easing.cubic)});const yr=Math.round(1900+83*clamp((f-6)/20));
  return <div style={{position:'absolute',inset:0}}>
  <Svg><g transform={`translate(540 880) rotate(${(1-sp(f,0))*-8})`}><rect x={-300} y={-260} width={600} height={540} rx={50} fill="#fff" stroke={C.navy} strokeWidth={8}/><path d="M-300 -210 a50 50 0 0 1 50 -50 h500 a50 50 0 0 1 50 50 v60 h-600z" fill={C.blue} stroke={C.navy} strokeWidth={8}/>
  {[-190,190].map(x=><rect key={x} x={x-14} y={-300} width={28} height={80} rx={14} fill={C.mint} stroke={C.navy} strokeWidth={6}/>)}
  <T x={0} y={-168} t="AÑO" size={54} color="#fff"/><g transform={`scale(1,${.25+.75*flip})`}><T x={0} y={120} t={String(yr)} size={210} color={C.navy} w={800}/></g></g></Svg>
  <Title text="UN EXPERIMENTO" y={470} size={92}/>
  <Chip x={540} y={1330} text="hace 40 años" delay={22} size={50}/>
</div>;};
export const SSci:React.FC=()=>{const f=useCurrentFrame();return <div style={{position:'absolute',inset:0}}>
  <Svg>{ground(1250)}<Blob x={430} y={1085} s={2.1} coat glasses mood="happy" arm={.25+.2*Math.sin(f/6)}/>
  {[[150,780],[900,740],[860,1020]].map(([x,y],i)=>{const a=sp(f,6+i*5);return <g key={i} transform={`translate(${x} ${y+Math.sin(f/10+i)*10}) scale(${a})`}><circle r={52} fill="#fff" stroke={C.blue} strokeWidth={7}/><text textAnchor="middle" y={22} fontSize={70} fontWeight={800} fontFamily={FONT} fill={C.blue}>{i==1?'!':'?'}</text></g>;})}</Svg>
  <Title text="EL NEUROCIENTÍFICO" y={470} size={82} hi={['NEUROCIENTÍFICO']}/>
  <div style={{position:'absolute',left:540,top:1330,transform:`translate(-50%,-50%) scale(${sp(f,16)})`,background:'#fff',border:`6px solid ${C.navy}`,borderRadius:28,padding:'20px 52px',fontFamily:FONT,textAlign:'center',whiteSpace:'nowrap',boxShadow:'0 16px 34px rgba(11,42,107,.18)'}}><div style={{fontWeight:800,fontSize:58,color:C.navy}}>Benjamin Libet</div><div style={{fontWeight:500,fontSize:34,color:C.gray}}>neurocientífico</div></div>
</div>;};
export const SEeg:React.FC=()=>{const f=useCurrentFrame();
  const pts=Array.from({length:60}).map((_,i)=>`${i?'L':'M'} ${i*8} ${60+Math.sin((i*8+f*14)/22)*26*(.3+.7*Math.abs(Math.sin(i/9)))+Math.sin((i*8+f*14)/6)*8}`).join(' ');
  return <div style={{position:'absolute',inset:0}}>
  <Svg><g transform="translate(340 900)"><path d="M-150 -40 C-150 -190 150 -190 150 -40 C150 40 100 100 60 120 L60 230 L-70 230 L-70 120 C-120 100 -150 40 -150 -40Z" fill={C.pale} stroke={C.navy} strokeWidth={8}/>
  <Brain x={0} y={-30} s={.62} frame={f}/>
  {[[-120,-100],[-60,-150],[10,-165],[80,-140],[130,-80],[-140,-30]].map(([x,y],i)=><g key={i}><line x1={x} y1={y} x2={150+i*14} y2={-250-i*16} stroke={C.green} strokeWidth={4} opacity={.5}/><circle cx={x} cy={y} r={11+3*Math.sin(f/4+i)} fill={C.mint} stroke={C.navy} strokeWidth={4}/></g>)}</g>
  <g transform="translate(560 740)"><rect width={440} height={260} rx={30} fill={C.navy}/><g transform="translate(-20 130) scale(1.0)" clipPath="url(#c)"><path d={pts} stroke={C.mint} strokeWidth={6} fill="none" transform="translate(20 -10)"/></g><clipPath id="c"><rect x={20} y={-120} width={440} height={260}/></clipPath><T x={220} y={236} t="EEG" size={30} color={C.mint}/></g></Svg>
  <Title text="MIDIÓ LA ACTIVIDAD CEREBRAL" y={470} size={70} hi={['CEREBRAL']}/>
  <Chip x={540} y={1330} text="electrodos en la cabeza" delay={16} size={44}/>
</div>;};
export const SWow:React.FC=()=>{const f=useCurrentFrame();return <div style={{position:'absolute',inset:0}}>
  <Svg>{ground(1250)}{Array.from({length:12}).map((_,i)=>{const a=i/12*Math.PI*2,r=380+18*Math.sin(f/3+i);return <line key={i} x1={540+Math.cos(a)*r} y1={900+Math.sin(a)*r*.8} x2={540+Math.cos(a)*(r+70)} y2={900+Math.sin(a)*(r+70)*.8} stroke={C.yellow} strokeWidth={14} strokeLinecap="round" opacity={sp(f,i)}/>;})}
  <text x={540} y={880+Math.sin(f/3)*8} textAnchor="middle" fontFamily={FONT} fontWeight={800} fontSize={420} fill={C.yellow} stroke={C.navy} strokeWidth={10} paintOrder="stroke">!</text>
  <Blob x={540} y={1130} s={1.6} mood="wow" arm={Math.abs(Math.sin(f/5))}/></Svg>
  <Title text="ALGO SORPRENDENTE" y={470} size={92} hi={['SORPRENDENTE']}/>
</div>;};
export const STl:React.FC=()=>{const f=useCurrentFrame();const x0=110,x1=970,y=1130;const L=clamp(f/95)*(x1-x0);
  const ev=[{t:8,x:290,lab:'EL CEREBRO\nSE ACTIVA',c:C.green},{t:48,x:540,lab:'TÚ\nDECIDES',c:C.blue},{t:78,x:800,lab:'LA MANO\nSE MUEVE',c:C.yellow}];
  return <div style={{position:'absolute',inset:0}}>
  <Svg><rect x={x0} y={y-9} width={x1-x0} height={18} rx={9} fill={C.pale2}/><rect x={x0} y={y-9} width={L} height={18} rx={9} fill={C.mint}/>
  {ev.map((e,i)=>{const a=sp(f,e.t);return <g key={i} transform={`translate(${e.x} ${y})`} opacity={clamp(a*2)}><line y1={0} y2={-120*a} stroke={e.c} strokeWidth={8}/><circle r={24*a} fill={e.c} stroke={C.navy} strokeWidth={6}/>
    {e.lab.split('\n').map((l,j)=><text key={j} y={80+j*44} textAnchor="middle" fontFamily={FONT} fontWeight={800} fontSize={38} fill={C.navy}>{l}</text>)}</g>;})}
  <Brain x={290} y={800} s={.8} frame={f} glow={f>8?1:.1}/>
  <g opacity={clamp((f-48)/10)}><Blob x={540} y={800} s={.9} mood="think"/></g>
  <g opacity={clamp((f-78)/10)}><Blob x={800} y={800} s={.9} arm={Math.abs(Math.sin(f/5))}/></g>
  <path d="M 340 640 Q 540 560 750 640" stroke={C.navy} strokeWidth={6} fill="none" strokeDasharray="4 16" strokeLinecap="round" opacity={clamp((f-30)/10)}/></Svg>
  <Title text="ANTES DE QUE LO SEPAS…" y={470} size={78} hi={['ANTES']}/>
</div>;};
export const SPrep:React.FC=()=>{const f=useCurrentFrame();return <div style={{position:'absolute',inset:0}}>
  <Svg>{ground(1250)}<Ring x={540} y={880} r={230} frame={f}/><Brain x={540} y={880} s={1.8} frame={f*2}/><Blob x={540} y={1140} s={1.3} mood="neutral" look={Math.sin(f/18)}/></Svg>
  <Title text="SU CEREBRO YA SE PREPARABA" y={470} size={78} hi={['PREPARABA']}/>
  <Chip x={540} y={1330} text="…y yo ni enterado" delay={30} fill="#fff" size={46}/>
</div>;};
export const SFree:React.FC=()=>{const f=useCurrentFrame();const tilt=Math.sin(f/9)*8*(1-clamp(f/90)*.75);const a=tilt*Math.PI/180,L=330;
  const p1=[-L*Math.cos(a),-L*Math.sin(a)],p2=[L*Math.cos(a),L*Math.sin(a)];
  return <div style={{position:'absolute',inset:0}}>
  <Svg><g transform="translate(540 1000)"><rect x={-14} y={-120} width={28} height={330} rx={12} fill={C.navy}/><rect x={-150} y={200} width={300} height={30} rx={15} fill={C.navy}/>
  <line x1={p1[0]} y1={p1[1]-120} x2={p2[0]} y2={p2[1]-120} stroke={C.navy} strokeWidth={16} strokeLinecap="round"/><circle cy={-120} r={26} fill={C.mint} stroke={C.navy} strokeWidth={8}/>
  {[[p1,'CEREBRO',C.mint],[p2,'YO',C.yellow]].map(([p,l,c]:any,i)=><g key={i} transform={`translate(${p[0]} ${p[1]-120})`}><line x1={-90} y1={0} x2={-60} y2={150} stroke={C.navy} strokeWidth={5}/><line x1={90} y1={0} x2={60} y2={150} stroke={C.navy} strokeWidth={5}/><rect x={-110} y={150} width={220} height={70} rx={24} fill={c} stroke={C.navy} strokeWidth={6}/><T x={0} y={200} t={l} size={38}/></g>)}</g></Svg>
  <Title text="LIBRE ALBEDRÍO" y={470} size={100} hi={['ALBEDRÍO']}/>
  <Chip x={540} y={1330} text="no demuestra que no exista" delay={50} size={44}/>
</div>;};
export const SBorn:React.FC=()=>{const f=useCurrentFrame();const a=sp(f,16,8,170);return <div style={{position:'absolute',inset:0}}>
  <Svg><g transform={`translate(540 900) rotate(${f*.4})`}><circle r={270} fill={C.blue} stroke={C.navy} strokeWidth={10}/>
  {[[-120,-110,110,70],[40,-30,140,100],[-80,70,90,60],[-40,-190,90,50]].map(([x,y,w,h],i)=><ellipse key={i} cx={x+w/2} cy={y+h/2} rx={w/2} ry={h/2} fill={C.mint} stroke={C.navy} strokeWidth={5}/>)}
  <ellipse rx={290} ry={110} fill="none" stroke="#fff" strokeWidth={3} opacity={.45}/><ellipse rx={110} ry={290} fill="none" stroke="#fff" strokeWidth={3} opacity={.45}/></g>
  <g transform={`translate(${690} ${lerp(560,760,a)})`}><path d="M0 100 C-60 20 -50 -50 0 -50 C50 -50 60 20 0 100Z" fill={C.red} stroke={C.navy} strokeWidth={7}/><circle cy={-10} r={16} fill="#fff"/></g>
  {ground(1330)}<Blob x={170} y={1260} s={1} mood="think" look={1}/></Svg>
  <Title text="NO ELEGIMOS DÓNDE NACER" y={470} size={80} hi={['NACER']}/>
</div>;};
const lerp=(a:number,b:number,t:number)=>a+(b-a)*t;
export const SPar:React.FC=()=>{const f=useCurrentFrame();return <div style={{position:'absolute',inset:0}}>
  <Svg>{ground(1250)}<Blob x={270} y={1100} s={1.9} coat color={C.blue} arm={.2+.15*Math.sin(f/7)}/><Blob x={810} y={1100} s={1.9} coat color={C.mint} arm={.2+.15*Math.sin(f/7+1)}/>
  <g transform={`translate(0 ${(1-sp(f,22))*-260})`}><Blob x={540} y={1170} s={1} mood="happy" arm={Math.abs(Math.sin(f/5))}/></g>
  {[0,1,2,3].map(i=>{const p=((f/70)+i/4)%1;return <path key={i} transform={`translate(${540+Math.sin(p*6+i)*40} ${900-p*220}) scale(${1.3})`} d="M0 20 C-30 -2 -30 -26 -12 -26 C-4 -26 0 -18 0 -14 C0 -18 4 -26 12 -26 C30 -26 30 -2 0 20Z" fill={C.red} opacity={1-p}/>;})}</Svg>
  <Title text="NI QUIÉNES SERÍAN NUESTROS PADRES" y={470} size={70} hi={['PADRES']}/>
  <Chip x={540} y={1330} text="¿quién me tocó?" delay={26} size={46}/>
</div>;};
export const SRaise:React.FC=()=>{const f=useCurrentFrame();return <div style={{position:'absolute',inset:0}}>
  <Svg>{ground(1250)}<g transform="translate(540 1250)"><path d="M-330 -330 L0 -600 L330 -330Z" fill={C.red} stroke={C.navy} strokeWidth={8} strokeLinejoin="round"/><rect x={-290} y={-330} width={580} height={330} fill="#fff" stroke={C.navy} strokeWidth={8}/>
  <rect x={-60} y={-230} width={120} height={230} rx={14} fill={C.blue} stroke={C.navy} strokeWidth={6}/><rect x={-240} y={-270} width={120} height={110} rx={12} fill={C.pale2} stroke={C.navy} strokeWidth={6}/><rect x={120} y={-270} width={120} height={110} rx={12} fill={C.pale2} stroke={C.navy} strokeWidth={6}/></g>
  <Blob x={160+Math.min(1,f/25)*40} y={1180} s={.9} mood="happy"/>
  {[[880,1190,C.mint],[960,1090,C.yellow],[800,1060,C.blue]].map(([x,y,c]:any,i)=>{const a=sp(f,12+i*6);return <rect key={i} x={x-34*a} y={y-34*a} width={68*a} height={68*a} rx={14} fill={c} stroke={C.navy} strokeWidth={5} transform={`rotate(${i*14-12} ${x} ${y})`}/>;})}</Svg>
  <Title text="NI CÓMO NOS CRIARON" y={470} size={88} hi={['CRIARON']}/>
</div>;};
export const SInfl:React.FC=()=>{const f=useCurrentFrame();const it=[['PADRES',200,800],['CASA',880,800],['AMIGOS',200,1200],['ÉPOCA',880,1200]];return <div style={{position:'absolute',inset:0}}>
  <Svg><Ring x={540} y={1000} r={150} frame={f}/>{it.map(([l,x,y]:any,i)=>{const p=clamp((f-8-i*8)/16);return <line key={i} x1={x} y1={y} x2={x+(540-x)*.62*p} y2={y+(1000-y)*.62*p} stroke={C.green} strokeWidth={9} strokeLinecap="round" strokeDasharray="1 18"/>;})}
  <Brain x={540} y={1000} s={1.2} frame={f}/></Svg>
  {it.map(([l,x,y]:any,i)=><Chip key={i} x={x} y={y} text={l} delay={6+i*8} size={42} fill="#fff" color={C.navy}/>)}
  <Title text="TODO ESO INFLUYE" y={470} size={96} hi={['INFLUYE']} sub="en nuestras decisiones"/>
</div>;};
export const SPie:React.FC=()=>{const f=useCurrentFrame();const e=.4*clamp(f/40,0,1);const r=250,cx=540,cy=980;const a1=-Math.PI/2+e*2*Math.PI;
  const pt=(a:number)=>[cx+r*Math.cos(a),cy+r*Math.sin(a)];const [sx,sy]=pt(-Math.PI/2),[ex,ey]=pt(a1);
  return <div style={{position:'absolute',inset:0}}>
  <Svg><circle cx={cx} cy={cy} r={r} fill={C.pale2} stroke={C.navy} strokeWidth={9}/><path d={`M ${cx} ${cy} L ${sx} ${sy} A ${r} ${r} 0 ${e>.5?1:0} 1 ${ex} ${ey} Z`} fill={C.mint} stroke={C.navy} strokeWidth={9} strokeLinejoin="round"/>
  <g transform={`translate(${cx} ${cy}) scale(${sp(f,50)})`}><circle r={86} fill="#fff" stroke={C.navy} strokeWidth={8}/><T x={0} y={50} t="?" size={140} color={C.blue}/></g></Svg>
  <Title text="¿QUÉ PARTE ELEGIMOS?" y={440} size={72} hi={['ELEGIMOS?']}/>
  <Chip x={290} y={1330} text="SÍ elegimos" delay={34} size={44}/><Chip x={780} y={1330} text="NO elegimos" delay={44} fill="#fff" size={44}/>
</div>;};
