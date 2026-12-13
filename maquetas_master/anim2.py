# Escenas video 2: "¿Tu cerebro decide antes que tú?"  (mismo lenguaje visual que anim1)
import math,numpy as np
from PIL import Image,ImageDraw
from render import *
from anim1 import bg,blob,title,pop,ground,city,confetti,glow_dot,GY,NAVY,BLU,LIGHT,INK
def brainL(d,cx,cy,s,t,col=GR):
    b=Image.new("RGBA",(540,960),(0,0,0,0));bd=ImageDraw.Draw(b);brain(bd,cx,cy,s,t,col);d._image.alpha_composite(b)
def chip(d,x,y,txt,fill=WH,col=NAVY,size=17,a=1.0):
    f=F("ExtraBold",size);w=tw(d,txt,f)+28;h=size+18;k=max(a,0.01)
    rr(d,[x-w/2*k,y-h/2*k,x+w/2*k,y+h/2*k],int(h/2*k),fill=fill);
    if a>.5:text_c(d,(x,y),txt,f,col)
def sc_q(d,lt,t):
    title(d,"¿TU CEREBRO DECIDE ANTES QUE TÚ?",150,size=24)
    brainL(d,270,380,185,t,GR)
    for j in range(3):
        p=(lt*.7+j*.33)%1;d.ellipse([270-120-p*70,380-95-p*55,270+120+p*70,380+95+p*55],outline=GR+(int(200*(1-p)),),width=4)
    ground(d);blob(d,270,GY-58*1.3,1.3,mood="wow",look=math.sin(lt*2))
    if lt>1.2:chip(d,270,560,"¿quién decide primero?",fill=GR,a=pop(lt,1.2))
def sc_hand(d,lt,t):
    title(d,"MUEVE TU MANO",150,size=34)
    ground(d);ph=math.sin(lt*4.5);blob(d,270,GY-58*1.7,1.7,arm=0.55+0.45*ph,mood="happy")
    for j in range(3):
        a=(lt*1.4+j*.33)%1;d.arc([270+70+a*40,300-a*20,270+130+a*60,360-a*20],300,60,fill=GR+(int(230*(1-a)),),width=4)
def sc_who(d,lt,t):
    title(d,"¿FUISTE TÚ?",150,size=40)
    s=1+0.06*math.sin(lt*5);text_c(d,(270,400),"?",F("ExtraBold",int(250*s)),GR)
    ground(d);blob(d,150,GY-58*1.1,1.1,mood="neutral",look=1);brainL(d,400,560,60,t,WH)
    d.line([(190,590),(340,570)],fill=WH+(160,),width=3)
def sc_1983(d,lt,t):
    title(d,"UN EXPERIMENTO",150,size=34)
    yr=int(1900+83*ease(min(1,lt/1.0)));rr(d,[120,250,420,420],26,fill=WH);d.rectangle([120,250,420,300],fill=GR)
    text_c(d,(270,275),"AÑO",F("ExtraBold",22),NAVY);text_c(d,(270,360),str(yr),F("ExtraBold",76),NAVY)
    for x in(170,370):d.rounded_rectangle([x-8,235,x+8,268],6,fill=(255,255,255,255))
    ground(d)
    if lt>1.0:chip(d,270,520,"hace 40 años",fill=GR,a=pop(lt,1.0),size=20)
def sc_sci(d,lt,t):
    title(d,"EL NEUROCIENTÍFICO",150,"Benjamin Libet",size=28)
    ground(d);blob(d,270,GY-58*1.8,1.8,coat=True,mood="happy",arm=0.2+0.2*math.sin(lt*3))
    # lentes
    x,y=270,GY-58*1.8;s=1.8;d.ellipse([x-24*s*.5-13,y-60*s-13,x-24*s*.5+13,y-60*s+13],outline=(20,40,90,255),width=3);d.ellipse([x+24*s*.5-13,y-60*s-13,x+24*s*.5+13,y-60*s+13],outline=(20,40,90,255),width=3)
    for j,(bx,by) in enumerate([(90,420),(440,400),(80,320)]):
        a=pop(lt,.4+j*.25);ph=math.sin(lt*2+j)*6
        if a>.05:
            d.ellipse([bx-22,by-22+ph,bx+22,by+22+ph],outline=GR+(255,),width=3);d.line([(bx,by-10+ph),(bx,by+6+ph)],fill=GR+(255,),width=3);d.ellipse([bx-2,by+10+ph,bx+2,by+14+ph],fill=GR+(255,))
def sc_eeg(d,lt,t):
    title(d,"MIDIÓ LA ACTIVIDAD CEREBRAL",150,size=22)
    ground(d)
    cx,cy=200,430;d.ellipse([cx-90,cy-100,cx+90,cy+80],fill=(240,246,255,255));d.rectangle([cx-30,cy+60,cx+30,cy+130],fill=(240,246,255,255))
    for j,a in enumerate(range(200,350,22)):
        ex=cx+math.cos(math.radians(a))*92;ey=cy-10+math.sin(math.radians(a))*92;glow_dot(d,ex,ey,5+2*math.sin(lt*6+j),GR)
        d.line([(ex,ey),(ex+30+j*14,300-j*3)],fill=GR+(110,),width=2)
    brainL(d,cx,cy-10,52,t,BLU)
    d.rounded_rectangle([300,260,500,380],14,fill=(5,30,90,255),outline=GR+(255,),width=3)
    pts=[(305+i,320+math.sin((i+lt*90)/9)*18*(0.4+0.6*math.sin(i/30)**2)) for i in range(0,190,3)];d.line(pts,fill=GR+(255,),width=3)
    text_c(d,(400,400),"EEG",F("ExtraBold",18),WH)
def sc_wow(d,lt,t):
    title(d,"ALGO SORPRENDENTE",150,size=32)
    ground(d);blob(d,270,GY-58*1.7,1.7,mood="wow",arm=abs(math.sin(lt*5)))
    for j in range(10):
        a=j/10*2*math.pi;r0=170+20*math.sin(lt*6+j);d.line([(270+math.cos(a)*r0,380+math.sin(a)*r0*.8),(270+math.cos(a)*(r0+34),380+math.sin(a)*(r0+34)*.8)],fill=(255,214,90,255),width=6)
    text_c(d,(270,300+math.sin(lt*6)*6),"!",F("ExtraBold",160),(255,214,90))
def sc_tl(d,lt,t):
    title(d,"ANTES DE QUE LO SEPAS…",150,size=26)
    x0,x1,y=60,480,500;d.line([(x0,y),(x1,y)],fill=WH+(90,),width=8);L=min(1,lt/3.2)*(x1-x0);d.line([(x0,y),(x0+L,y)],fill=GR+(255,),width=8)
    marks=[(0.25,"EL CEREBRO\nSE ACTIVA",GR,150),(1.55,"TÚ DECIDES",WH,285),(2.7,"LA MANO\nSE MUEVE",(255,214,90),410)]
    for lt0,lab,col,xx in marks:
        a=pop(lt,lt0)
        if a>.05:
            d.line([(xx,y),(xx,y-60*a)],fill=col+(255,),width=4);glow_dot(d,xx,y,9*a,col)
            for q,ln in enumerate(lab.split("\n")):text_c(d,(xx,y-80*a-q*0+q*22-(len(lab.split("\n"))-1)*22),ln,F("ExtraBold",17),col)
    if lt>.25:brainL(d,150,320,110,t,GR)
    if lt>2.7:blob(d,420,330,.9,arm=abs(math.sin(lt*6)))
def sc_prep(d,lt,t):
    title(d,"SU CEREBRO YA SE PREPARABA",150,size=24)
    brainL(d,270,360,175,t*2,GR)
    for j in range(4):
        p=(lt*1.2+j*.25)%1;d.ellipse([270-90-p*80,360-70-p*60,270+90+p*80,360+70+p*60],outline=GR+(int(220*(1-p)),),width=4)
    ground(d);blob(d,270,GY-58*1.3,1.3,mood="neutral",look=math.sin(lt*1.5))
    chip(d,270,560,"…y yo ni enterado",fill=WH,a=pop(lt,1.2),size=18)
def sc_free(d,lt,t):
    title(d,"LIBRE ALBEDRÍO",150,"¿entonces no existe?",size=36)
    # balanza
    cx,cy=270,420;tilt=math.sin(lt*2)*6*(1-min(1,lt/3.5)*.7)
    d.rounded_rectangle([cx-8,cy-40,cx+8,GY-20],6,fill=WH);d.rounded_rectangle([cx-80,GY-26,cx+80,GY-10],8,fill=WH)
    a=math.radians(tilt);L=150
    p1=(cx-L*math.cos(a),cy-40-L*math.sin(a));p2=(cx+L*math.cos(a),cy-40+L*math.sin(a))
    d.line([p1,p2],fill=WH+(255,),width=8)
    for p,lab,col in((p1,"cerebro",GR),(p2,"yo",(255,214,90))):
        d.line([p,(p[0],p[1]+60)],fill=WH+(200,),width=3);rr(d,[p[0]-50,p[1]+60,p[0]+50,p[1]+96],14,fill=col);text_c(d,(p[0],p[1]+78),lab,F("ExtraBold",18),NAVY)
    if lt>2.2:chip(d,270,GY-60,"no lo demuestra",fill=GR,a=pop(lt,2.2),size=19)
def sc_born(d,lt,t):
    title(d,"NO ELEGIMOS DÓNDE NACER",150,size=26)
    cx,cy=270,400;d.ellipse([cx-120,cy-120,cx+120,cy+120],fill=(25,105,230,255),outline=WH+(255,),width=4)
    for k in range(-2,3):d.arc([cx-120+abs(k)*22,cy-120,cx+120-abs(k)*22,cy+120],0,360,fill=WH+(70,),width=2)
    d.line([(cx-120,cy),(cx+120,cy)],fill=WH+(70,),width=2)
    for (gx,gy,ww,hh) in((cx-60,cy-40,60,50),(cx+10,cy-10,70,60),(cx-30,cy+40,50,30)):d.ellipse([gx,gy,gx+ww,gy+hh],fill=(32,225,158,200))
    a=pop(lt,.5);py=lerp(cy-260,cy-95,a)+math.sin(lt*6)*3
    d.polygon([(cx+30,py+55),(cx+10,py+10),(cx+50,py+10)],fill=(255,90,110,255));d.ellipse([cx+16,py-14,cx+44,py+14],fill=(255,90,110,255));d.ellipse([cx+25,py-5,cx+35,py+5],fill=WH)
    ground(d);blob(d,100,GY-58*.9,.9,mood="wow",look=1)
def sc_par(d,lt,t):
    title(d,"NI QUIÉNES SERÍAN NUESTROS PADRES",150,size=21)
    ground(d);blob(d,150,GY-58*1.5,1.5,coat=True,col=BLU,arm=.3);blob(d,390,GY-58*1.5,1.5,coat=True,col=GR,arm=.3)
    k=pop(lt,.8);blob(d,270,GY-58*.7-70*(1-k),.7,mood="happy",arm=abs(math.sin(lt*4)))
    for j in range(4):
        p=(lt*.5+j*.25)%1;x=270+math.sin(p*6+j)*20;y=420-p*140;s=9;d.polygon([(x,y+s),(x-s,y-s*.2),(x-s*.5,y-s),(x,y-s*.4),(x+s*.5,y-s),(x+s,y-s*.2)],fill=(255,90,130,int(255*(1-p))))
    if lt>1.2:chip(d,270,230,"¿quién me tocó?",fill=GR,a=pop(lt,1.2),size=18)
def sc_raise(d,lt,t):
    title(d,"NI CÓMO NOS CRIARON",150,size=30)
    ground(d);d.polygon([(110,GY-160),(270,GY-270),(430,GY-160)],fill=(255,90,110,255));d.rectangle([130,GY-160,410,GY-20],fill=(250,252,255,255));d.rectangle([240,GY-110,300,GY-20],fill=(8,48,135,255))
    d.rectangle([150,GY-130,200,GY-90],fill=(120,190,255,255));d.rectangle([340,GY-130,390,GY-90],fill=(120,190,255,255))
    blob(d,100,GY-58*.9,.9,mood="happy",walk=lt*5 if lt<1 else None)
    for j,(bx,by,col) in enumerate([(70,470,GR),(460,450,(255,214,90)),(200,360,WH)]):
        a=pop(lt,.5+j*.3)
        if a>.05:d.rounded_rectangle([bx-24*a,by-24*a,bx+24*a,by+24*a],8,fill=col)
def sc_infl(d,lt,t):
    title(d,"TODO ESO INFLUYE",150,"en nuestras decisiones",size=34)
    brainL(d,270,480,95,t,GR)
    ico=[("PADRES",100,300),("CASA",440,300),("AMIGOS",90,560),("ÉPOCA",450,560)]
    for j,(lab,x,y) in enumerate(ico):
        a=pop(lt,.2+j*.35)
        if a>.05:
            chip(d,x,y,lab,a=a,size=16);p=min(1,max(0,(lt-.5-j*.35)/.8))
            d.line([(x,y),(lerp(x,270,p*.7),lerp(y,480,p*.7))],fill=GR+(200,),width=4)
def sc_pie(d,lt,t):
    title(d,"¿QUÉ PARTE ELEGIMOS?",150,size=30)
    cx,cy,r=270,400,130;e=0.38*ease(min(1,lt/1.6))+0.0
    a0=-90;a1=a0+360*e
    d.pieslice([cx-r,cy-r,cx+r,cy+r],a0,a1,fill=GR);d.pieslice([cx-r,cy-r,cx+r,cy+r],a1,a0+360,fill=(250,252,255,255))
    d.ellipse([cx-r,cy-r,cx+r,cy+r],outline=WH+(255,),width=4)
    text_c(d,(cx+75,cy-70),"yo",F("ExtraBold",24),NAVY) if False else None
    if lt>1.4:chip(d,150,610,"SÍ elegimos",fill=GR,a=pop(lt,1.4),size=18)
    if lt>1.9:chip(d,390,610,"NO elegimos",fill=WH,a=pop(lt,1.9),size=18)
    text_c(d,(cx,cy),"?",F("ExtraBold",110),NAVY) if lt>2.4 else None
SCN={"q":sc_q,"hand":sc_hand,"who":sc_who,"y83":sc_1983,"sci":sc_sci,"eeg":sc_eeg,"wow":sc_wow,"tl":sc_tl,"prep":sc_prep,"free":sc_free,"born":sc_born,"par":sc_par,"raise":sc_raise,"infl":sc_infl,"pie":sc_pie}
