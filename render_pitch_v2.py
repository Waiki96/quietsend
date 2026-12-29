#!/usr/bin/env python3
"""QuietSend 60s professional pitch: full English, animated UI, character, data viz."""
import math, subprocess, wave, struct
from PIL import Image, ImageDraw, ImageFont
W,H,FPS,DUR=1280,720,24,60
B='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
R='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
M='/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'
NAVY=(7,12,28); PANEL=(17,26,52); GOLD=(240,185,11); TEAL=(45,212,191)
WHITE=(242,246,255); MUTED=(166,180,216); RED=(255,92,92); GREEN=(55,214,122); AMBER=(255,176,32)
def F(p,s): return ImageFont.truetype(p,s)
def clamp(x,a=0,b=1): return max(a,min(b,x))
def ease(x): x=clamp(x); return 1-(1-x)**3
def lerp(a,b,t): return a+(b-a)*t
SCENES=[
 ("Send money home.","On a public chain, everyone can see how much arrived."),
 ("317.42 USDT","A unique amount is a fingerprint. It can link sender and family."),
 ("Meet QuietSend","Shielded family remittance on AnomaPay · BNB Chain."),
 ("Real Anoma SDK","A 184-character Pay Address, generated locally. No server sees the key."),
 ("Fingerprint guard","317.42 scores HIGH risk: 70 / 100. Round it, or split it safely."),
 ("Safer shapes","Common amounts across days — still summing exactly to 317.42."),
 ("Prove selectively","Show family the amount. Keep the address and note private."),
 ("QuietSend","Send money home. Keep the amount yours."),
]
def background(d,t):
    for y in range(0,H,8):
        k=y/H; d.rectangle([0,y,W,y+8],fill=(int(lerp(8,16,k)),int(lerp(13,30,k)),int(lerp(34,66,k))))
    d.line([(0,560),(W,560)],fill=(45,70,130),width=2)
    for i in range(-8,18):
        x=i*110-((t*28)%110); d.line([(x,720),(640+(x-640)*0.35,560)],fill=(24,38,78))
    for i in range(6):
        y=560+i*i*7; d.line([(0,y),(W,y)],fill=(24,38,78))
    for layer,(col,speed,seed) in enumerate([((13,22,48),14,3),((20,34,72),30,7)]):
        x=-((t*speed)%180); i=0
        while x<W+180:
            bw=70+((i*37+seed*19)%70); bh=110+((i*53+seed*29)%210)
            d.rectangle([x,560-bh,x+bw,560],fill=col)
            for wy in range(560-bh+16,542,26):
                for wx in range(int(x)+10,int(x)+bw-12,22):
                    if (wx*3+wy+seed)%5<2:
                        d.rectangle([wx,wy,wx+8,wy+11],fill=GOLD if layer else (90,110,170))
            x+=bw+14; i+=1
    for i in range(70):
        x=(i*173+int(t*(6+i%5)))%W; y=(i*97)%330+18; r=1+(i%3==0)
        d.ellipse([x-r,y-r,x+r,y+r],fill=(150,175,230))
    d.arc([-260,-340,520,440],start=300,end=55,fill=(120,92,20),width=3)
def courier(d,x,y,t,s=1.0):
    swing=math.sin(t*7)*16*s
    d.ellipse([x-52*s,y+118*s,x+58*s,y+140*s],fill=(4,8,20))
    d.line([(x,y+52*s),(x+swing,y+118*s)],fill=(30,41,82),width=int(15*s))
    d.line([(x,y+52*s),(x-swing,y+118*s)],fill=(43,58,110),width=int(15*s))
    d.ellipse([x+swing-13*s,y+112*s,x+swing+16*s,y+126*s],fill=WHITE)
    d.ellipse([x-swing-13*s,y+112*s,x-swing+16*s,y+126*s],fill=WHITE)
    d.rounded_rectangle([x-34*s,y-28*s,x+34*s,y+58*s],radius=int(20*s),fill=(13,148,136))
    d.rounded_rectangle([x-34*s,y+18*s,x+34*s,y+58*s],radius=int(16*s),fill=(15,118,110))
    d.line([(x-28*s,y-8*s),(x-52*s-swing*0.5,y+38*s)],fill=(13,148,136),width=int(13*s))
    d.line([(x+28*s,y-8*s),(x+58*s,y+22*s)],fill=(13,148,136),width=int(13*s))
    px,py=x+58*s,y+8*s
    d.rounded_rectangle([px,py,px+62*s,py+52*s],radius=int(6*s),fill=(196,138,74))
    d.line([(px+31*s,py),(px+31*s,py+52*s)],fill=(146,96,48),width=int(5*s))
    d.line([(px,py+18*s),(px+62*s,py+18*s)],fill=(146,96,48),width=int(5*s))
    d.rectangle([px+8*s,py+24*s,px+28*s,py+36*s],fill=WHITE)
    d.ellipse([x-27*s,y-84*s,x+27*s,y-30*s],fill=(242,194,151))
    d.pieslice([x-30*s,y-92*s,x+30*s,y-42*s],start=180,end=360,fill=GOLD)
    d.rounded_rectangle([x+4*s,y-70*s,x+52*s,y-58*s],radius=int(5*s),fill=GOLD)
    d.ellipse([x+9*s,y-58*s,x+16*s,y-51*s],fill=(20,24,40))
    d.arc([x+2*s,y-52*s,x+22*s,y-36*s],start=15,end=120,fill=(120,72,40),width=int(3*s))
def phone(d,x,y,t,si,prog):
    w,h=330,470
    d.rounded_rectangle([x-8,y-8,x+w+8,y+h+8],radius=38,fill=(28,44,92))
    d.rounded_rectangle([x,y,x+w,y+h],radius=34,fill=(10,17,38),outline=(70,92,160),width=2)
    d.rounded_rectangle([x+118,y+12,x+212,y+26],radius=7,fill=(28,40,78))
    d.text((x+28,y+44),'QuietSend',font=F(B,27),fill=WHITE)
    d.ellipse([x+w-58,y+40,x+w-28,y+70],fill=GOLD)
    d.text((x+w-43,y+55),'Q',font=F(B,19),fill=(17,17,17),anchor='mm')
    d.text((x+28,y+84),'Family remittance',font=F(R,17),fill=MUTED)
    d.rounded_rectangle([x+24,y+118,x+w-24,y+190],radius=18,fill=PANEL,outline=(52,72,135))
    amt='317.42'
    if si==0: amt=amt[:max(1,int(prog*len(amt)+1))]
    d.text((x+42,y+136),amt,font=F(B,40),fill=WHITE)
    d.text((x+w-42,y+154),'USDT',font=F(B,19),fill=GOLD,anchor='ra')
    risk=70
    if si==1: risk=int(70*ease(prog))
    if si==5: risk=int(lerp(70,18,ease(prog)))
    if si>=6: risk=18
    col=RED if risk>=60 else AMBER if risk>=30 else GREEN
    d.text((x+28,y+214),'AMOUNT FINGERPRINT RISK',font=F(B,14),fill=MUTED)
    d.rounded_rectangle([x+24,y+240,x+w-24,y+260],radius=10,fill=(24,36,74))
    if risk>2: d.rounded_rectangle([x+24,y+240,x+24+(w-48)*risk/100,y+260],radius=10,fill=col)
    d.text((x+28,y+272),f'{risk} / 100',font=F(B,25),fill=col)
    d.text((x+w-28,y+272),'HIGH' if risk>=60 else 'MEDIUM' if risk>=30 else 'LOW',font=F(B,20),fill=col,anchor='ra')
    py=y+318
    d.rounded_rectangle([x+24,py,x+w-24,py+112],radius=18,fill=(13,24,52))
    if si in (2,3):
        d.text((x+42,py+16),'PAY ADDRESS',font=F(B,14),fill=TEAL)
        d.text((x+42,py+44),'anoma1q…x7f4k9…m2p8…shielded',font=F(M,18),fill=WHITE)
        d.text((x+42,py+76),'184 chars · generated locally ✓',font=F(R,16),fill=MUTED)
    elif si==5:
        for i,(day,val) in enumerate([('Day 0','100.00'),('Day 2','100.00'),('Day 4','117.42')]):
            yy=py+14+i*32; a=ease(prog*1.4-i*0.18)
            d.ellipse([x+42,yy+3,x+58,yy+19],fill=GREEN if a>0.5 else (60,80,130))
            d.text((x+70,yy),day,font=F(R,17),fill=MUTED)
            d.text((x+w-42,yy),val,font=F(B,18),fill=WHITE,anchor='ra')
    elif si==6:
        d.text((x+42,py+14),'FAMILY PROOF',font=F(B,14),fill=TEAL)
        d.text((x+42,py+42),'Amount: 317.42 USDT ✓',font=F(R,18),fill=WHITE)
        d.text((x+42,py+72),'Address: hidden · Note: hidden',font=F(R,16),fill=MUTED)
    elif si==7:
        d.text((x+w/2,py+28),'Shielded ✓',font=F(B,27),fill=GREEN,anchor='mm')
        d.text((x+w/2,py+68),'Amount stays yours',font=F(R,17),fill=MUTED,anchor='mm')
    else:
        d.text((x+42,py+16),'!  Unique cents stand out',font=F(B,18),fill=AMBER)
        d.text((x+42,py+50),'at the shield / unshield edges.',font=F(R,17),fill=MUTED)
        d.text((x+42,py+78),'Round it. Split it. Blend in.',font=F(R,17),fill=WHITE)
    pulse=0.5+0.5*math.sin(t*4)
    d.rounded_rectangle([x+24,y+h-58,x+w-24,y+h-14],radius=22,fill=GOLD if pulse>0.25 else (214,164,10))
    d.text((x+w/2,y+h-36),'Send shielded',font=F(B,20),fill=(17,17,17),anchor='mm')
def chart(d,x,y,prog):
    d.rounded_rectangle([x,y,x+430,y+250],radius=20,fill=(13,24,52),outline=(52,72,135))
    d.text((x+24,y+18),'How amounts blend in',font=F(B,20),fill=WHITE)
    vals=[.82,.95,.7,.88,.6,.78,.12]; labels=['100','200','250','300','400','500','317.42']
    for i,v in enumerate(vals):
        bh=130*v*ease(prog*1.3-i*0.06); bx=x+34+i*56; col=RED if i==6 else TEAL
        if bh>14: d.rounded_rectangle([bx,y+205-bh,bx+34,y+205],radius=6,fill=col)
        d.text((bx+17,y+218),labels[i],font=F(B,13) if i==6 else F(R,13),fill=col if i==6 else MUTED,anchor='ma')
    d.line([(x+24,y+205),(x+406,y+205)],fill=(70,92,160),width=2)
    if prog>0.55: d.text((x+386,y+52),'<- you',font=F(B,18),fill=RED,anchor='ma')
def shield(d,cx,cy,t,s=1.0):
    bob=math.sin(t*2.2)*8
    pts=[(cx,cy-95*s+bob),(cx+78*s,cy-62*s+bob),(cx+68*s,cy+42*s+bob),(cx,cy+98*s+bob),(cx-68*s,cy+42*s+bob),(cx-78*s,cy-62*s+bob)]
    d.polygon(pts,fill=(16,60,66),outline=TEAL,width=int(5*s))
    d.line([(cx-34*s,cy+bob),(cx-8*s,cy+30*s+bob),(cx+42*s,cy-34*s+bob)],fill=GREEN,width=int(11*s),joint='curve')
def wrap(d,text,font,maxw):
    lines=[]; cur=''
    for w_ in text.split():
        if d.textlength(cur+' '+w_,font=font)>maxw and cur: lines.append(cur); cur=w_
        else: cur=(cur+' '+w_).strip()
    if cur: lines.append(cur)
    return lines
def frame(gt):
    si=min(7,int(gt//7.5)); lt=gt-si*7.5; prog=clamp(lt/7.5)
    img=Image.new('RGB',(W,H),NAVY); d=ImageDraw.Draw(img,'RGBA')
    background(d,gt)
    title,sub=SCENES[si]; a=ease(lt/0.9); hx=64+int((1-a)*-70)
    d.rounded_rectangle([44,34,300,78],radius=22,fill=(13,24,52,225))
    d.ellipse([58,44,86,72],fill=GOLD); d.text((72,58),'Q',font=F(B,18),fill=(17,17,17),anchor='mm')
    d.text((98,56),'QuietSend',font=F(B,21),fill=WHITE,anchor='lm')
    d.text((W-44,56),'BNB Chain · AnomaPay',font=F(R,18),fill=MUTED,anchor='ra')
    for i in range(8):
        cx=W/2+(i-3.5)*26; d.ellipse([cx-5,96,cx+5,106],fill=GOLD if i==si else (70,92,160))
    d.rounded_rectangle([44,132,660,372],radius=24,fill=(7,12,28,205))
    lines=wrap(d,title,F(B,58),560)
    for i,line in enumerate(lines): d.text((hx,150+i*68),line,font=F(B,58),fill=WHITE)
    d.rounded_rectangle([hx,158+len(lines)*68,hx+92,166+len(lines)*68],radius=4,fill=GOLD)
    for i,line in enumerate(wrap(d,sub,F(R,25),520)):
        d.text((hx,196+len(lines)*68+i*34),line,font=F(R,25),fill=MUTED)
    if si==0:
        courier(d,330+prog*160,455,gt,1.0); phone(d,820,118,gt,si,prog)
        for i,txt in enumerate(['amount visible','sender visible','timing visible']):
            yy=470+i*38; aa=ease(prog*1.5-i*0.2)
            if aa>0:
                d.rounded_rectangle([64,yy,64+250*aa,yy+30],radius=15,fill=(70,24,34,230))
                if aa>0.7: d.text((82,yy+15),'Seen: '+txt,font=F(R,17),fill=(255,180,180),anchor='lm')
    elif si==1:
        chart(d,70,360,prog); phone(d,820,118,gt,si,prog)
    elif si==2:
        shield(d,300,440,gt,1.15); courier(d,470,445,gt,0.92); phone(d,820,118,gt,si,prog)
    elif si==3:
        phone(d,820,118,gt,si,prog)
        for i,(k,v) in enumerate([('Keyring','local only'),('Pay Address','184 chars'),('Valid','true ✓'),('Server','never sees key')]):
            yy=390+i*46; aa=ease(prog*1.4-i*0.15)
            d.rounded_rectangle([64,yy,64+470*aa,yy+38],radius=12,fill=(13,24,52,235))
            if aa>0.6:
                d.text((84,yy+19),k,font=F(B,18),fill=TEAL,anchor='lm')
                d.text((514,yy+19),v,font=F(R,18),fill=WHITE,anchor='rm')
    elif si==4:
        chart(d,70,360,prog); phone(d,820,118,gt,si,prog)
    elif si==5:
        phone(d,820,118,gt,si,prog); courier(d,230+prog*260,445,gt,0.95)
        for i,val in enumerate(['100.00','100.00','117.42']):
            xx=120+i*170; yy=360-math.sin(prog*math.pi+i)*18
            d.rounded_rectangle([xx,yy,xx+140,yy+54],radius=16,fill=(13,60,52,240),outline=GREEN,width=2)
            d.text((xx+70,yy+27),val,font=F(B,22),fill=WHITE,anchor='mm')
    elif si==6:
        phone(d,820,118,gt,si,prog)
        rx,ry=90,350
        d.rounded_rectangle([rx,ry,rx+430,ry+230],radius=18,fill=(242,246,255))
        d.text((rx+28,ry+24),'SELECTIVE-DISCLOSURE RECEIPT',font=F(B,16),fill=(90,100,130))
        for i,(k,v) in enumerate([('Amount','317.42 USDT ✓'),('Recipient','hidden'),('Note','hidden'),('Commitment','a91f…c204 ✓')]):
            yy=ry+66+i*40
            d.text((rx+28,yy),k,font=F(R,19),fill=(90,100,130))
            d.text((rx+402,yy),v,font=F(B,19),fill=(20,30,60) if i==0 else (90,100,130),anchor='ra')
    else:
        shield(d,300,430,gt,1.25); courier(d,500,445,gt,1.0); phone(d,820,118,gt,si,prog)
        d.text((64,600),'Real Anoma SDK · Honest mock settlement, labelled',font=F(R,19),fill=MUTED)
    d.rectangle([0,H-62,W,H],fill=(0,0,0,235)); d.rectangle([0,H-62,W,H-58],fill=GOLD)
    d.text((W/2,H-30),sub,font=F(B,24),fill=WHITE,anchor='mm')
    fade=min(clamp(lt/0.35),clamp((7.5-lt)/0.35))
    if fade<1: img=Image.blend(Image.new('RGB',(W,H),(0,0,0)),img,0.25+0.75*fade)
    return img
sr=44100; notes=[220,261.63,329.63,392,329.63,261.63]
with wave.open('music.wav','wb') as wf:
    wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(sr); frames=bytearray()
    for n in range(sr*DUR):
        t=n/sr; beat=t*2; idx=int(beat)%len(notes); lt=beat-int(beat)
        v=(0.16*math.exp(-lt*3.2)*math.sin(2*math.pi*notes[idx]*t)+0.05*math.sin(2*math.pi*110*t))
        v*=min(1,t/1.5)*min(1,(DUR-t)/3)
        frames+=struct.pack('<h',int(max(-1,min(1,v))*32767))
    wf.writeframes(bytes(frames))
proc=subprocess.Popen(['ffmpeg','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),
 '-i','-','-i','music.wav','-c:v','libx264','-pix_fmt','yuv420p','-crf','19','-preset','medium',
 '-c:a','aac','-shortest','pitch.mp4'],stdin=subprocess.PIPE,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
for f in range(FPS*DUR): proc.stdin.write(frame(f/FPS).tobytes())
proc.stdin.close(); proc.wait(); print('pitch.mp4 done',proc.returncode)
