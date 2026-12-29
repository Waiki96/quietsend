#!/usr/bin/env python3
"""QuietSend 60s pitch v3 — one story (Ana -> Mom), clean layout system.
Grid: 64px margins, header, step label, title, body, left panel 680x290,
right phone 336x488, subtitle bar. No decorative scenes."""
import math, subprocess, wave, struct
from PIL import Image, ImageDraw, ImageFont

W, H, FPS, DUR, SCENE = 1280, 720, 24, 60, 7.5
B = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
R = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
M = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'
BG = (11, 16, 32); PANEL = (21, 28, 54); PANEL2 = (16, 22, 44)
LINE = (42, 53, 96); GOLD = (240, 185, 11); TEAL = (45, 212, 191)
WHITE = (238, 242, 255); MUTED = (159, 176, 221); DIM = (110, 126, 175)
RED = (255, 92, 92); GREEN = (55, 214, 122); AMBER = (255, 176, 32)

def F(p, s): return ImageFont.truetype(p, s)
def clamp(x, a=0, b=1): return max(a, min(b, x))
def ease(x): x = clamp(x); return 1 - (1 - x) ** 3
def lerp(a, b, t): return a + (b - a) * t

# step, title, body, subtitle(=narration line)
SCENES = [
 ("STEP 1 OF 8 · THE NEED", "Ana sends money home",
  "Ana works abroad. Her mother needs exactly 317.42 USDT for school fees.",
  "Ana works abroad. This month she must send exactly 317.42 USDT home."),
 ("STEP 2 OF 8 · THE PROBLEM", "Public means public",
  "A normal transfer publishes the sender, the recipient, the time — and the amount.",
  "On a public chain, anyone can see who sent it, when, and how much."),
 ("STEP 3 OF 8 · THE HIDDEN LEAK", "The amount betrays her",
  "Shielding hides the transfer, but the same unique amount appears at both edges.",
  "Even shielded, a unique amount can link the deposit and withdrawal edges."),
 ("STEP 4 OF 8 · THE CHECK", "QuietSend checks first",
  "Before sending, the amount-fingerprint guard scores how linkable 317.42 is.",
  "QuietSend checks first: 317.42 scores 70 out of 100 — high risk."),
 ("STEP 5 OF 8 · THE FIX", "Split it, keep total exact",
  "Ana breaks one fingerprint into separate parts on different days.",
  "So Ana splits it across days — 107.42, 105, and 105. The total stays exact."),
 ("STEP 6 OF 8 · THE ADDRESS", "Mom's Pay Address",
  "Created on Mom's device with the real Anoma SDK. Her key never leaves it.",
  "Mom's Pay Address is created locally with the real Anoma SDK."),
 ("STEP 7 OF 8 · THE SEND", "Send shielded, in parts",
  "The parts move shielded through AnomaPay on BNB Chain.",
  "Ana sends the parts shielded. The public sees no amount, sender, or recipient."),
 ("STEP 8 OF 8 · THE PROOF", "Prove only what's needed",
  "Send money home. Keep the amount yours.",
  "Later, Ana can prove the amount — without revealing Mom's address or her note."),
]

def wrap(d, text, font, maxw):
    lines, cur = [], ''
    for w_ in text.split():
        if d.textlength(cur + ' ' + w_, font=font) > maxw and cur:
            lines.append(cur); cur = w_
        else:
            cur = (cur + ' ' + w_).strip()
    if cur: lines.append(cur)
    return lines

def avatar(d, cx, cy, r, initial, fill):
    d.ellipse([cx-r, cy-r, cx+r, cy+r], fill=fill)
    d.text((cx, cy), initial, font=F(B, int(r*0.95)), fill=(17,17,17), anchor='mm')

def chip(d, x, y, w, h, text, fill, fg=WHITE, font=None, outline=None):
    d.rounded_rectangle([x, y, x+w, y+h], radius=h//2, fill=fill, outline=outline, width=1)
    d.text((x+w/2, y+h/2), text, font=font or F(B, 17), fill=fg, anchor='mm')

def arrow(d, x1, y, x2, col=TEAL, width=4):
    d.line([(x1, y), (x2-12, y)], fill=col, width=width)
    d.polygon([(x2, y), (x2-14, y-8), (x2-14, y+8)], fill=col)

def dashed(d, x1, y1, x2, y2, col=RED, width=3, dash=12, gap=9):
    dist = math.hypot(x2-x1, y2-y1); n = int(dist // (dash+gap)) + 1
    for i in range(n):
        t1 = i*(dash+gap)/dist; t2 = min(1, (i*(dash+gap)+dash)/dist)
        d.line([(lerp(x1,x2,t1), lerp(y1,y2,t1)), (lerp(x1,x2,t2), lerp(y1,y2,t2))], fill=col, width=width)

PX, PY, PW, PH = 64, 308, 680, 288          # left panel
HX, HY, HW, HH = 840, 104, 336, 488         # phone

def panel(d):
    d.rounded_rectangle([PX, PY, PX+PW, PY+PH], radius=20, fill=PANEL2, outline=LINE, width=1)

def visual(d, si, prog, t):
    panel(d)
    cx = PX + PW/2
    if si == 0:  # Ana -> amount -> Mom
        a = ease(prog*1.6)
        avatar(d, PX+120, PY+118, 44, 'A', TEAL)
        d.text((PX+120, PY+182), 'Ana', font=F(B, 22), fill=WHITE, anchor='ma')
        d.text((PX+120, PY+212), 'working abroad', font=F(R, 17), fill=MUTED, anchor='ma')
        avatar(d, PX+PW-120, PY+118, 44, 'M', GOLD)
        d.text((PX+PW-120, PY+182), 'Mom', font=F(B, 22), fill=WHITE, anchor='ma')
        d.text((PX+PW-120, PY+212), 'at home', font=F(R, 17), fill=MUTED, anchor='ma')
        if a > 0.15:
            arrow(d, PX+186, PY+118, PX+PW-186)
            bw = 230*a
            d.rounded_rectangle([cx-bw/2, PY+78, cx+bw/2, PY+158], radius=16, fill=PANEL, outline=GOLD, width=2)
            if a > 0.75:
                d.text((cx, PY+104), '317.42 USDT', font=F(B, 30), fill=WHITE, anchor='mm')
                d.text((cx, PY+136), 'for school fees', font=F(R, 17), fill=MUTED, anchor='mm')
    elif si == 1:  # public explorer
        x, y, w = PX+70, PY+34, PW-140
        d.rounded_rectangle([x, y, x+w, y+220], radius=16, fill=PANEL, outline=LINE)
        d.text((x+28, y+26), 'PUBLIC EXPLORER', font=F(B, 16), fill=DIM)
        chip(d, x+w-138, y+14, 110, 34, '● PUBLIC', (70,24,34), (255,170,170), F(B,15))
        rows = [('From', 'Ana’s wallet'), ('To', 'Mom’s wallet'),
                ('Amount', '317.42 USDT'), ('Time', 'Today, 21:04')]
        for i, (k, v) in enumerate(rows):
            yy = y+70+i*38; a = ease(prog*1.7-i*0.16)
            if a <= 0: continue
            d.text((x+28, yy), k, font=F(R, 19), fill=MUTED)
            d.text((x+w-28, yy), v, font=F(B, 19), fill=RED if k=='Amount' else WHITE, anchor='ra')
    elif si == 2:  # edges
        boxes = [('DEPOSIT', '317.42', PX+44), ('SHIELDED POOL', 'hidden', cx-105), ('WITHDRAWAL', '317.42', PX+PW-254)]
        for i, (label, val, x) in enumerate(boxes):
            a = ease(prog*1.6-i*0.18); y = PY+92
            d.rounded_rectangle([x, y, x+210, y+104], radius=16, fill=PANEL,
                                outline=TEAL if i==1 else LINE, width=2)
            if a > 0.4:
                d.text((x+105, y+30), label, font=F(B, 15), fill=DIM, anchor='mm')
                d.text((x+105, y+66), val, font=F(B, 28), fill=TEAL if i==1 else WHITE, anchor='mm')
        arrow(d, PX+262, PY+144, cx-113); arrow(d, cx+113, PY+144, PX+PW-262)
        if prog > 0.45:
            dashed(d, PX+149, PY+226, PX+PW-149, PY+226)
            chip(d, cx-150, PY+238, 300, 36, 'same unique amount = link', (70,24,34), (255,170,170), F(B,16))
    elif si == 3:  # score breakdown
        x, y, w = PX+70, PY+36, PW-140
        rows = [('Non-round cents (.42)', '+45'), ('Odd whole number (317)', '+25')]
        for i, (k, v) in enumerate(rows):
            yy = y+i*64; a = ease(prog*1.6-i*0.2)
            d.rounded_rectangle([x, yy, x+w*a, yy+52], radius=12, fill=PANEL)
            if a > 0.65:
                d.text((x+24, yy+26), k, font=F(R, 20), fill=WHITE, anchor='lm')
                d.text((x+w-24, yy+26), v, font=F(B, 22), fill=AMBER, anchor='rm')
        yy = y+140
        d.line([(x, yy), (x+w, yy)], fill=LINE, width=2)
        if prog > 0.3:
            d.text((x+24, yy+38), 'Fingerprint risk', font=F(B, 22), fill=WHITE, anchor='lm')
            d.text((x+w-24, yy+38), '70 / 100  HIGH', font=F(B, 26), fill=RED, anchor='rm')
    elif si == 4:  # split timeline
        parts = [('Day 0', '107.42'), ('Day 2', '105.00'), ('Day 4', '105.00')]
        y = PY+86
        d.line([(PX+110, y), (PX+PW-110, y)], fill=LINE, width=3)
        for i, (day, val) in enumerate(parts):
            x = PX+130+i*210; a = ease(prog*1.6-i*0.2)
            d.ellipse([x-13, y-13, x+13, y+13], fill=TEAL if a>0.3 else LINE)
            if a > 0.35:
                d.rounded_rectangle([x-88, y+34, x+88, y+118], radius=14, fill=PANEL, outline=LINE)
                d.text((x, y+58), day, font=F(R, 17), fill=MUTED, anchor='mm')
                d.text((x, y+90), val, font=F(B, 27), fill=WHITE, anchor='mm')
        if prog > 0.35:
            d.text((cx, PY+248), '107.42 + 105.00 + 105.00  =  317.42 USDT  ✓',
                   font=F(B, 24), fill=GREEN, anchor='mm')
    elif si == 5:  # Mom device / pay address
        x, y, w = PX+70, PY+34, PW-140
        avatar(d, x+52, y+52, 34, 'M', GOLD)
        d.text((x+104, y+34), 'Mom’s device', font=F(B, 24), fill=WHITE)
        d.text((x+104, y+66), 'Keyring created locally', font=F(R, 18), fill=MUTED)
        d.rounded_rectangle([x, y+116, x+w, y+172], radius=12, fill=PANEL, outline=LINE)
        d.text((x+24, y+144), 'anoma1q…x7f4k9…m2p8…shielded', font=F(M, 21), fill=TEAL, anchor='lm')
        d.text((x+w-24, y+144), '184 chars', font=F(R, 17), fill=DIM, anchor='rm')
        rows = ['Real @anomaorg/anoma-app-sdk', 'Key never leaves her device']
        for i, txt in enumerate(rows):
            yy = y+196+i*34
            if prog > 0.22+i*0.12:
                d.text((x+6, yy), '✓', font=F(B, 20), fill=GREEN)
                d.text((x+36, yy), txt, font=F(R, 19), fill=WHITE)
    elif si == 6:  # shielded send + public view
        for i, val in enumerate(['107.42', '105.00', '105.00']):
            y = PY+52+i*62; a = ease(prog*1.5-i*0.18)
            chip(d, PX+56, y, 150, 44, val, PANEL, WHITE, F(B,19), LINE)
            if a > 0.3: arrow(d, PX+222, y+22, PX+300)
        sx, sy = PX+392, PY+118
        pts = [(sx, sy-72), (sx+58, sy-46), (sx+50, sy+34), (sx, sy+74), (sx-50, sy+34), (sx-58, sy-46)]
        d.polygon(pts, fill=(16,60,66), outline=TEAL, width=4)
        d.line([(sx-24, sy), (sx-6, sy+22), (sx+30, sy-26)], fill=GREEN, width=8, joint='curve')
        d.text((sx, sy+96), 'shielded pool', font=F(R, 16), fill=MUTED, anchor='ma')
        arrow(d, sx+70, sy, PX+PW-150)
        avatar(d, PX+PW-92, sy, 38, 'M', GOLD)
        d.text((PX+PW-92, sy+52), 'Mom', font=F(B, 19), fill=WHITE, anchor='ma')
        if prog > 0.4:
            d.text((cx, PY+252), 'Public view:  amount shielded · sender shielded · recipient shielded',
                   font=F(R, 18), fill=MUTED, anchor='mm')
    else:  # receipt
        x, y, w = PX+90, PY+28, PW-180
        d.rounded_rectangle([x, y, x+w, y+232], radius=16, fill=(242,246,255))
        d.text((x+30, y+28), 'SELECTIVE-DISCLOSURE RECEIPT', font=F(B, 16), fill=(100,112,145))
        rows = [('Amount', '317.42 USDT  ✓ revealed', (20,30,60)),
                ('Recipient', 'hidden', (130,140,170)),
                ('Note', 'hidden', (130,140,170)),
                ('Commitment', 'a91f…c204  ✓ verified', (20,30,60))]
        for i, (k, v, col) in enumerate(rows):
            yy = y+74+i*40
            if prog > 0.1+i*0.09:
                d.text((x+30, yy), k, font=F(R, 19), fill=(100,112,145))
                d.text((x+w-30, yy), v, font=F(B, 19), fill=col, anchor='ra')

def phone(d, si, prog, t):
    x, y, w, h = HX, HY, HW, HH
    d.rounded_rectangle([x, y, x+w, y+h], radius=34, fill=(13,19,42), outline=LINE, width=2)
    d.rounded_rectangle([x+w/2-42, y+14, x+w/2+42, y+28], radius=7, fill=PANEL)
    d.text((x+28, y+58), 'QuietSend', font=F(B, 26), fill=WHITE)
    d.ellipse([x+w-62, y+42, x+w-30, y+74], fill=GOLD)
    d.text((x+w-46, y+58), 'Q', font=F(B, 18), fill=(17,17,17), anchor='mm')
    # recipient + amount (constant context)
    d.rounded_rectangle([x+24, y+92, x+w-24, y+196], radius=16, fill=PANEL)
    d.text((x+44, y+116), 'TO', font=F(B, 14), fill=DIM)
    avatar(d, x+62, y+152, 20, 'M', GOLD)
    d.text((x+94, y+140), 'Mom', font=F(B, 22), fill=WHITE)
    d.text((x+94, y+168), 'school fees', font=F(R, 16), fill=MUTED)
    amt = '317.42'
    shown = amt[:max(1, int(min(1,prog*2.4)*len(amt)+1))] if si == 0 else amt
    d.text((x+w-44, y+140), shown, font=F(B, 30), fill=WHITE, anchor='ra')
    d.text((x+w-44, y+172), 'USDT', font=F(B, 16), fill=GOLD, anchor='ra')
    # state panel
    sy = y+216
    d.rounded_rectangle([x+24, sy, x+w-24, sy+176], radius=16, fill=PANEL2, outline=LINE)
    ix = x+44
    if si == 0:
        d.text((ix, sy+30), 'Ready to send', font=F(B, 21), fill=WHITE)
        d.text((ix, sy+66), 'One transfer, exact amount.', font=F(R, 17), fill=MUTED)
        d.text((ix, sy+98), 'But wait — who can see it?', font=F(R, 17), fill=AMBER)
    elif si == 1:
        chip(d, ix, sy+24, 248, 40, '● Visible to everyone', (70,24,34), (255,170,170), F(B,16))
        for i, txt in enumerate(['Sender: public', 'Amount: 317.42 public', 'Time: public']):
            d.text((ix, sy+86+i*32), txt, font=F(R, 18), fill=MUTED)
    elif si == 2:
        d.text((ix, sy+30), '⚠ Unique amount', font=F(B, 21), fill=AMBER)
        for i, txt in enumerate(['317.42 in…', '317.42 out…', 'Observers can link them.']):
            d.text((ix, sy+70+i*34), txt, font=F(R, 18), fill=WHITE if i<2 else MUTED)
    elif si == 3:
        risk = int(70*ease(prog*2.4))
        d.text((ix, sy+28), 'AMOUNT FINGERPRINT RISK', font=F(B, 14), fill=DIM)
        d.rounded_rectangle([ix, sy+58, x+w-44, sy+78], radius=10, fill=PANEL)
        if risk > 2:
            d.rounded_rectangle([ix, sy+58, ix+(w-88)*risk/100, sy+78], radius=10, fill=RED)
        d.text((ix, sy+96), f'{risk} / 100', font=F(B, 30), fill=RED)
        d.text((x+w-44, sy+100), 'HIGH', font=F(B, 20), fill=RED, anchor='ra')
        d.text((ix, sy+142), 'Round it, or split it.', font=F(R, 17), fill=MUTED)
    elif si == 4:
        parts = [('Day 0', '107.42'), ('Day 2', '105.00'), ('Day 4', '105.00')]
        for i, (day, val) in enumerate(parts):
            yy = sy+26+i*40
            if prog > 0.08+i*0.12:
                d.text((ix, yy), day, font=F(R, 18), fill=MUTED)
                d.text((x+w-44, yy), val, font=F(B, 19), fill=WHITE, anchor='ra')
        d.line([(ix, sy+146), (x+w-44, sy+146)], fill=LINE, width=2)
        d.text((ix, sy+156), 'Total', font=F(B, 18), fill=WHITE)
        d.text((x+w-44, sy+156), '317.42 ✓', font=F(B, 19), fill=GREEN, anchor='ra')
    elif si == 5:
        d.text((ix, sy+30), 'PAY ADDRESS', font=F(B, 14), fill=TEAL)
        d.text((ix, sy+62), 'anoma1q…x7f4k9…', font=F(M, 20), fill=WHITE)
        d.text((ix, sy+96), '…m2p8…shielded', font=F(M, 20), fill=WHITE)
        d.text((ix, sy+136), 'Verified ✓ · 184 chars', font=F(R, 17), fill=GREEN)
    elif si == 6:
        for i, val in enumerate(['107.42', '105.00', '105.00']):
            yy = sy+28+i*42; done = prog > 0.15+i*0.18
            d.ellipse([ix, yy, ix+24, yy+24], fill=GREEN if done else PANEL, outline=LINE)
            if done: d.text((ix+12, yy+12), '✓', font=F(B, 15), fill=(17,17,17), anchor='mm')
            d.text((ix+40, yy+2), val + ' shielded', font=F(R, 18), fill=WHITE if done else MUTED)
        d.text((ix, sy+150), 'Public sees: shielded', font=F(R, 16), fill=MUTED)
    else:
        d.text((ix, sy+30), 'FAMILY PROOF', font=F(B, 14), fill=TEAL)
        d.text((ix, sy+62), 'Amount: 317.42 ✓', font=F(R, 19), fill=WHITE)
        d.text((ix, sy+96), 'Address: hidden', font=F(R, 18), fill=MUTED)
        d.text((ix, sy+128), 'Note: hidden', font=F(R, 18), fill=MUTED)
    # CTA
    cta = ['Review transfer', 'Make it private', 'Check the amount', 'Split into parts',
           'Use this schedule', 'Send to Mom', 'Sending shielded…', 'Proof ready ✓'][si]
    d.rounded_rectangle([x+24, y+h-66, x+w-24, y+h-20], radius=23, fill=GOLD)
    d.text((x+w/2, y+h-43), cta, font=F(B, 19), fill=(17,17,17), anchor='mm')

def frame(gt):
    si = min(7, int(gt // SCENE)); lt = gt - si*SCENE; prog = clamp(lt/SCENE)
    img = Image.new('RGB', (W, H), BG); d = ImageDraw.Draw(img, 'RGBA')
    # header
    d.ellipse([64, 36, 92, 64], fill=GOLD)
    d.text((78, 50), 'Q', font=F(B, 17), fill=(17,17,17), anchor='mm')
    d.text((104, 50), 'QuietSend', font=F(B, 21), fill=WHITE, anchor='lm')
    d.text((W-64, 50), 'BNB Chain · AnomaPay', font=F(R, 17), fill=DIM, anchor='rm')
    d.line([(64, 80), (W-64, 80)], fill=LINE, width=1)
    step, title, body, sub = SCENES[si]
    a = ease(lt/0.6); dx = int((1-a)*-24)
    d.text((64+dx, 104), step, font=F(B, 16), fill=GOLD)
    ty = 134
    for line in wrap(d, title, F(B, 46), 700):
        d.text((64+dx, ty), line, font=F(B, 46), fill=WHITE); ty += 56
    for line in wrap(d, body, F(R, 22), 680):
        d.text((64+dx, ty+6), line, font=F(R, 22), fill=MUTED); ty += 31
    visual(d, si, prog, gt)
    phone(d, si, prog, gt)
    if si == 7:
        d.text((64, 614), 'Real Anoma SDK · shielded settlement is a labelled mock handoff in this demo.',
               font=F(R, 16), fill=DIM)
    # progress + subtitle
    d.rectangle([0, H-68, W, H-65], fill=LINE)
    d.rectangle([0, H-68, W*(gt/DUR), H-65], fill=GOLD)
    d.rectangle([0, H-65, W, H], fill=(0, 0, 0))
    d.text((W/2, H-32), sub, font=F(B, 23), fill=WHITE, anchor='mm')
    fade = min(clamp(lt/0.3), clamp((SCENE-lt)/0.3))
    if fade < 1:
        img = Image.blend(Image.new('RGB', (W, H), BG), img, 0.35+0.65*fade)
    return img

if __name__ == '__main__':
    sr = 44100; notes = [220, 261.63, 329.63, 392, 329.63, 261.63]
    with wave.open('music.wav', 'wb') as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(sr); frames = bytearray()
        for n in range(sr*DUR):
            t = n/sr; beat = t*2; idx = int(beat) % len(notes); lt = beat-int(beat)
            v = 0.13*math.exp(-lt*3.2)*math.sin(2*math.pi*notes[idx]*t) + 0.04*math.sin(2*math.pi*110*t)
            v *= min(1, t/1.5) * min(1, (DUR-t)/3)
            frames += struct.pack('<h', int(max(-1, min(1, v))*32767))
        wf.writeframes(bytes(frames))
    proc = subprocess.Popen(['ffmpeg', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
        '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', 'music.wav',
        '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '19', '-preset', 'medium',
        '-c:a', 'aac', '-shortest', 'pitch.mp4'],
        stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for f in range(FPS*DUR):
        proc.stdin.write(frame(f/FPS).tobytes())
    proc.stdin.close(); proc.wait(); print('pitch.mp4 done', proc.returncode)
