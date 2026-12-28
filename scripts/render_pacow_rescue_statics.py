import sys
from PIL import Image, ImageDraw, ImageFont
F='/usr/share/fonts/opentype/inter/'
def font(w,s): return ImageFont.truetype(F+{'r':'Inter-Regular.otf','m':'Inter-Medium.otf','b':'Inter-Bold.otf','x':'Inter-ExtraBold.otf','s':'Inter-SemiBold.otf'}[w],s)
EMO=ImageFont.truetype('/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf',109)
def emoji(ch,size):
    im=Image.new('RGBA',(136,128),(0,0,0,0)); ImageDraw.Draw(im).text((0,0),ch,font=EMO,embedded_color=True)
    im=im.crop(im.getbbox()); r=size/im.height; return im.resize((int(im.width*r),size),Image.LANCZOS)
def wrap(d,text,f,w):
    out=[]
    for para in text.split('\n'):
        line=''
        for word in para.split(' '):
            t=(line+' '+word).strip()
            if d.textlength(t,font=f)<=w: line=t
            else: out.append(line); line=word
        out.append(line)
    return out
def block(img,d,text,f,x,y,w,fill,lh=1.3,align='l',emo=None):
    lines=wrap(d,text,f,w-(60 if emo else 0))
    for i,l in enumerate(lines):
        tw=d.textlength(l,font=f); xx=x if align=='l' else x+(w-tw)/2
        d.text((xx,y),l,font=f,fill=fill)
        if emo and i==len(lines)-1:
            e=emoji(emo,int(f.size*1.05)); img.paste(e,(int(xx+tw+12),int(y-2)),e)
        y+=f.size*lh
    return y
OUT=sys.argv[1]; SRC=sys.argv[2]

# ---- S1: notes app, Guarantee (winner format: black notes "Here's my promise")
bg=(11,10,16); img=Image.new('RGB',(1080,1350),bg); d=ImageDraw.Draw(img)
notes=Image.open(SRC+'/edbizblacknotesapp.jpg').convert('RGB')
img.paste(notes.crop((0,0,1080,150)),(0,0))            # real notes-app top bar (back/share icons)
check=notes.crop((130,545,195,610))                      # real yellow check
d.text((540,192),"2 January 2027 at 09:12",font=font('r',34),fill=(142,142,147),anchor='mm')
y=block(img,d,"Education Brands Doing $10k+/mo. I'll Put It In Writing:",font('b',62),132,245,840,'white',1.32)
y+=50
for t in ["We help you add 10-20 new students every single month",
          "We script, edit & launch your ads with you, then coach you every week",
          "If your ads don't break even, we work for free until they do"]:
    img.paste(check,(132,int(y)+2)); y=block(img,d,t,font('r',38),217,y,800,'white',1.42)+48
block(img,d,"Watch the short video and book your call",font('b',38),90,y+60,900,'white',1.35,'c',emo='👇')
img.save(OUT+'/JR1_static_notes_inwriting.png')

# ---- S2: black X-post, Contrarian (winner format: black tweet "referrals and content alone")
img=Image.new('RGB',(1080,1350),(0,0,0)); d=ImageDraw.Draw(img)
hdr=Image.open('/home/user/client-strategies/downloads/oschedule_batch3/S2_os3_xpost2027.png').convert('RGB').crop((70,212,510,346))
img.paste(hdr,(70,120))
d.text((958,165),"𝕏",font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',52),fill='white',anchor='mm')
y=300; f=font('r',37)
for p in ["Don't hire an agency to run your ads.",
          "A good one charges $5-10k a month on top of your ad spend. And the day you stop paying, everything stops.",
          "If your education brand does $10k+/mo, build it with us instead and own it forever.",
          "We script and edit your ads, build your page and follow-up, and coach you every week.",
          "If your ads don't break even, we work for free until they do."]:
    y=block(img,d,p,font('b',44) if p.startswith("Don't") else f,80,y,920,'white',1.32)+34
block(img,d,"Watch the short video and book your call",f,80,y+4,920,'white',1.32,emo='👇')
d.text((80,1245),"1 reply",font=font('b',30),fill=(113,118,123)); d.text((1000,1245),"x.com",font=font('b',30),fill=(113,118,123),anchor='ra')
img.save(OUT+'/JR2_static_xpost_noagency.png')

# ---- S3: photo + text boxes, Proof (winner format: A1 young pic text boxes)
ph=Image.open(SRC+'/iwannamakeyourads.jpg').convert('RGB')
img=ph.copy(); 
grad=Image.new('L',(1080,1350),0); gd=ImageDraw.Draw(grad)
for yy in range(640,1350): gd.line([(0,yy),(1080,yy)],fill=min(255,int((yy-640)/170*255)))
img=Image.composite(Image.new('RGB',(1080,1350),(9,7,12)),img,grad); d=ImageDraw.Draw(img)
PUR=(95,18,245)
def pill(cx,y,spans,fs,bgc,pad=18):
    f=font('x',fs); w=sum(d.textlength(t,font=f) for t,_ in spans); h=fs*1.25
    x0=cx-w/2-pad; d.rounded_rectangle([x0,y,cx+w/2+pad,y+h+pad*0.9],radius=14,fill=bgc)
    x=cx-w/2
    for t,c in spans: d.text((x,y+pad*0.35),t,font=f,fill=c); x+=d.textlength(t,font=f)
    return y+h+pad*0.9
y=130
for sp in [[("$250,000","#5f12f5"),(" added in 60 days","#111")],
           [("$4,000","#5f12f5"),(" in ads → ","#111"),("$71,000","#5f12f5")],
           [("$4k/mo","#5f12f5"),(" → ","#111"),("$60k/mo","#5f12f5"),(" in a year","#111")]]:
    y=pill(540,y,sp,50,'white')+14
y=pill(540,880,[("Education brands doing $10k+/mo.","white")],44,PUR)-4
y=pill(540,y,[("We build your ads with you.","white")],44,PUR)+26
y=block(img,d,"If your ads don't break even, we work for free until they do.",font('s',36),110,y,860,'white',1.35,'c')
block(img,d,"Watch the video and book your call",font('x',40),110,y+28,860,'white',1.35,'c',emo='👇')
d.text((1040,1320),"Results not typical",font=font('r',20),fill=(170,170,170),anchor='rb')
img.save(OUT+'/JR3_static_photo_proofstack.png')
print('ok')
