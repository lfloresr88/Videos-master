import math,numpy as np,cv2
from PIL import Image,ImageDraw
from render import *
CY=460;NAVY=(5,40,110);BLU=(15,105,247);DK=(25,78,142)
def stars(d,t):
    rng=np.random.RandomState(5)
    for k in range(60):
        x=rng.uniform(0,540);y=rng.uniform(0,640);r=rng.uniform(1,2.4)*(0.7+0.3*math.sin(t*2+k));d.ellipse([x-r,y-r,x+r,y+r],fill=(255,255,255,int(rng.uniform(90,220))))
def bg(t):
    img=grad_bg((12,70,215),(6,40,115)).convert("RGBA");d=ImageDraw.Draw(img,"RGBA");stars(d,t)
    d.ellipse([360,40,620,300],fill=(25,95,225,110))
    d.polygon([(0,700),(70,640),(140,690),(230,630),(330,695),(430,640),(540,690),(540,960),(0,960)],fill=(10,52,150,255))
    d.polygon([(0,760),(120,720),(260,770),(400,715),(540,760),(540,960),(0,960)],fill=(7,42,120,255))
    return img
def blob(d,x,y,s=1.0,col=GR,age=0,mood="happy",arm=None):
    d.rounded_rectangle([x-22*s,y-28*s,x+22*s,y+44*s],int(18*s),fill=col)
    d.rounded_rectangle([x-16*s,y+40*s,x-3*s,y+58*s],4,fill=(10,40,100));d.rounded_rectangle([x+3*s,y+40*s,x+16*s,y+58*s],4,fill=(10,40,100))
    d.ellipse([x-26*s,y-84*s,x+26*s,y-32*s],fill=(240,246,255))
    if age:
        d.arc([x-26*s,y-86*s,x+26*s,y-48*s],190,350,fill=(200,205,215),width=int(7*s))
        for k in range(2):d.line([(x-10*s,y-70*s+k*5*s),(x-3*s,y-70*s+k*5*s)],fill=(160,170,190),width=2)
        d.line([(x+30*s,y-10*s),(x+30*s,y+55*s)],fill=(255,255,255),width=int(4*s));d.arc([x+22*s,y-20*s,x+38*s,y-2*s],180,360,fill=(255,255,255),width=int(4*s))
    e=3.2*s
    d.ellipse([x-12*s-e,y-60*s-e,x-12*s+e,y-60*s+e],fill=(15,40,90));d.ellipse([x+12*s-e,y-60*s-e,x+12*s+e,y-60*s+e],fill=(15,40,90))
    if mood=="happy":d.arc([x-9*s,y-56*s,x+9*s,y-42*s],10,170,fill=(15,40,90),width=2)
    elif mood=="sad":d.arc([x-9*s,y-48*s,x+9*s,y-36*s],190,350,fill=(15,40,90),width=2)
    else:d.line([(x-7*s,y-46*s),(x+7*s,y-46*s)],fill=(15,40,90),width=2)
    if arm is not None:
        d.line([(x+20*s,y-12*s),(x+44*s,y-12*s-arm*30*s)],fill=col,width=int(9*s))
def pop(lt,d0=0.0):  # overshoot scale 0..1
    x=max(0,min(1,(lt-d0)/.35));return 1-(1-x)**3*math.cos(x*math.pi*1.2) if x<1 else 1.0
def title(d,txt,y=170,sub=None,col=WH):
    f=F("ExtraBold",30)
    text_c(d,(270,y),txt,f,col,stroke=0)
    if sub:text_c(d,(270,y+36),sub,F("Medium",17),(190,215,255))
def label(d,txt):
    f=F("SemiBold",14);w=tw(d,txt,f)+26;rr(d,[270-w/2,722,270+w/2,750],14,fill=(5,30,90,200),outline=GR,w=1);text_c(d,(270,736),txt,f,WH)
def sc_age(d,lt,t):
    title(d,"¿Y SI DEJÁRAMOS",170);title(d,"DE ENVEJECER?",212,col=GR)
    for j in range(4):
        a=pop(lt,j*.55);x=95+j*117;blob(d,x,CY+30,1.0*a,GR if j<3 else (150,220,255),age=1 if j>=2 else 0)
        text_c(d,(x,CY+120),f"{20+j*20 if j<3 else 80}",F("ExtraBold",24),WH)
    lemniscate(d,270,570,70,ease((lt-2.4)/1.5),GR,6) if lt>2.4 else None
def sc_forever(d,lt,t):
    title(d,"VIVIR PARA SIEMPRE",180,"¿realmente quisiéramos?")
    lemniscate(d,270,CY+20,175,1,(255,255,255,70),12)
    a=lt*1.3;th=a;s=math.sin(th);c=math.cos(th);den=1+s*s;x=270+175*c/den;y=CY+20+175*s*c/den;blob(d,x,y-10,.55)
def sc_ai(d,lt,t):
    title(d,"LA INTELIGENCIA ARTIFICIAL",150)
    cx,cy=270,CY+10;r=pop(lt)*70;d.rounded_rectangle([cx-r,cy-r,cx+r,cy+r],18,fill=(255,255,255,235),outline=GR,width=4)
    text_c(d,(cx,cy),"IA",F("ExtraBold",int(50*pop(lt)+1)),NAVY)
    for j in range(8):
        for sgn in(-1,1):
            x=cx+sgn*(r+8);y=cy-r+10+j*(2*r-20)/7;d.line([(x,y),(x+sgn*(40+(j%3)*18),y)],fill=GR,width=3);d.ellipse([x+sgn*(40+(j%3)*18)-5,y-5,x+sgn*(40+(j%3)*18)+5,y+5],fill=GR)
    for j in range(6):
        p=(lt*1.2+j*.17)%1;d.ellipse([cx-r-60+p*(2*r+120)-4,cy+r+40-4,cx-r-60+p*(2*r+120)+4,cy+r+40+4],fill=GR)
def sc_helix(d,lt,t):
    title(d,"ENVEJECIMIENTO CELULAR",150);helix(d,270,CY+10,150,70,lt*1.2)
def sc_sci(d,lt,t):
    title(d,"LA CIENCIA INVESTIGA",150)
    blob(d,200,CY+60,1.5,col=WH)
    d.rectangle([166,CY-6,234,CY+16],fill=(255,255,255,0))
    fx,fy=330,CY+30;d.polygon([(fx-14,fy-70),(fx+14,fy-70),(fx+14,fy-35),(fx+46,fy+40),(fx-46,fy+40),(fx-14,fy-35)],outline=WH,width=4)
    d.polygon([(fx-30,fy+10),(fx+30,fy+10),(fx+46,fy+40),(fx-46,fy+40)],fill=GR)
    for j in range(4):
        p=(lt*.9+j*.25)%1;d.ellipse([fx-10+math.sin(p*8+j)*8-5,fy-p*90-5,fx-10+math.sin(p*8+j)*8+5,fy-p*90+5],fill=GR)
def sc_life(d,lt,t):
    title(d,"PROLONGAR LA VIDA",160,"más años, más tiempo")
    y=CY+10;rr(d,[50,y,490,y+38],19,fill=(255,255,255,40));L=ease(lt/2.2);rr(d,[50,y,50+max(38,330*(.5+.5*L)),y+38],19,fill=GR)
    text_c(d,(70,y+19),"80",F("ExtraBold",18),NAVY,anchor="lm");text_c(d,(440,y-22),"120 · 150 · ∞" if False else "…más",F("SemiBold",18),WH,anchor="rm")
    blob(d,50+max(38,330*(.5+.5*L))-10,y-45,.6)
def sc_clock(d,lt,t):
    title(d,"DETENER EL ENVEJECIMIENTO",150)
    cx,cy=270,CY+10;frz=min(lt,1.6);r=110;d.ellipse([cx-r,cy-r,cx+r,cy+r],fill=(255,255,255,235),outline=GR,width=8)
    for k in range(12):
        a=k/12*2*math.pi;d.line([(cx+math.sin(a)*(r-10),cy-math.cos(a)*(r-10)),(cx+math.sin(a)*(r-24),cy-math.cos(a)*(r-24))],fill=NAVY,width=4)
    a=frz*6;d.line([(cx,cy),(cx+math.sin(a)*(r-28),cy-math.cos(a)*(r-28))],fill=BLU,width=7);a2=frz*.5;d.line([(cx,cy),(cx+math.sin(a2)*55,cy-math.cos(a2)*55)],fill=NAVY,width=9)
    if lt>1.6:
        k=pop(lt,1.6);rr(d,[cx-85*k,cy+r+22,cx+85*k,cy+r+68],14,fill=GR);text_c(d,(cx,cy+r+45),"STOP",F("ExtraBold",int(30*k)+1),NAVY)
def sc_200(d,lt,t):
    title(d,"200 AÑOS CUMPLIDOS",150)
    n=int(30+170*ease(lt/1.6));d.rounded_rectangle([60,200,270,340],18,fill=(255,255,255,240))
    d.rectangle([60,200,270,235],fill=BLU);text_c(d,(165,218),"CUMPLEAÑOS",F("SemiBold",14),WH);text_c(d,(165,285),f"{n}",F("ExtraBold",64),NAVY)
    a=pop(lt,.8);blob(d,375,CY+10,1.5*a)
    text_c(d,(375,CY+135),"cuerpo de 30",F("SemiBold",18),WH);rr(d,[300,CY+160,450,CY+182],11,fill=(255,255,255,50));rr(d,[300,CY+160,300+150*ease((lt-1)/1.0),CY+182],11,fill=GR)
    text_c(d,(375,CY+205),"energía de 30",F("SemiBold",18),WH)
def sc_solved(d,lt,t):
    title(d,"UNO DE LOS GRANDES",150);title(d,"PROBLEMAS RESUELTOS",190,col=GR)
    r=pop(lt)*70;d.ellipse([270-r,CY-r-10,270+r,CY+r-10],fill=GR)
    if lt>.3:d.line([(270-30,CY-6),(270-8,CY+20),(270+36,CY-34)],fill=NAVY,width=14,joint="curve")
    for j in range(6):blob(d,70+j*80,CY+160+(j%2)*10,.7,col=[GR,(255,255,255),BLU][j%3],arm=abs(math.sin(lt*5+j)))
def sc_but(d,lt,t):
    title(d,"PERO HAY ALGO",160,"que no estamos tomando en cuenta")
    r=70;cx,cy=250,CY+10;d.ellipse([cx-r,cy-r,cx+r,cy+r],outline=WH,width=12);d.line([(cx+r*.7,cy+r*.7),(cx+r*.7+60,cy+r*.7+60)],fill=WH,width=18)
    text_c(d,(cx,cy),"?",F("ExtraBold",int(80*pop(lt))+1),GR)
def sc_brain(d,lt,t):
    title(d,"NUESTRO CEREBRO",150,"se desarrolló en un mundo limitado")
    b=Image.new("RGBA",(540,960),(0,0,0,0));brain(ImageDraw.Draw(b),210,CY+10,115,t,GR);d._image.alpha_composite(b)
    hourglass(d,420,CY+10,34,min(.95,lt/5),WH)
def sc_glass(d,lt,t):
    title(d,"UNA VIDA LIMITADA",160);hourglass(d,270,CY+30,70,min(.95,lt/3.5),WH)
    text_c(d,(270,CY+175),"el tiempo se acaba",F("Medium",20),(190,215,255))
def icon_scene(d,lt,k,txt,t_):
    title(d,txt,160);cx,cy=270,CY+20;r=100*pop(lt)
    d.ellipse([cx-r,cy-r,cx+r,cy+r],fill=(255,255,255,235),outline=GR,width=8)
    if r<20:return
    s=r/100
    if k=="fork":
        d.line([(cx,cy+60*s),(cx,cy-5*s)],fill=NAVY,width=int(12*s));d.line([(cx,cy-5*s),(cx-50*s,cy-55*s)],fill=NAVY,width=int(12*s));d.line([(cx,cy-5*s),(cx+50*s,cy-55*s)],fill=BLU,width=int(12*s))
    if k=="link":
        d.ellipse([cx-65*s,cy-30*s,cx-5*s,cy+30*s],outline=NAVY,width=int(12*s));d.ellipse([cx+5*s,cy-30*s,cx+65*s,cy+30*s],outline=BLU,width=int(12*s))
        blob(d,cx-60,cy+135,.6);blob(d,cx+60,cy+135,.6,col=WH)
    if k=="smile":
        d.ellipse([cx-55*s,cy-55*s,cx+55*s,cy+55*s],fill=(255,214,90));d.arc([cx-30*s,cy-20*s,cx+30*s,cy+35*s],10,170,fill=NAVY,width=int(7*s))
        d.ellipse([cx-24*s,cy-26*s,cx-12*s,cy-12*s],fill=NAVY);d.ellipse([cx+12*s,cy-26*s,cx+24*s,cy-12*s],fill=NAVY)
def sc_cal(d,lt,t):
    title(d,"TODA LA ETERNIDAD",150,"para hacer cualquier cosa")
    for j in range(5):
        p=(lt*1.5-j*.35);
        if p<0:continue
        x=270+j*10-20;y=CY-40+j*8+(0 if p<1 else (p-1)*600)
        d.rounded_rectangle([x-110,y-90,x+110,y+90],14,fill=(255,255,255,240-j*8));d.rectangle([x-110,y-90,x+110,y-50],fill=BLU);text_c(d,(x,y-70),"MAÑANA",F("SemiBold",16),WH);text_c(d,(x,y+10),f"{j+1}",F("ExtraBold",70),NAVY)
def sc_why(d,lt,t):
    title(d,"¿QUÉ RAZONES",150);title(d,"TENDRÍAS PARA HACERLO HOY?",190,col=GR)
    d.rounded_rectangle([120,CY+20,420,CY+110],30,fill=(255,255,255,235));d.rounded_rectangle([100,CY+70,150,CY+140],20,fill=(220,230,250));d.rounded_rectangle([390,CY+70,440,CY+140],20,fill=(220,230,250))
    blob(d,270,CY+30,1.1,mood="neutral");
    for j in range(3):
        a=pop(lt,j*.5);rr(d,[330+j*18,CY-120-j*34,330+j*18+60,CY-120-j*34+28],14,fill=(255,255,255,int(220*a)));text_c(d,(360+j*18,CY-106-j*34),"…" if j<2 else "mañana",F("SemiBold",13),NAVY)
def sc_para(d,lt,t):
    title(d,"LA GRAN PARADOJA",150,"de la inmortalidad")
    tilt=math.sin(min(lt,2)*1.5)*10;cx,cy=270,CY+20
    d.line([(cx,cy-20),(cx,cy+120)],fill=WH,width=8);d.polygon([(cx-45,cy+120),(cx+45,cy+120),(cx,cy+90)],fill=WH)
    d.line([(cx-130,cy-tilt),(cx+130,cy+tilt)],fill=WH,width=8)
    rr(d,[cx-170,cy-tilt+20,cx-90,cy-tilt+70],12,fill=GR);text_c(d,(cx-130,cy-tilt+45),"∞" if False else "tiempo",F("SemiBold",15),NAVY)
    rr(d,[cx+90,cy+tilt+20,cx+170,cy+tilt+70],12,fill=(255,255,255,235));text_c(d,(cx+130,cy+tilt+45),"ganas",F("SemiBold",15),NAVY)
def sc_drain(d,lt,t):
    title(d,"TIEMPO INFINITO",150,"¿y las ganas?");p=ease(lt/4)
    cx,cy=270,CY+10;d.rounded_rectangle([cx-120,cy-60,cx+120,cy+60],16,outline=WH,width=8);d.rectangle([cx+120,cy-22,cx+138,cy+22],fill=WH)
    w=236*(1-p)
    if w>4:d.rounded_rectangle([cx-116,cy-56,cx-116+w,cy+56],12,fill=GR if p<.7 else (255,170,60))
    text_c(d,(cx,cy+105),f"ganas: {int(100*(1-p))}%",F("ExtraBold",30),WH)
def sc_end(d,lt,t):
    title(d,"…SE NOS QUITAN",150);title(d,"LAS GANAS",190,col=GR)
    blob(d,270,CY+30,1.4,mood="sad");
    for j in range(3):
        a=(lt*.9+j*.33)%1;text_c(d,(330+a*50,CY-70-a*100),"z",F("ExtraBold",int(24+j*8)),(255,255,255,int(255*(1-a))))
SCN={"age":sc_age,"forever":sc_forever,"ai":sc_ai,"helix":sc_helix,"sci":sc_sci,"life":sc_life,"clock":sc_clock,"c200":sc_200,"solved":sc_solved,"but":sc_but,"brain":sc_brain,"glass":sc_glass,
 "fork":lambda d,l,t:icon_scene(d,l,"fork","DECIDIR",t),"link":lambda d,l,t:icon_scene(d,l,"link","RELACIONARNOS",t),"smile":lambda d,l,t:icon_scene(d,l,"smile","SER FELICES",t),
 "cal":sc_cal,"why":sc_why,"para":sc_para,"drain":sc_drain,"end":sc_end}
LBL={"age":"ENVEJECER","forever":"INMORTALIDAD","ai":"INTELIGENCIA ARTIFICIAL","helix":"ENVEJECIMIENTO CELULAR","sci":"CIENCIA","life":"PROLONGAR LA VIDA","clock":"DETENER EL TIEMPO","c200":"200 AÑOS · CUERPO DE 30","solved":"¿PROBLEMA RESUELTO?","but":"¿QUÉ FALTA?","brain":"NUESTRO CEREBRO","glass":"VIDA LIMITADA","fork":"DECISIONES","link":"RELACIONES","smile":"FELICIDAD","cal":"ETERNIDAD","why":"¿POR QUÉ HOY?","para":"PARADOJA","drain":"TIEMPO INFINITO","end":"SIN GANAS"}
