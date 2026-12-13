import sys,os,subprocess,json,glob
W=os.environ.get("WORK","/tmp/claude-0/s/842344558787/scratchpad/v")
SRC={1:glob.glob("/mnt/user-data/uploads/4690cc17*/*.MOV")[0],2:glob.glob("/mnt/user-data/uploads/b78d5f42*/*.MOV")[0],3:glob.glob("/mnt/user-data/uploads/97382940*/*.MOV")[0]}
# segmentos finales elegidos (retomas descartadas), en segundos del original
SEG={
1:[(19.9,26.6),(29.2,39.1),(43.1,47.5),(54.1,61.5),(67.0,72.8),(80.6,83.6),(108.4,112.3),(125.0,136.1),(142.2,147.2),(188.4,197.6)],
2:[(10.7,16.0),(26.8,29.0),(35.8,37.2),(39.5,42.0),(47.1,61.9),(62.9,68.7),(69.2,75.3),(85.3,90.4)],
3:[(11.4,14.8),(18.8,22.7),(32.0,34.8),(43.5,45.5),(51.3,56.7),(72.5,82.6),(91.4,97.1),(115.2,125.4)]}
PIN,POUT=0.05,0.09
import numpy as np
_RUN={}
def fine_runs(i,gap=0.16):
    if i in _RUN:return _RUN[i]
    a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',SRC[i],'-ar','16000','-ac','1','-f','f32le','-'],capture_output=True).stdout,dtype=np.float32)
    h=160;n=len(a)//h;db=20*np.log10(np.sqrt((a[:n*h].reshape(n,h)**2).mean(1))+1e-9);sp=db>np.percentile(db,10)+20
    runs=[];st=None;g=0;e=0
    for k,v in enumerate(sp):
        if v:
            if st is None:st=k
            g=0;e=k
        elif st is not None:
            g+=1
            if g>gap*100:runs.append((st/100,e/100));st=None
    if st is not None:runs.append((st/100,e/100))
    _RUN[i]=runs;return runs
def tighten(i,segs,keep=0.22):
    out=[]
    for a,b in segs:
        rs=[r for r in fine_runs(i) if r[1]>a and r[0]<b]
        cur=None
        for r0,r1 in rs:
            r0=max(r0,a);r1=min(r1,b)
            if cur and r0-cur[1]<=keep:cur[1]=r1
            else:
                if cur:out.append(tuple(cur))
                cur=[r0,r1]
        if cur:out.append(tuple(cur))
    return out

def build(i):
    segs=tighten(i,SEG[i]) if os.environ.get('TIGHT','1')=='1' else SEG[i];parts=[]
    for k,(a,b) in enumerate(segs):
        a=max(0,a-PIN);b=b+(POUT if True else 0);d=b-a;p=f"{W}/p{i}_{k}.mp4";parts.append(p)
        subprocess.run(["ffmpeg","-v","error","-y","-ss",f"{a:.3f}","-t",f"{d:.3f}","-i",SRC[i],"-vf",os.environ.get("CUTVF","scale=540:960,fps=30"),
          "-af",f"highpass=f=70,afade=t=in:d=0.02,afade=t=out:st={d-0.04:.3f}:d=0.04,aresample=48000",
          "-c:v","libx264","-preset","veryfast","-crf","20","-c:a","aac","-b:a","192k","-threads","2",p],check=True)
    open(f"{W}/l{i}.txt","w").write("".join(f"file '{p}'\n" for p in parts))
    raw=f"{W}/raw{i}.mp4"
    subprocess.run(["ffmpeg","-v","error","-y","-f","concat","-safe","0","-i",f"{W}/l{i}.txt","-c","copy",raw],check=True)
    out=f"{W}/cut{i}.mp4"
    subprocess.run(["ffmpeg","-v","error","-y","-i",raw,"-c:v","copy","-af","acompressor=threshold=-18dB:ratio=2:attack=10:release=120,loudnorm=I=-16:TP=-1.5:LRA=9","-c:a","aac","-b:a","192k",out],check=True)
    print(i,out,subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",out],capture_output=True,text=True).stdout.strip())
for i in map(int,sys.argv[1:]): build(i)
