import sys,os,json,math,subprocess,re,cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
W_,H_=540,960
WORK=os.environ.get("WORK","/tmp/claude-0/s/842344558787/scratchpad/v")
B1=(15,105,247);B2=(25,78,142);NV=(5,57,140);NV0=(12,65,203);GR=(32,225,158);WH=(255,255,255)
def F(n,s):return ImageFont.truetype(f"/root/.fonts/Poppins-{n}.ttf",s)
FIX={"Leavitt":"Libet","IV":"libre","hacerla":"hacerlo","descuenta,":"des cuenta,","descuenta":"des cuenta"}
def norm(w):return re.sub(r"[^\wáéíóúñ]","",w.lower())
def words(i):
    out=[]
    for s in json.load(open(f"{WORK}/c{i}.json")):
        for w,a,b in s["w"]:
            w=w.strip();w=FIX.get(w,w)
            if w:out.append([w,a,b])
    # nunca dejar que una palabra se solape con la siguiente
    for k in range(len(out)-1): out[k][2]=min(out[k][2],out[k+1][1])
    if i==2:  # "libre albedrío" mal transcrito
        for k,w in enumerate(out):
            if norm(w[0])=="libre" and k+1<len(out) and norm(out[k+1][0]) in("albedrío","albedrio"):pass
    return out
def when(ws,word,after=0,nth=1):
    c=0
    for w,a,b in ws:
        if a>=after and norm(w)==norm(word):
            c+=1
            if c==nth:return a
    raise KeyError(word)
def chunks(ws,maxw=3,maxc=16):
    ch=[];cur=[]
    for w in ws:
        if cur and (len(cur)>=maxw or len(" ".join(x[0] for x in cur+[w]))>maxc or cur[-1][0][-1] in ".,?¿!:"):
            ch.append(cur);cur=[]
        cur.append(w)
    if cur:ch.append(cur)
    return ch
def ease(x):x=max(0,min(1,x));return x*x*(3-2*x)
def lerp(a,b,x):return a+(b-a)*x
def tw(d,t,f):return d.textlength(t,font=f)
def text_c(d,xy,t,f,fill=WH,anchor="mm",stroke=0,sc=(0,0,0)):
    d.text(xy,t,font=f,fill=fill,anchor=anchor,stroke_width=stroke,stroke_fill=sc)
def subs(d,ws,t,y=672,size=36,hi=GR,k=1):
    cur=None
    for ch in CH:
        if ch[0][1]-0.05<=t<(ch[-1][2]+0.35):cur=ch
    if not cur:return
    f=F("ExtraBold",int(size*k));txt=[w[0].upper() if False else w[0] for w in cur]
    full=" ".join(txt);tot=tw(d,full,f);x=W_*k/2-tot/2
    for w in cur:
        wd=tw(d,w[0]+" ",f);col=hi if w[1]<=t<w[2]+0.06 else WH
        d.text((x,y*k),w[0],font=f,fill=col,anchor="lm",stroke_width=int(5*k),stroke_fill=(5,25,70));x+=wd
def grad_bg(c0,c1):
    a=np.zeros((H_,W_,3),np.uint8)
    for y in range(H_):
        k=y/H_;a[y,:]=[int(lerp(c0[j],c1[j],k)) for j in range(3)]
    return Image.fromarray(a)
def rr(d,box,r,fill=None,outline=None,w=1):d.rounded_rectangle(box,r,fill=fill,outline=outline,width=w)
def paste_round(img,crop,box,r):
    x0,y0,x1,y1=[int(v) for v in box];c=Image.fromarray(cv2.cvtColor(cv2.resize(crop,(x1-x0,y1-y0),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2RGB))
    m=Image.new("L",c.size,0);ImageDraw.Draw(m).rounded_rectangle([0,0,c.size[0]-1,c.size[1]-1],r,fill=255);img.paste(c,(x0,y0),m)
def lemniscate(d,cx,cy,a,prog,col,w=8):
    pts=[]
    for k in range(int(240*prog)+1):
        th=k/240*2*math.pi;s=math.sin(th);c=math.cos(th);den=1+s*s
        pts.append((cx+a*c/den,cy+a*s*c/den))
    if len(pts)>1:d.line(pts,fill=col,width=w,joint="curve")
def clock(d,cx,cy,r,t,col=WH):
    d.ellipse([cx-r,cy-r,cx+r,cy+r],outline=col,width=6)
    for k in range(12):
        a=k/12*2*math.pi;d.line([(cx+math.sin(a)*(r-6),cy-math.cos(a)*(r-6)),(cx+math.sin(a)*(r-16),cy-math.cos(a)*(r-16))],fill=col,width=3)
    a=t*2*math.pi/2;d.line([(cx,cy),(cx+math.sin(a)*(r-18),cy-math.cos(a)*(r-18))],fill=GR,width=6)
    a=t*2*math.pi/12;d.line([(cx,cy),(cx+math.sin(a)*(r*.55),cy-math.cos(a)*(r*.55))],fill=col,width=7)
    d.ellipse([cx-6,cy-6,cx+6,cy+6],fill=col)
def brain(d,cx,cy,s,t,col=GR):
    rng=np.random.RandomState(7);pts=[(cx+rng.uniform(-1,1)*s*1.0,cy+rng.uniform(-1,1)*s*.7) for _ in range(22)]
    pts=[(x+math.sin(t*1.5+k)*4,y+math.cos(t*1.2+k*2)*4) for k,(x,y) in enumerate(pts)]
    for a in range(len(pts)):
        for b in range(a+1,len(pts)):
            dd=math.hypot(pts[a][0]-pts[b][0],pts[a][1]-pts[b][1])
            if dd<s*.62:d.line([pts[a],pts[b]],fill=(32,225,158,int(200*(1-dd/(s*.62)))),width=2)
    for k,(x,y) in enumerate(pts):
        r=4+2*math.sin(t*3+k);d.ellipse([x-r,y-r,x+r,y+r],fill=col)
def chip(d,x,y,t,f,fill=GR,tc=NV,pad=16,h=44):
    w=tw(d,t,f)+pad*2;rr(d,[x,y,x+w,y+h],h//2,fill=fill);d.text((x+pad,y+h/2),t,font=f,fill=tc,anchor="lm");return w
def tag(d,txt):
    f=F("Medium",13);w=tw(d,txt,f)+20;rr(d,[10,12,10+w,36],12,fill=(0,0,0,150));d.text((20,24),txt,font=f,fill=WH,anchor="lm")
EV=[]
def sfx(t,k):EV.append((t,k))
# ---------------- estilos ----------------
def styleA(t,frame,ws,S):   # V1: pantalla dividida con animaciones
    img=grad_bg(NV0,(5,45,115)).convert("RGBA");d=ImageDraw.Draw(img,"RGBA")
    d.ellipse([-120,-120,160,160],fill=(32,225,158,40));d.ellipse([400,780,700,1080],fill=(15,105,247,90))
    paste_round(img,frame[210:545],[20,92,520,402],26)
    rr(d,[20,92,520,402],26,outline=GR,w=3)
    # panel animado
    px0,py0,px1,py1=20,414,520,614;rr(d,[px0,py0,px1,py1],26,fill=(255,255,255,235))
    sc=S["scene"](t);k=sc[0];lt=t-sc[1];cx=270;cy=514;BL=(15,105,247);DK=(25,78,142)
    f1=F("ExtraBold",30);f2=F("SemiBold",17);f3=F("Medium",16)
    if k=="inf":
        lemniscate(d,cx,cy-8,92,ease(lt/1.6),BL,12);text_c(d,(cx,py1-26),"¿Y si dejáramos de envejecer?",f2,DK)
    elif k=="sci":
        clock(d,cx-110,cy,58,lt*1.4,DK);text_c(d,(cx+70,cy-34),"CIENCIA + IA",f1,DK);text_c(d,(cx+70,cy+8),"entender el envejecimiento",f3,B2)
        chip(d,cx-20,cy+34,"prolongar la vida",F("SemiBold",15),fill=BL,tc=WH,h=32)
    elif k=="age":
        n=int(200*ease(lt/2.2));text_c(d,(cx-130,cy-30),f"{n}",F("ExtraBold",64),DK);text_c(d,(cx-130,cy+22),"años cumplidos",f3,B2)
        bw=ease(lt/1.2)*130;rr(d,[cx+10,cy-40,cx+10+130,cy-12],14,fill=(220,230,245));rr(d,[cx+10,cy-40,cx+10+max(14,bw),cy-12],14,fill=BL)
        text_c(d,(cx+75,cy+6),"cuerpo de 30",f3,DK);text_c(d,(cx+75,cy+34),"energía de 30",f3,DK)
    elif k=="solved":
        r=60*ease(lt/.5);d.ellipse([cx-r,cy-r-8,cx+r,cy+r-8],fill=BL)
        if lt>.35:d.line([(cx-26,cy-6),(cx-6,cy+16),(cx+30,cy-32)],fill=WH,width=12,joint="curve")
        text_c(d,(cx,py1-22),"¿problema resuelto?",f2,DK)
    elif k=="brain":
        b=Image.new("RGBA",img.size,(0,0,0,0));bd=ImageDraw.Draw(b);brain(bd,cx-70,cy-6,70,lt,col=BL)
        img.alpha_composite(b);d=ImageDraw.Draw(img,"RGBA")
        text_c(d,(cx+120,cy-24),"cerebro",f1,DK);text_c(d,(cx+120,cy+12),"diseñado para",f3,B2);text_c(d,(cx+120,cy+36),"vida limitada",F("SemiBold",18),DK)
    elif k=="dec":
        for j,(tx) in enumerate(["decidir","relacionarnos","ser felices"]):
            a=ease((lt-j*.7)/.4)
            if a>0:chip(d,cx-100+(1-a)*60,cy-66+j*50,tx,F("SemiBold",19),fill=BL if j!=1 else DK,tc=WH,h=40)
    elif k=="eter":
        y=cy;d.line([(40,y),(500,y)],fill=(190,205,230),width=6)
        L=ease(lt/2.5)*460
        d.line([(40,y),(40+L,y)],fill=BL,width=10)
        for j in range(0,int(L//46)+1):d.ellipse([40+j*46-5,y-5,40+j*46+5,y+5],fill=DK)
        text_c(d,(cx,cy-52),"tiempo infinito",f1,DK);text_c(d,(cx,cy+44),"¿para qué hacer algo hoy?",f2,B2)
    elif k=="end":
        lemniscate(d,cx,cy-6,70,1,BL,10);text_c(d,(cx,cy+66),"...se nos quitan las ganas",f2,DK)
    # estrella/gancho top-left badge
    tag(d,"MAQUETA · A · Pantalla dividida")
    return img
def styleB(t,frame,ws,S):  # V2: cámara en círculo sobre animación
    img=grad_bg((8,40,110),(4,25,75)).convert("RGBA")
    layer=Image.new("RGBA",img.size,(0,0,0,0));ld=ImageDraw.Draw(layer)
    brain(ld,270,250,230,t*.6,col=(32,225,158,120));img.alpha_composite(layer);d=ImageDraw.Draw(img,"RGBA")
    # cámara: full -> círculo -> full
    D=S["dur"];s=ease((t-S["a"])/.7)-ease((t-(D-S["b"]))/.7)  # 0 grande, 1 círculo
    cxs,cys=lerp(270,270,s),lerp(480,560,s);r=lerp(700,118,s)
    sq=frame[int(.38*960-190):int(.38*960+190),80:460]
    side=int(2*min(r,700));big=cv2.resize(frame,(540,960)) if s<.02 else None
    if s<.98:
        # recorte progresivo desde fullscreen hacia cuadrado
        x0=int(lerp(0,80,s));x1=int(lerp(540,460,s));y0=int(lerp(0,.38*960-190,s));y1=int(lerp(960,.38*960+190,s))
        c=frame[y0:y1,x0:x1]
    else:c=sq
    R=int(min(r,700));S2=2*R
    mask=Image.new("L",(540,960),0);md=ImageDraw.Draw(mask)
    if s<.98:md.ellipse([cxs-R,cys-R,cxs+R,cys+R],fill=255)
    else:md.ellipse([cxs-R,cys-R,cxs+R,cys+R],fill=255)
    cam=Image.new("RGB",(540,960),(0,0,0))
    cw=cv2.resize(c,(max(2,min(1400,S2)) if s>=.02 else 540,max(2,min(1400,S2)) if s>=.02 else 960),interpolation=cv2.INTER_AREA)
    ci=Image.fromarray(cv2.cvtColor(cw,cv2.COLOR_BGR2RGB))
    if s<.02:cam=ci
    else:cam.paste(ci,(int(cxs-ci.size[0]/2),int(cys-ci.size[1]/2)))
    img.paste(cam,(0,0),mask)
    if s>.5:
        pulse=3+2*math.sin(t*6)*S["vol"](t);d.ellipse([cxs-R-6,cys-R-6,cxs+R+6,cys+R+6],outline=GR,width=int(pulse+3))
    # animación superior
    k,t0=S["scene"](t);lt=t-t0;cx=270;f1=F("ExtraBold",34);f2=F("SemiBold",18);f3=F("Medium",16);a=ease(s)
    if a>.5:
        al=int(255*min(1,(a-.5)*2))
        if k=="q":
            text_c(d,(cx,205),"¿Quién decidió?",F("ExtraBold",44),WH);text_c(d,(cx,260),"antes de que te des cuenta",f2,(190,215,255))
            rr(d,[cx-130,120,cx+130,150],15,fill=GR);text_c(d,(cx,135),"NEUROCIENCIA",F("SemiBold",15),NV)
        elif k=="hand":
            text_c(d,(cx,190),"mueve tu mano",F("ExtraBold",46),WH)
            for j in range(3):
                rr_=40+j*26+(lt*60%26);d.ellipse([cx-rr_,350-rr_*.5,cx+rr_,350+rr_*.5],outline=(32,225,158,int(220-rr_*2)),width=3)
            text_c(d,(cx,255),"¿fuiste tú?",f2,GR)
        elif k=="libet":
            text_c(d,(cx,135),"1983 · Benjamin Libet",F("ExtraBold",30),WH)
            y=230;rr(d,[60,y,480,y+22],11,fill=(255,255,255,40))
            w1=ease(lt/1.5)*250;rr(d,[60,y,60+max(22,w1),y+22],11,fill=GR);text_c(d,(60,y-18),"el cerebro se prepara",f3,GR,anchor="lm")
            y2=300;rr(d,[60,y2,480,y2+22],11,fill=(255,255,255,40))
            w2=ease((lt-1.6)/1.5)*150;
            if w2>0:rr(d,[310,y2,310+max(22,w2),y2+22],11,fill=WH)
            text_c(d,(480,y2-18),"tú te das cuenta",f3,WH,anchor="rm")
        elif k=="free":
            text_c(d,(cx,160),"¿libre albedrío?",F("ExtraBold",40),WH)
            for j,tx in enumerate(["dónde naciste","tus padres","cómo te criaron"]):
                aa=ease((lt-j*.9)/.4)
                if aa>0:chip(d,70+(1-aa)*50,220+j*50,tx,F("SemiBold",19),fill=(255,255,255,235),tc=NV,h=40)
        elif k=="pie":
            r0=75;d.pieslice([cx-r0,215-r0,cx+r0,215+r0],-90,-90+360*ease(lt/1.2)*.5,fill=GR);d.pieslice([cx-r0,215-r0,cx+r0,215+r0],-90+180*ease(lt/1.2),270,fill=(255,255,255,60))
            text_c(d,(cx,330),"¿qué parte eliges?",F("ExtraBold",30),WH)
    tag(d,"MAQUETA · B · Cámara en círculo")
    return img
def styleC(t,frame,ws,S):  # V3: toma completa + tipografía cinética
    img=Image.fromarray(cv2.cvtColor(frame,cv2.COLOR_BGR2RGB)).convert("RGBA")
    ov=Image.new("RGBA",img.size,(0,0,0,0));od=ImageDraw.Draw(ov)
    for y in range(480,960):od.line([(0,y),(540,y)],fill=(5,40,110,int(170*(y-480)/480)))
    for y in range(0,300):od.line([(0,y),(540,y)],fill=(5,40,110,int(110*(1-y/300))))
    img.alpha_composite(ov);d=ImageDraw.Draw(img,"RGBA")
    k,t0=S["scene"](t);lt=t-t0;f=F("ExtraBold",40);x=36
    if k=="quote":
        y=120;
        for j,wd in enumerate(["Somos","lo que hacemos","con lo que","hicieron de","nosotros"]):
            aa=ease((lt-j*.38)/.3);
            if aa>0:
                col=GR if j in(1,) else WH;text_c(d,(x,y+j*54-(1-aa)*18),wd,F("ExtraBold",46),col,anchor="lm",stroke=4,sc=(5,25,70))
    elif k=="chips":
        items=["hablar","expresar cariño","reaccionar","tomar decisiones"];y=130
        for j,it in enumerate(items):
            aa=ease((lt-S["chipt"][j]+S["t0c"])/.35) if False else ease((t-S["chipt"][j])/.35)
            if aa>0:chip(d,x-(1-aa)*80,y+j*58,it,F("SemiBold",24),fill=GR if j%2==0 else (255,255,255,235),tc=NV,h=46)
    elif k=="env":
        y=130
        for j,it in enumerate(["padres","amigos","tu entorno"]):
            aa=ease((t-S["envt"][j])/.35)
            if aa>0:
                w=chip(d,x-(1-aa)*80,y+j*58,it,F("SemiBold",24),fill=(255,255,255,235) if j!=2 else GR,tc=NV,h=46)
        aa=ease((t-S["envt"][2]-0.8)/.6)
        if aa>0:text_c(d,(x,y+3*58+34),"sin darnos cuenta",F("SemiBold",24),WH,anchor="lm",stroke=3,sc=(5,25,70))
    elif k=="end":
        text_c(d,(270,150),"¿Cuánto es entorno",F("ExtraBold",34),WH,stroke=4,sc=(5,25,70));text_c(d,(270,198),"y cuánto eres tú?",F("ExtraBold",34),GR,stroke=4,sc=(5,25,70))
        split=lerp(.5,.5+.12*math.sin(lt*1.3),1)*ease(lt/.8);y=250;rr(d,[60,y,480,y+26],13,fill=(255,255,255,70))
        rr(d,[60,y,60+420*split,y+26],13,fill=GR);text_c(d,(60,y+54),"entorno",F("Medium",16),WH,anchor="lm");text_c(d,(480,y+54),"tú",F("Medium",16),WH,anchor="rm")
    prog=t/S["dur"];d.rectangle([0,0,540*prog,5],fill=GR)
    tag(d,"MAQUETA · C · Tipografía cinética")
    return img

def helix(d,cx,cy,hh,w,t,col1=GR,col2=WH):
    for k in range(0,41):
        y=cy-hh+2*hh*k/40;a=t*2+k*.5;x1=cx+math.sin(a)*w;x2=cx-math.sin(a)*w
        if k%2==0:d.line([(x1,y),(x2,y)],fill=(255,255,255,70),width=2)
        z=math.cos(a);d.ellipse([x1-5-z*2,y-5-z*2,x1+5+z*2,y+5+z*2],fill=col1);d.ellipse([x2-5+z*2,y-5+z*2,x2+5-z*2,y+5-z*2],fill=col2)
def person(d,cx,cy,s,col,old=0):
    d.ellipse([cx-s*.3,cy-s,cx+s*.3,cy-s*.4],fill=col);d.rounded_rectangle([cx-s*.5,cy-s*.32,cx+s*.5,cy+s*.9],int(s*.3),fill=col)
    if old:
        for k in range(3):d.line([(cx-s*.2,cy-s*.78+k*5),(cx+s*.2,cy-s*.78+k*5)],fill=(255,255,255,120),width=2)
def hourglass(d,cx,cy,s,p,col=WH):
    d.polygon([(cx-s,cy-s*1.3),(cx+s,cy-s*1.3),(cx,cy),(cx+s,cy+s*1.3),(cx-s,cy+s*1.3),(cx,cy)],outline=col,width=4)
    h=s*1.2*(1-p);d.polygon([(cx-s*.8*(h/(s*1.2)+.01),cy-s*1.2+(s*1.2-h)),(cx+s*.8*(h/(s*1.2)+.01),cy-s*1.2+(s*1.2-h)),(cx,cy-4)],fill=GR)
    d.polygon([(cx-s*.8*p,cy+s*1.2),(cx+s*.8*p,cy+s*1.2),(cx,cy+s*1.2-s*1.2*p)],fill=GR)
def icon(d,k,cx,cy,r,col=WH):
    d.ellipse([cx-r,cy-r,cx+r,cy+r],fill=(255,255,255,30),outline=GR,width=3)
    if k=="fork":
        d.line([(cx,cy+r*.5),(cx,cy-r*.05)],fill=col,width=5);d.line([(cx,cy-r*.05),(cx-r*.45,cy-r*.5)],fill=col,width=5);d.line([(cx,cy-r*.05),(cx+r*.45,cy-r*.5)],fill=col,width=5)
        for sx in(-1,1):d.ellipse([cx+sx*r*.45-5,cy-r*.5-5,cx+sx*r*.45+5,cy-r*.5+5],fill=GR)
    if k=="link":
        d.ellipse([cx-r*.6,cy-r*.28,cx-r*.1,cy+r*.28],outline=col,width=5);d.ellipse([cx+r*.1,cy-r*.28,cx+r*.6,cy+r*.28],outline=GR,width=5)
    if k=="smile":
        d.ellipse([cx-r*.5,cy-r*.5,cx+r*.5,cy+r*.5],outline=col,width=5);d.arc([cx-r*.28,cy-r*.15,cx+r*.28,cy+r*.3],10,170,fill=GR,width=5)
        d.ellipse([cx-r*.2,cy-r*.22,cx-r*.1,cy-r*.12],fill=col);d.ellipse([cx+r*.1,cy-r*.22,cx+r*.2,cy-r*.12],fill=col)
DKI=(25,78,142)
def scene_canvas(k,lt,t,ws):
    def text_c(d,xy,t_,f,fill=WH,**kw):
        fill={WH:DKI,GR:B1,(190,215,255):(87,87,86)}.get(fill,fill);globals()["text_c"](d,xy,t_,f,fill,**kw)
    c=Image.new("RGBA",(540,440),(0,0,0,0));d=ImageDraw.Draw(c,"RGBA");cx=270;f1=F("ExtraBold",40);f2=F("SemiBold",20);f3=F("Medium",17)
    if k=="inf":
        lemniscate(d,cx,225,130,ease(lt/1.8),GR,14);text_c(d,(cx,360),"¿Y si dejáramos",F("ExtraBold",34));text_c(d,(cx,400),"de envejecer?",F("ExtraBold",34),B1)
        text_c(d,(cx,135),"IMAGINA",F("SemiBold",16),(87,87,86))
    elif k=="forever":
        n=int(ease(lt/1.2)*99);text_c(d,(cx,200),"∞" if False else "",f1)
        lemniscate(d,cx,200,95,1,DKI,10)
        for j in range(12):
            a=lt*1.2+j/12*2*math.pi;d.ellipse([cx+math.cos(a)*115-4,200+math.sin(a)*60-4,cx+math.cos(a)*115+4,200+math.sin(a)*60+4],fill=GR)
        text_c(d,(cx,340),"¿vivir para siempre?",F("ExtraBold",32));text_c(d,(cx,380),"¿realmente quisiéramos?",f3,(87,87,86))
    elif k=="sci":
        helix(d,cx-90,250,150,60,lt,GR,DKI)
        text_c(d,(cx+150,200),"ciencia",F("ExtraBold",30),DKI);rr(d,[cx+68,235,cx+232,277],21,fill=GR);text_c(d,(cx+150,256),"+ IA",F("ExtraBold",24),NV)
        text_c(d,(cx+150,310),"entender el",f3,(87,87,86));text_c(d,(cx+150,332),"envejecimiento celular",f3,(87,87,86))
    elif k=="age":
        n=int(30+170*ease(lt/2.4));text_c(d,(cx+110,150),f"{n}",F("ExtraBold",86),DKI);text_c(d,(cx+110,205),"años",F("SemiBold",24),B1)
        person(d,cx-130,255,70,(25,78,142,255));person(d,cx-30,255,70,(32,225,158,255))
        text_c(d,(cx-130,360),"200 años",f3,DKI);text_c(d,(cx-30,360),"cuerpo de 30",f3,B1)
        rr(d,[cx+30,260,cx+240,282],11,fill=(15,105,247,45));rr(d,[cx+30,260,cx+30+210*ease(lt/1.2),282],11,fill=GR);text_c(d,(cx+135,305),"energía de 30",f3,DKI)
    elif k=="solved":
        r=95*ease(lt/.45);d.ellipse([cx-r,200-r,cx+r,200+r],fill=GR)
        if lt>.3:d.line([(cx-42,205),(cx-10,238),(cx+50,165)],fill=NV,width=18,joint="curve")
        for j in range(14):
            a=j*2.4;p=ease((lt-.3)/1.2);rr2=110+p*60;d.ellipse([cx+math.cos(a)*rr2-4,200+math.sin(a)*rr2-4,cx+math.cos(a)*rr2+4,200+math.sin(a)*rr2+4],fill=(15,105,247,int(255*(1-p))))
        text_c(d,(cx,350),"¿un problema resuelto?",F("ExtraBold",30))
    elif k=="brain":
        b=Image.new("RGBA",c.size,(0,0,0,0));brain(ImageDraw.Draw(b),cx,215,170,t*.8,GR);c.alpha_composite(b);d=ImageDraw.Draw(c,"RGBA")
        text_c(d,(cx,355),"un cerebro hecho",f2,DKI);text_c(d,(cx,385),"para una vida limitada",F("ExtraBold",26),B1)
        hourglass(d,cx+190,150,24,ease((lt)/9)*.9)
    elif k=="dec":
        b=Image.new("RGBA",c.size,(0,0,0,0));brain(ImageDraw.Draw(b),cx,200,120,t*.8,(25,78,142,200));c.alpha_composite(b);d=ImageDraw.Draw(c,"RGBA")
        for j,(ic,tx) in enumerate([("fork","decidir"),("link","relacionarnos"),("smile","ser felices")]):
            a=ease((lt-j*1.1)/.45)
            if a>0:
                x=cx-150+j*150;icon(d,ic,x,200+(1-a)*40,42*a+4);text_c(d,(x,275),tx,F("SemiBold",18),DKI)
        text_c(d,(cx,360),"todo cambiaría",F("ExtraBold",30),B1)
    elif k=="eter":
        for j in range(8):
            x=(j*90-lt*60)%720-90;rr(d,[x,170,x+70,215],14,fill=(15,105,247,40 if j%2 else 80));text_c(d,(x+35,192),"mañana" if j%2 else "luego",F("Medium",15),DKI)
        d.line([(0,250),(540,250)],fill=(255,255,255,90),width=3)
        for j in range(12):
            x=(j*60-lt*80)%720-90;d.line([(x,244),(x,256)],fill=GR,width=3)
        text_c(d,(cx,110+0),"toda la eternidad",F("ExtraBold",34),DKI);text_c(d,(cx,330),"¿qué razón tendrías",f2,(87,87,86));text_c(d,(cx,362),"para hacerlo hoy?",F("ExtraBold",30),B1)
    elif k=="end":
        p=ease(lt/4.5);text_c(d,(cx,120),"LA PARADOJA",F("SemiBold",18),B1);text_c(d,(cx,160),"tiempo infinito",F("ExtraBold",34),DKI)
        rr(d,[60,230,480,262],16,fill=(15,105,247,45));rr(d,[60,230,60+max(8,420*(1-p)),262],16,fill=GR);text_c(d,(60,290),"ganas de hacerlo",f3,DKI,anchor="lm");text_c(d,(480,290),f"{int(100*(1-p))}%",F("ExtraBold",22),GR,anchor="rm")
        text_c(d,(cx,360),"se nos quitan las ganas",F("ExtraBold",26),DKI)
    return c
def styleA2(t,frame,ws,S):
    img=grad_bg((246,250,255),(205,224,255)).convert("RGBA");d=ImageDraw.Draw(img,"RGBA")
    rng=np.random.RandomState(3)
    for k in range(26):
        x=(rng.uniform(0,540)+t*rng.uniform(-8,8))%540;y=(rng.uniform(0,440)-t*rng.uniform(4,14))%440;r=rng.uniform(1.5,4);d.ellipse([x-r,y-r,x+r,y+r],fill=(15,105,247,35))
    T=S["T"];idx=max(j for j,(t0,_) in enumerate(T) if t>=t0) if t>=T[0][0] else 0
    k,t0=T[idx][1],T[idx][0];lt=t-t0
    can=scene_canvas(k,lt,t,ws)
    # transición: desliza desde la derecha .35s con escala
    a=ease(lt/.35);dx=int((1-a)*120)
    if idx>0 and lt<.35:
        pk,pt=T[idx-1][1],T[idx-1][0];pc=scene_canvas(pk,t-pt,t,ws);img.alpha_composite(pc,(int(-a*120),0)) if False else None
    can.putalpha(can.getchannel("A").point(lambda v:int(v*a)))
    img.alpha_composite(can,(dx,0))
    # cámara abajo
    cam=frame[185:705];paste_round(img,cam,[0,440,540,960],0)
    sh=Image.new("RGBA",(540,60),(0,0,0,0));sd=ImageDraw.Draw(sh)
    for y in range(60):sd.line([(0,y),(540,y)],fill=(205,224,255,int(255*(1-y/60))))
    img.alpha_composite(sh,(0,440));d=ImageDraw.Draw(img,"RGBA");d.line([(0,440),(540,440)],fill=GR,width=3)
    if t0==T[idx][0] and lt<.12:pass
    tag(d,"MAQUETA · A2 · Animación arriba / cámara abajo")
    return img

def styleD(t,frame,ws,S):
    import importlib;anim1=importlib.import_module(S.get('anim','anim1'))
    from anim1 import bg as _bg
    T=S["T"];idx=max(j for j,(t0,_) in enumerate(T) if t>=t0)
    def comp(tt,idx):
        t0,k=T[idx];lt=tt-t0
        lay=Image.new("RGBA",(540,960),(0,0,0,0));dl=ImageDraw.Draw(lay,"RGBA");dl._image=lay
        anim1.title.lt=lt;anim1.SCN[k](dl,lt,tt)
        z=1+0.07*min(1,lt/4.0)
        if z>1.001:
            lay=lay.resize((int(540*z),int(960*z)),Image.BILINEAR).crop((int(270*z-270),int(460*z-460),int(270*z-270)+540,int(460*z-460)+960))
            dl=None
        if idx>0 and lt<.18:
            pt,pk=T[idx-1];lay2=Image.new("RGBA",(540,960),(0,0,0,0));d2=ImageDraw.Draw(lay2,"RGBA");d2._image=lay2;anim1.SCN[pk](d2,tt-pt,tt)
            lay=Image.blend(lay2,lay,ease(lt/.18))
        return lay
    lay=comp(t,idx);bgi=_bg(t)
    full=bgi.copy();full.alpha_composite(lay)
    f=S["face"](t)
    if f<=0.001:return full
    sp=bgi.crop((0,0,540,440)).copy();sc=lay.crop((0,100,540,690)).resize((403,440),Image.LANCZOS);sp.alpha_composite(sc,(68,0))
    out=Image.new("RGBA",(540,960),(4,28,80,255));out.alpha_composite(sp,(0,0));paste_round(out,frame[S.get('crop',185):S.get('crop',185)+520],[0,440,540,960],0)
    od=ImageDraw.Draw(out,"RGBA");od.line([(0,440),(540,440)],fill=GR,width=3)
    if f>=.999:return out
    return Image.blend(full,out,ease(f))
# ---------------- guiones por video ----------------
def setup(i,ws,dur):
    S={"dur":dur}
    if i==1:
        W=lambda w,a=0,n=1:when(ws,w,a,n)
        T=[(0,"age"),(W("Realmente"),"forever"),(W("Con"),"ai"),(W("envejecimiento",9),"helix"),(W("ciencia"),"sci"),(W("prolongar"),"life"),(W("imaginemos"),"clock"),(W("cumplimos"),"c200"),(W("En",20),"solved"),(W("Pero",W("En",20)),"but"),(W("Nuestro"),"brain"),(W("limitada"),"glass"),(W("transformar"),"chg"),(W("decisiones"),"fork"),(W("relacionarnos"),"link"),(W("felicidad"),"smile"),(W("eternidad"),"cal"),(W("razones"),"why"),(W("paradoja"),"para"),(W("infinito",W("paradoja")),"drain"),(W("quiten"),"end")]
        S["face_win"]=[(0,W("Realmente")-0.1),(W("imaginemos"),W("Pero",W("En",20))),(W("eternidad"),dur+1)]
        S["face"]=lambda t:max([ease((t-a)/.3)*(1-ease((t-b+.3)/.3)) for a,b in S["face_win"]]+[0])
    if i==2:
        W=lambda w,a=0,n=1:when(ws,w,a,n)
        T=[(0,"q"),(W("hagamos"),"hand"),(W("pregunto"),"who"),(W("En"),"y83"),(W("neuroscientifico"),"sci"),(W("experimento"),"eeg"),(W("algo",W("descubrió")),"wow"),(W("Antes",10),"tl"),(W("su"),"prep"),(W("Esto"),"free"),(W("elegimos"),"born"),(W("quiénes"),"par"),(W("ni"),"raise"),(W("todo"),"infl"),(W("Entonces"),"pie")]
        S["anim"]="anim2";S["crop"]=245
        S["face_win"]=[(0,W("moverla")+0.5),(W("¿Qué")-0.3,dur+1)]
        S["face"]=lambda t:max([ease((t-a)/.3)*(1-ease((t-b+.3)/.3)) for a,b in S["face_win"]]+[0])
    if i==3:
        T=[(0,"quote"),(when(ws,"Nuestra"),"chips"),(when(ws,"De",20),"env"),(when(ws,"Entonces"),"end")]
        S["chipt"]=[when(ws,"hablar"),when(ws,"cariño")-0.3,when(ws,"reaccionar"),when(ws,"decisiones")-.6]
        S["t0c"]=0;S["envt"]=[when(ws,"padres"),when(ws,"amigos"),when(ws,"entorno",when(ws,"personalidad")-9) if False else when(ws,"relacionamos")]
    T.sort(key=lambda x:x[0]);S["T"]=T
    S["scene"]=lambda t:next((k,t0) for (t0,k) in reversed(T) if t>=t0) if t>=T[0][0] else (T[0][1],T[0][0])
    return S
def main(i):
    ws=words(i);global CH;CH=chunks(ws)
    cap=cv2.VideoCapture(f"{WORK}/cut{i}.mp4");n=int(cap.get(7));dur=n/30
    S=setup(i,ws,dur)
    # volumen para pulso del aro
    a=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",f"{WORK}/cut{i}.mp4","-ar","8000","-ac","1","-f","f32le","-"],capture_output=True).stdout,np.float32)
    env=np.sqrt(np.convolve(a**2,np.ones(400)/400,"same"));env/=env.max()+1e-9
    S["vol"]=lambda t:float(env[min(len(env)-1,int(t*8000))])**.5
    sty={1:styleD,2:styleD,3:styleC}[i]
    out=f"{WORK}/silent{i}.mp4"
    FIN=os.environ.get("FINAL")=="1";KK=2 if FIN else 1
    p=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{540*KK}x{960*KK}","-r","30","-i","-","-c:v","libx264","-preset","slow" if FIN else "veryfast","-crf","17" if FIN else "21","-pix_fmt","yuv420p",out],stdin=subprocess.PIPE)
    prev=None
    global LOGO_S
    LOGO_S=Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'assets/logo_apilado_azul_sin_eslogan.png')).convert('RGBA');LOGO_S=LOGO_S.resize((86,int(86*LOGO_S.height/LOGO_S.width)),Image.LANCZOS)
    LOGO_E=Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'assets/logo_apilado_azul.png')).convert('RGBA');LOGO_E=LOGO_E.resize((330,int(330*LOGO_E.height/LOGO_E.width)),Image.LANCZOS)
    for fi in range(n):
        ok,fr=cap.read()
        if not ok:break
        t=fi/30;fr_hi=fr
        if FIN:fr=cv2.resize(fr,(540,960),interpolation=cv2.INTER_AREA)
        img=sty(t,fr,ws,S).convert("RGBA")
        if FIN:
            img=img.resize((1080,1920),Image.LANCZOS)
            if i in(1,2) and S['face'](t)>=.999:
                c0=S.get('crop',185)*2;cam=Image.fromarray(cv2.cvtColor(fr_hi[c0:c0+1040],cv2.COLOR_BGR2RGB)).convert("RGBA");img.alpha_composite(cam,(0,880));ImageDraw.Draw(img,"RGBA").line([(0,880),(1080,880)],fill=GR,width=6)
        d=ImageDraw.Draw(img,"RGBA")
        subs(d,ws,t,y=(int(lerp(690,470,S['face'](t))) if i in(1,2) else (672 if i!=2 else 700)),size=34,k=KK)
        k=S["scene"](t)[0]
        if k!=prev:sfx(t,"pop" if i!=2 or fi>0 else "pop");prev=k
        p.stdin.write(np.asarray(img.convert("RGB")).tobytes())
    if i in(1,2):
        sfx(dur+.05,'pop');NE=72
        for k in range(NE):
            import anim1
            tt=dur+k/30;e=anim1.bg(tt);a=ease(k/15);lg=LOGO_E.copy();lg.putalpha(lg.getchannel('A').point(lambda v:int(v*a)));e.alpha_composite(lg,(270-lg.width//2,int(380+(1-a)*20)))
            if FIN:
                e=e.resize((1080,1920),Image.LANCZOS);lg2=lg.resize((lg.width*2,lg.height*2),Image.LANCZOS);e=anim1.bg(tt).resize((1080,1920),Image.LANCZOS);e.alpha_composite(lg2,(540-lg2.width//2,int(760+(1-a)*40)))
            p.stdin.write(np.asarray(e.convert('RGB')).tobytes())
        S['endpad']=NE/30
    p.stdin.close();p.wait()
    # sfx
    fl=["-i",f"{WORK}/cut{i}.mp4","-i",out];flt="";mix="[0:a]";nn=0
    if i in(1,2):flt="[0:a]apad=pad_dur=2.5[a0];";mix="[a0]"
    for t,kd in EV:
        if t<0.05:continue
        src="sine=f=1100:d=0.09,afade=t=out:st=0.03:d=0.06,volume=0.5" if kd=="pop" else "anoisesrc=d=0.4:c=pink,highpass=f=600,afade=t=in:d=.2,afade=t=out:st=.2:d=.2,volume=.4"
        fl+=["-f","lavfi","-i",src];nn+=1;flt+=f"[{nn+1}:a]adelay={int(t*1000)}|{int(t*1000)}[s{nn}];";mix+=f"[s{nn}]"
    flt+=f"{mix}amix=inputs={nn+1}:normalize=0,alimiter=limit=0.9[a]"
    final=f"/home/user/Videos-master/maquetas_master/maqueta_{i}_{ {1:'D_animacion_pantalla_completa',2:'D_animacion_pantalla_completa',3:'C_tipografia_cinetica'}[i]}.mp4"
    if FIN:final={1:"/home/user/Videos-master/final/video1_envejecer_1080x1920.mp4",2:"/home/user/Videos-master/final/video2_cerebro_1080x1920.mp4"}[i]
    subprocess.run(["ffmpeg","-v","error","-y"]+fl+["-filter_complex",flt,"-map","1:v","-map","[a]","-c:v","copy","-c:a","aac","-b:a","192k","-shortest",final],check=True)
    print(final,round(dur,1),len(EV))
if __name__=="__main__":
    main(int(sys.argv[1]))
