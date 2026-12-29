#!/usr/bin/env python3
"""60s pitch: kinetic slides, moving shield-coin, burned subtitles, generated music."""
import math, subprocess, os
from PIL import Image, ImageDraw, ImageFont
W,H,FPS=1280,720,24
os.makedirs('frames',exist_ok=True)
B='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'; R='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
scenes=[
 ("Send money home.","On a public chain, everyone sees how much."),
 ("317.42 USDT","A unique amount is a fingerprint. It links you."),
 ("RahasiaKirim","Shielded family remittance on AnomaPay · BNB Chain"),
 ("Real Anoma SDK","184-char Pay Address, generated locally. No server."),
 ("Fingerprint guard","317.42 = HIGH risk 70/100. Round it. Split it."),
 ("Prove selectively","Show family the amount. Hide the address & note."),
 ("Honest scope","Settlement plugs into mint → transfer → burn."),
 ("RahasiaKirim","Send money home. Keep the amount yours."),
]
dur=7.5
for si,(title,sub) in enumerate(scenes):
    for f in range(int(dur*FPS)):
        t=f/FPS; img=Image.new('RGB',(W,H),(11,16,32)); d=ImageDraw.Draw(img)
        # moving shield-coin
        x=int(140+ (W-280)*(0.5+0.5*math.sin((si*7.5+t)*0.7))); y=int(120+30*math.sin(t*2))
        d.ellipse([x-46,y-46,x+46,y+46],fill=(240,185,11)); d.text((x,y),'$',font=ImageFont.truetype(B,52),fill=(17,17,17),anchor='mm')
        slide=min(1,t*2.2); tx=int(W/2-(1-slide)*260)
        d.text((tx,330),title,font=ImageFont.truetype(B,64),fill=(238,242,255),anchor='mm')
        d.text((W/2,430),sub,font=ImageFont.truetype(R,34),fill=(185,196,230),anchor='mm')
        d.rectangle([0,H-64,W,H],fill=(0,0,0))
        d.text((W/2,H-32),sub,font=ImageFont.truetype(R,26),fill=(255,255,255),anchor='mm')
        img.save(f'frames/f{si*int(dur*FPS)+f:04d}.png')
# gentle generated music bed
subprocess.run(['ffmpeg','-y','-f','lavfi','-i','sine=frequency=220:duration=60','-f','lavfi','-i','sine=frequency=330:duration=60',
 '-filter_complex','[0][1]amix=inputs=2,volume=0.05,afade=t=out:st=57:d=3','-c:a','aac','music.m4a'],check=True,capture_output=True)
subprocess.run(['ffmpeg','-y','-framerate',str(FPS),'-i','frames/f%04d.png','-i','music.m4a',
 '-c:v','libx264','-pix_fmt','yuv420p','-c:a','aac','-shortest','pitch.mp4'],check=True,capture_output=True)
print('pitch.mp4 done')
