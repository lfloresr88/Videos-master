import math,numpy as np
from PIL import Image,ImageDraw,ImageFilter
from render import *
CY=460;GY=640;NAVY=(5,40,110);BLU=(15,105,247);LIGHT=(190,215,255);INK=(15,40,90)
def stars(d,t):
    rng=np.random.RandomState(5)
    for k in range(70):
        x=rng.uniform(0,540);y=rng.uniform(0,620);r=rng.uniform(1,2.4)*(0.7+0.3*math.sin(t*2+k));d.ellipse([x-r,y-r,x+r,y+r],fill=(255,255,255,int(rng.uniform(90,220))))
def bg(t):
    img=grad_bg((12,70,215),(6,40,115)).convert("RGBA");d=ImageDraw.Draw(img,"RGBA");stars(d,t)
    d.ellipse([360,40,620,300],fill=(25,95,225,110))
    d.polygon([(0,700),(70,640),(140,690),(230,630),(330,695),(430,640),(540,690),(540,960),(0,960)],fill=(10,52,150,255))
    d.polygon([(0,760),(120,720),(260,770),(400,715),(540,760),(540,960),(0,960)],fill=(7,42,120,255))
    return img
def ground(d):
    d.rectangle([0,GY,540,GY+60],fill=(8,48,135,255));d.line([(0,GY),(540,GY)],fill=(32,225,158,120),width=2)
def city(d,scroll=0,base=GY,col=(9,52,145,255),n=11):
    for k in range(n):
        x=(k*68-scroll)%(n*68)-80;h=110+(k*53%110);d.rectangle([x,base-h,x+54,base],fill=col)
        for r in range(int(h//26)):
            for c in range(2):
                if (r*3+c*5+k)%4!=0:d.rectangle([x+10+c*22,base-h+10+r*26,x+22+c*22,base-h+22+r*26],fill=(255,240,160,170) if (r+k)%3 else (32,225,158,190))
def blob(d,x,y,s=1.0,col=GR,age=0.0,mood="happy",arm=None,walk=None,coat=False,look=0):
    bob=0 if walk is None else abs(math.sin(walk))*3*s
    y=y-bob
    if walk is not None:
        sw=math.sin(walk)*10*s
        d.rounded_rectangle([x-16*s+sw,y+36*s,x-3*s+sw,y+58*s+bob],4,fill=(10,40,100));d.rounded_rectangle([x+3*s-sw,y+36*s,x+16*s-sw,y+58*s+bob],4,fill=(10,40,100))
    else:
        d.rounded_rectangle([x-16*s,y+40*s,x-3*s,y+58*s],4,fill=(10,40,100));d.rounded_rectangle([x+3*s,y+40*s,x+16*s,y+58*s],4,fill=(10,40,100))
    d.rounded_rectangle([x-22*s,y-28*s,x+22*s,y+44*s],int(18*s),fill=(250,252,255) if coat else col)
    if coat:d.rounded_rectangle([x-5*s,y-28*s,x+5*s,y+44*s],3,fill=col)
    d.ellipse([x-26*s,y-84*s,x+26*s,y-32*s],fill=(240,246,255))
    if age>0:
        gs=min(1,age)
        d.arc([x-26*s,y-86*s,x+26*s,y-48*s],190,350,fill=(int(240-40*gs),int(246-40*gs),int(255-40*gs)),width=int(7*s))
        if age>.5:
            d.line([(x+30*s,y-10*s),(x+30*s,y+55*s)],fill=(255,255,255),width=int(4*s));d.arc([x+22*s,y-20*s,x+38*s,y-2*s],180,360,fill=(255,255,255),width=int(4*s))
            d.arc([x-14*s,y-44*s,x+14*s,y-26*s],20,160,fill=(220,225,235),width=int(6*s))
    e=3.2*s;lx=look*3*s
    d.ellipse([x-12*s-e+lx,y-60*s-e,x-12*s+e+lx,y-60*s+e],fill=INK);d.ellipse([x+12*s-e+lx,y-60*s-e,x+12*s+e+lx,y-60*s+e],fill=INK)
    if mood=="happy":d.arc([x-9*s,y-56*s,x+9*s,y-42*s],10,170,fill=INK,width=2)
    elif mood=="sad":d.arc([x-9*s,y-48*s,x+9*s,y-36*s],190,350,fill=INK,width=2)
    elif mood=="wow":d.ellipse([x-5*s,y-52*s,x+5*s,y-42*s],fill=INK)
    else:d.line([(x-7*s,y-46*s),(x+7*s,y-46*s)],fill=INK,width=2)
    if arm is not None:
        d.line([(x+20*s,y-12*s),(x+44*s,y-12*s-arm*30*s)],fill=col,width=int(9*s));d.line([(x-20*s,y-12*s),(x-44*s,y-12*s-arm*30*s)],fill=col,width=int(9*s))
def pop(lt,d0=0.0):
    x=max(0,min(1,(lt-d0)/.35));return 1-(1-x)**3*math.cos(x*math.pi*1.2) if x<1 else 1.0
def title(d,txt,y=165,sub=None,col=WH,size=34):
    words=txt.split(" ");f=F("ExtraBold",size);full=tw(d,txt,f);x=270-full/2
    for k,wd in enumerate(words):
        a=pop(title.lt,k*.12)
        if a>0.02:d.text((x,y+(1-min(a,1))*14),wd,font=f,fill=col,anchor="lm")
        x+=tw(d,wd+" ",f)
    if sub:text_c(d,(270,y+36),sub,F("Medium",17),LIGHT)
title.lt=9
def confetti(d,lt,n=26,seed=1):
    rng=np.random.RandomState(seed)
    for k in range(n):
        x=rng.uniform(30,510);vy=rng.uniform(80,200);y=(260+((lt*vy+rng.uniform(0,300))%420));c=[GR,WH,BLU,(255,214,90)][k%4]
        d.rectangle([x,y,x+7,y+4],fill=c+(220,))
def glow_dot(d,x,y,r,col=GR):
    for k in range(4):d.ellipse([x-r*(1+k*.6),y-r*(1+k*.6),x+r*(1+k*.6),y+r*(1+k*.6)],fill=col+(28,))
    d.ellipse([x-r,y-r,x+r,y+r],fill=col+(255,))
# ---------- escenas ----------
def sc_age(d,lt,t):
    title(d,"¿Y SI DEJÁRAMOS DE ENVEJECER?",170,size=29);city(d,lt*30);ground(d)
    age=min(1,max(0,(lt-1.2)/2.4));yrs=int(20+60*ease(lt/3.6));blob(d,270,GY-58*1.5,1.5,age=age,walk=lt*7,mood="happy" if age<.5 else "neutral")
    rr(d,[200,300,340,350],24,fill=(255,255,255,235));text_c(d,(270,325),f"{yrs} años",F("ExtraBold",26),NAVY)
    if lt>3.8:
        k=pop(lt,3.8);rr(d,[270-70*k,400,270+70*k,448],24,fill=GR);text_c(d,(270,424),"¿y si paramos?",F("ExtraBold",int(18*k)+1),NAVY)
def sc_forever(d,lt,t):
    title(d,"VIVIR PARA SIEMPRE",165,"¿realmente quisiéramos?")
    hz=400;d.polygon([(270-12,hz),(270+12,hz),(540+60,GY+70),(-60,GY+70)],fill=(9,50,140,255))
    for k in range(8):
        p=((k/8)+lt*.35)%1;y=hz+(GY+70-hz)*p**1.6;w=3+16*p;h=4+34*p;d.rectangle([270-w/2,y,270+w/2,y+h],fill=(255,255,255,200))
    lemniscate(d,270,285,95,1,(32,225,158,255),10);glow_dot(d,270+95*math.cos(lt*2)/(1+math.sin(lt*2)**2),285+95*math.sin(lt*2)*math.cos(lt*2)/(1+math.sin(lt*2)**2),8,WH)
    blob(d,270,GY-58*1.2+10,1.2,walk=lt*8)
def sc_ai(d,lt,t):
    title(d,"LA INTELIGENCIA ARTIFICIAL",150);city(d,0,GY,(9,52,145,255));ground(d)
    cx,cy=270,430;r=pop(lt)*68;d.rounded_rectangle([cx-r,cy-r,cx+r,cy+r],16,fill=(250,252,255,255),outline=GR,width=5)
    text_c(d,(cx,cy),"IA",F("ExtraBold",int(48*pop(lt))+1),NAVY)
    for j in range(7):
        for sg in(-1,1):
            x=cx+sg*(r+6);y=cy-r+12+j*(2*r-24)/6;L=40+(j%3)*20;d.line([(x,y),(x+sg*L,y)],fill=GR+(255,),width=3);d.ellipse([x+sg*L-5,y-5,x+sg*L+5,y+5],fill=GR+(255,))
            p=(lt*1.4+j*.21)%1;d.ellipse([x+sg*L*p-4,y-4,x+sg*L*p+4,y+4],fill=WH)
    for j,h in enumerate([50,90,70,120]):d.rectangle([60+j*22,GY-h*(.6+.4*math.sin(lt*3+j)),78+j*22,GY],fill=BLU+(255,))
    blob(d,440,GY-58,1.0,look=-1,arm=abs(math.sin(lt*3)))
def sc_helix(d,lt,t):
    title(d,"ENVEJECIMIENTO CELULAR",150)
    rng=np.random.RandomState(2)
    for k in range(10):
        x=rng.uniform(40,500);y=(rng.uniform(250,650)-lt*20*rng.uniform(.3,1))%420+240;r=rng.uniform(10,26);d.ellipse([x-r,y-r,x+r,y+r],fill=(255,255,255,26),outline=(255,255,255,90),width=2);d.ellipse([x-r/3,y-r/3,x+r/3,y+r/3],fill=GR+(120,))
    helix(d,270,460,170,75,lt*1.3)
    if lt>1.2:
        k=pop(lt,1.2);rr(d,[270+95,420,270+95+130*k,462],21,fill=WH+(235,));text_c(d,(270+95+65*k,441),"ADN",F("ExtraBold",int(20*k)+1),NAVY)
def sc_sci(d,lt,t):
    title(d,"LA CIENCIA INVESTIGA",150);ground(d)
    d.rectangle([30,330,510,338],fill=(255,255,255,200))
    for j,(c,h) in enumerate([(GR,50),(BLU,38),((255,214,90),44),(WH,34)]):
        x=70+j*95;d.rounded_rectangle([x-16,330-h,x+16,330],6,fill=c+(235,));d.rectangle([x-6,330-h-16,x+6,330-h],fill=WH+(235,))
    d.rectangle([60,GY-70,480,GY-62],fill=(255,255,255,235));d.rectangle([80,GY-62,92,GY],fill=(255,255,255,235));d.rectangle([448,GY-62,460,GY],fill=(255,255,255,235))
    blob(d,170,GY-58*1.6-0,1.6,coat=True,arm=.6+.4*math.sin(lt*4),look=1)
    fx,fy=330,GY-70;d.polygon([(fx-14,fy-85),(fx+14,fy-85),(fx+14,fy-45),(fx+50,fy),(fx-50,fy),(fx-14,fy-45)],outline=WH+(255,),width=4)
    d.polygon([(fx-30,fy-25),(fx+30,fy-25),(fx+50,fy),(fx-50,fy)],fill=GR+(255,))
    for j in range(7):
        p=(lt*.8+j*.14)%1;d.ellipse([fx-18+math.sin(p*9+j)*14-5,fy-30-p*190-5,fx-18+math.sin(p*9+j)*14+5,fy-30-p*190+5],fill=GR+(int(255*(1-p)),))
def sc_life(d,lt,t):
    title(d,"PROLONGAR LA VIDA",150,"más años, más tiempo")
    steps=[(70,"80"),(190,"100"),(310,"120"),(430,"150")]
    for j,(x,lab) in enumerate(steps):
        a=pop(lt,j*.45);h=60+j*55;
        if a>0:
            d.rectangle([x,GY-h*a,x+120,GY],fill=(10,60,160,255),outline=GR+(255,),width=3);text_c(d,(x+60,GY-h*a+22),lab,F("ExtraBold",24),WH)
    p=min(3,lt/1.4);j=int(p);fr=p-j;x0=steps[min(j,3)][0]+60;x1=steps[min(j+1,3)][0]+60;x=lerp(x0,x1,ease(fr));h0=60+min(j,3)*55;h1=60+min(j+1,3)*55
    blob(d,x,GY-lerp(h0,h1,ease(fr))-58*.9-6,.9,walk=lt*9,arm=0 if p<3 else abs(math.sin(lt*6)))
def sc_clock(d,lt,t):
    title(d,"DETENER EL ENVEJECIMIENTO",150);ground(d)
    cx,cy=270,430;frz=min(lt,1.6);r=118;d.ellipse([cx-r,cy-r,cx+r,cy+r],fill=(250,252,255,255),outline=GR+(255,),width=9)
    for k in range(12):
        a=k/12*2*math.pi;d.line([(cx+math.sin(a)*(r-10),cy-math.cos(a)*(r-10)),(cx+math.sin(a)*(r-26),cy-math.cos(a)*(r-26))],fill=NAVY,width=4)
    a=frz*6;d.line([(cx,cy),(cx+math.sin(a)*(r-30),cy-math.cos(a)*(r-30))],fill=BLU,width=7);a2=frz*.5;d.line([(cx,cy),(cx+math.sin(a2)*58,cy-math.cos(a2)*58)],fill=NAVY,width=10);d.ellipse([cx-8,cy-8,cx+8,cy+8],fill=NAVY)
    if lt<1.6:
        for j in range(5):p=(lt*1.5+j*.2)%1;d.ellipse([cx+r+20+p*40-3,cy-60+j*30-3,cx+r+20+p*40+3,cy-60+j*30+3],fill=GR+(int(255*(1-p)),))
    else:
        k=pop(lt,1.6);rr(d,[cx-85*k,cy+r+30,cx+85*k,cy+r+80],16,fill=GR+(255,));text_c(d,(cx,cy+r+55),"STOP",F("ExtraBold",int(30*k)+1),NAVY)
    blob(d,90,GY-58*1.2+14,1.2,mood="wow",look=1)
def sc_200(d,lt,t):
    title(d,"200 AÑOS CUMPLIDOS",150);ground(d);confetti(d,lt)
    cx=270;d.rounded_rectangle([cx-120,GY-95,cx+120,GY],10,fill=(255,255,255,255));d.rectangle([cx-120,GY-95,cx+120,GY-65],fill=BLU+(255,))
    for k in range(11):
        x=cx-100+k*20;d.rectangle([x-2,GY-130,x+2,GY-95],fill=(255,214,90,255));glow_dot(d,x,GY-136+math.sin(lt*8+k)*2,5,(255,170,60))
    n=int(30+170*ease(lt/1.6));rr(d,[cx-95,GY-250,cx+95,GY-180],18,fill=WH+(240,));text_c(d,(cx,GY-215),f"{n}",F("ExtraBold",54),NAVY)
    a=pop(lt,.7);blob(d,95,GY-58*1.3,1.3*a,walk=None,arm=abs(math.sin(lt*5)))
    text_c(d,(95,GY+20),"cuerpo de 30",F("SemiBold",15),WH);rr(d,[395,GY-24,500,GY-8],8,fill=WH+(50,));rr(d,[395,GY-24,395+105*ease((lt-1)/1),GY-8],8,fill=GR+(255,));text_c(d,(447,GY+14),"energía de 30",F("SemiBold",15),WH)
def sc_solved(d,lt,t):
    title(d,"UNO DE LOS GRANDES",150);title(d,"PROBLEMAS RESUELTOS",192,col=GR);city(d,0);ground(d);confetti(d,lt,30,4)
    r=pop(lt)*60;d.ellipse([270-r,340-r,270+r,340+r],fill=GR+(255,))
    if lt>.3:d.line([(270-26,340),(270-6,362),(270+30,320)],fill=NAVY,width=13,joint="curve")
    for j in range(7):
        x=45+j*75;blob(d,x,GY-58*.85-abs(math.sin(lt*6+j))*18,.85,col=[GR,WH,BLU][j%3],arm=abs(math.sin(lt*5+j)))
def sc_but(d,lt,t):
    title(d,"PERO HAY ALGO",160,"que no estamos tomando en cuenta");city(d,0);ground(d)
    ov=Image.new("RGBA",(540,960),(0,0,0,0));od=ImageDraw.Draw(ov);od.rectangle([0,250,540,700],fill=(2,15,50,170))
    mx=270+math.sin(lt*1.4)*150;my=470;od.ellipse([mx-80,my-80,mx+80,my+80],fill=(0,0,0,0));d._image.alpha_composite(ov) if False else None
    r=78;d.ellipse([mx-r,my-r,mx+r,my+r],outline=WH+(255,),width=11);d.line([(mx+r*.72,my+r*.72),(mx+r*.72+62,my+r*.72+62)],fill=WH+(255,),width=17)
    text_c(d,(mx,my),"?",F("ExtraBold",int(78*pop(lt))+1),GR)
    blob(d,100,GY-58,1.0,mood="neutral",look=1)
def sc_brain(d,lt,t,chg=False):
    title(d,"NUESTRO CEREBRO" if not chg else "CAMBIAR ESO",150,"diseñado para una vida limitada" if not chg else "transformaría todo")
    b=Image.new("RGBA",(540,960),(0,0,0,0));bd=ImageDraw.Draw(b);brain(bd,270,440,150,t,GR if not chg else WH);d._image.alpha_composite(b)
    y=GY-10;d.line([(40,y),(500,y)],fill=(255,255,255,120),width=6);L=min(1,lt/3)*380;d.line([(40,y),(40+L,y)],fill=GR+(255,),width=8)
    if not chg:d.line([(440,y-36),(440,y+4)],fill=WH+(255,),width=4);d.polygon([(440,y-36),(470,y-26),(440,y-16)],fill=(255,170,60,255));text_c(d,(440,y+22),"FIN",F("ExtraBold",14),WH)
    else:
        for j in range(3):p=(lt*1.2+j*.33)%1;d.arc([270-190-p*30,440-150-p*30,270+190+p*30,440+150+p*30],200+j*40,260+j*40,fill=GR+(int(255*(1-p)),),width=5)
def sc_glass(d,lt,t):
    title(d,"UNA VIDA LIMITADA",150);ground(d);hourglass(d,270,440,75,min(.95,lt/3.5),WH);text_c(d,(270,GY-30),"el tiempo se acaba",F("Medium",20),LIGHT)
    blob(d,100,GY-58*1.1,1.1,mood="wow",look=1);blob(d,440,GY-58*1.1,1.1,mood="neutral",look=-1,col=WH)
def sc_chg(d,lt,t):sc_brain(d,lt,t,True)
def sc_fork(d,lt,t):
    title(d,"DECIDIR",150);ground(d)
    d.polygon([(250,GY),(290,GY),(300,500),(240,500)],fill=(255,255,255,70));d.polygon([(240,500),(300,500),(480,350),(430,340)],fill=(255,255,255,70));d.polygon([(240,500),(300,500),(110,350),(60,340)],fill=(255,255,255,70))
    p=ease((lt-1.0)/1.2);d.line([(270,GY),(270,500)],fill=GR+(255,),width=7)
    d.line([(270,500),(lerp(270,455,p),lerp(500,345,p))],fill=GR+(255,),width=7)
    for sx,lab in((70,"¿A?"),(470,"¿B?")):rr(d,[sx-30,310,sx+30,342],12,fill=WH+(240,));text_c(d,(sx,326),lab,F("ExtraBold",16),NAVY)
    blob(d,270,GY-58*1.0-30*min(1,lt/1.2)*0,1.0,walk=lt*8 if lt<1.0 else None,mood="neutral",look=math.sin(lt*3))
def sc_link(d,lt,t):
    title(d,"RELACIONARNOS",150);ground(d)
    blob(d,150,GY-58*1.4,1.4,arm=abs(math.sin(lt*4)),look=1);blob(d,390,GY-58*1.4,1.4,col=WH,arm=abs(math.sin(lt*4+1)),look=-1)
    for j in range(5):
        p=(lt*.6+j*.2)%1;x=270+math.sin(p*7+j)*30;y=480-p*190;s=10+6*math.sin(j);d.polygon([(x,y+s),(x-s,y-s*.2),(x-s*.5,y-s),(x,y-s*.4),(x+s*.5,y-s),(x+s,y-s*.2)],fill=(255,90,130,int(255*(1-p))))
    d.line([(190,500),(350,500)],fill=GR+(255,),width=5)
def sc_smile(d,lt,t):
    title(d,"SER FELICES",150);ground(d);confetti(d,lt,34,9)
    sx,sy=410,330;d.ellipse([sx-50,sy-50,sx+50,sy+50],fill=(255,214,90,255))
    for k in range(10):a=k/10*2*math.pi+lt;d.line([(sx+math.cos(a)*62,sy+math.sin(a)*62),(sx+math.cos(a)*82,sy+math.sin(a)*82)],fill=(255,214,90,255),width=5)
    blob(d,200,GY-58*1.5-abs(math.sin(lt*5))*50,1.5,arm=1.0)
def sc_cal(d,lt,t):
    title(d,"TODA LA ETERNIDAD",150,"para hacer cualquier cosa")
    for j in range(6):
        p=lt*1.2-j*.3
        if p<0:continue
        x=270+(j%2-.5)*70;y=GY-120-j*8+(0 if p<1 else (p-1)*900);ang=(p-1)*50 if p>1 else 0
        d.rounded_rectangle([x-90,y-75,x+90,y+75],12,fill=(255,255,255,245-j*10));d.rectangle([x-90,y-75,x+90,y-40],fill=BLU+(255,));text_c(d,(x,y-58),"MAÑANA",F("SemiBold",15),WH);text_c(d,(x,y+12),f"{j+1}",F("ExtraBold",64),NAVY)
def sc_why(d,lt,t):
    title(d,"¿QUÉ RAZONES",150);title(d,"TENDRÍAS PARA HACERLO HOY?",190,col=GR,size=26);ground(d)
    d.rounded_rectangle([110,GY-90,430,GY-10],28,fill=(250,252,255,255));d.rounded_rectangle([90,GY-60,140,GY],20,fill=(220,230,250,255));d.rounded_rectangle([400,GY-60,450,GY],20,fill=(220,230,250,255))
    blob(d,270,GY-100,1.1,mood="neutral",look=math.sin(lt*1.5))
    k=pop(lt,.3);d.ellipse([300,300,500,420],fill=WH+(int(245*min(1,k)),));d.ellipse([285,430,305,450],fill=WH+(200,));d.ellipse([265,460,277,472],fill=WH+(200,))
    text_c(d,(400,360),"mañana…",F("ExtraBold",int(24*k)+1),NAVY)
def sc_para(d,lt,t):
    title(d,"LA GRAN PARADOJA",150,"de la inmortalidad");ground(d)
    tilt=math.sin(min(lt,2.2)*1.5)*22;cx,cy=270,450;d.line([(cx,cy-20),(cx,GY)],fill=WH+(255,),width=8);d.polygon([(cx-55,GY),(cx+55,GY),(cx,GY-40)],fill=WH+(255,))
    d.line([(cx-150,cy-tilt),(cx+150,cy+tilt)],fill=WH+(255,),width=9)
    for sg,lab,c in((-1,"tiempo ∞" if False else "tiempo",GR),(1,"ganas",WH)):
        yy=cy+sg*tilt;x=cx+sg*150;d.line([(x,yy),(x,yy+50)],fill=WH+(255,),width=3);rr(d,[x-62,yy+50,x+62,yy+96],14,fill=c+(255,));text_c(d,(x,yy+73),lab,F("ExtraBold",18),NAVY)
def sc_drain(d,lt,t):
    title(d,"TIEMPO INFINITO",150,"¿y las ganas?");ground(d);p=ease(lt/4)
    cx,cy=270,430;d.rounded_rectangle([cx-125,cy-65,cx+125,cy+65],18,outline=WH+(255,),width=9);d.rectangle([cx+125,cy-24,cx+145,cy+24],fill=WH+(255,))
    w=242*(1-p)
    if w>4:d.rounded_rectangle([cx-121,cy-61,cx-121+w,cy+61],14,fill=(GR if p<.55 else (255,170,60) if p<.85 else (255,90,90))+(255,))
    text_c(d,(cx,cy-95),f"ganas: {int(100*(1-p))}%",F("ExtraBold",30),WH)
    blob(d,270,GY-58*1.1,1.1,mood="happy" if p<.4 else "neutral" if p<.8 else "sad")
def sc_end(d,lt,t):
    title(d,"…SE NOS QUITAN LAS GANAS",160,size=28);ground(d)
    d.ellipse([60,260,140,340],fill=(250,252,255,255));d.ellipse([86,252,150,330],fill=(8,48,135,255))
    d.rounded_rectangle([90,GY-62,450,GY-14],24,fill=(250,252,255,255));blob(d,270,GY-58*1.0-4,1.0,mood="sad")
    for j in range(3):
        a=(lt*.8+j*.33)%1;text_c(d,(340+a*60,GY-130-a*130),"z",F("ExtraBold",int(26+j*10)),WH+(int(255*(1-a)),))
def _f(k,txt):return lambda d,l,t:icon_scene(d,l,k,txt,t)
SCN={"age":sc_age,"forever":sc_forever,"ai":sc_ai,"helix":sc_helix,"sci":sc_sci,"life":sc_life,"clock":sc_clock,"c200":sc_200,"solved":sc_solved,"but":sc_but,"brain":sc_brain,"glass":sc_glass,"chg":sc_chg,
 "fork":sc_fork,"link":sc_link,"smile":sc_smile,"cal":sc_cal,"why":sc_why,"para":sc_para,"drain":sc_drain,"end":sc_end}
