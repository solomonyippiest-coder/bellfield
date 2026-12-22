"""The screen that comes up when somebody screams: python3 hear.py out/eyes.png out/hear.jpg  (eyes.png is a close render of the man's own face)"""
import sys, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
R=np.random.default_rng(11); W,H=640,270; D='/usr/share/fonts/truetype/'
def face(flip):
    im=Image.open(sys.argv[1]).convert('L').crop((478,238,1082,520))
    if flip: im=im.transpose(Image.FLIP_LEFT_RIGHT)
    im=im.resize((W,H),Image.BICUBIC).filter(ImageFilter.GaussianBlur(5)); a=np.asarray(im,float)/255
    a=np.clip((a-.14)*1.75,0,1)**1.15; Y,X=np.mgrid[0:H,0:W].astype(float)
    n=np.asarray(Image.fromarray((R.random((H//9,W//3))*255).astype('u1')).resize((W,H),Image.BICUBIC),float)/255-.5 # hair-like streaks hanging down
    wob=n*16
    def almond(cx,cy,w,h,t):
        x=(X-cx+wob*.5)/w; y=(Y+wob-cy-(X-cx)*t)/h; return x*x+np.abs(y)**1.5*(1+.9*np.abs(x))
    a=a*(.80+.75*(n+.5)); eyes=[(150,112,104,58,.06),(494,104,112,64,-.05)]
    if flip: eyes=[(W-x,y,w,h,-t) for x,y,w,h,t in eyes]
    for x,y,w,h,t in eyes: a*=1/(1+np.exp((1.05-almond(x,y,w,h,t))*14))
    brow=lambda cx,s:np.exp(-(((X-cx)/92)**4+((Y+wob*.8-(26+s*(X-cx)))/13)**4)); a*=1-.97*np.clip(brow(148,.05)+brow(500,-.09),0,1)
    side=np.clip((Y-150)/110,0,1)*np.exp(-((X-(252 if not flip else W-252))/36)**2); a*=1-.95*np.clip(side*1.6,0,1) # one side of the nose is simply gone
    a*=np.clip(np.minimum(X,W-X)/46,0,1)**.6
    g=Image.new('L',(W,H),0); d=ImageDraw.Draw(g) # what is left of the light in them: broken rings, one bright point
    for k,(x,y,w,h,t) in enumerate(eyes):
        r=33+k*3
        for s,e,wd in ((150,214,5),(-52,18,8),(30,58,4)): d.arc((x-r,y-r+2,x+r,y+r+2),s,e,fill=225,width=wd)
        d.ellipse((x+4,y-19,x+17,y-6),fill=255)
        for q in range(9): u=R.uniform(-.2,1.0); x0=x+36+u*30; y0=y+12+u*16; d.line((x0,y0,x0+R.uniform(4,13),y0+R.uniform(-8,8)),fill=190,width=2)
    gl=np.asarray(g.filter(ImageFilter.GaussianBlur(1.1)),float)/255; gl*=np.clip(1.15-np.abs(wob)/9,.25,1); a=np.maximum(a*.86,gl)
    c=np.stack([a*216+12,a*204+8,a*226+18],-1)
    o=Image.new('L',(W,H),0); d=ImageDraw.Draw(o); f=ImageFont.truetype(D+'dejavu/DejaVuSansMono-Bold.ttf',23)
    for p,t in (((52,14),'PLAY'),((470,14),'SLP'),((432,40),'3:07 AM'),((418,218),'NOV 02.88')): d.text(p,t,255,font=f)
    d.polygon([(530,18),(530,38),(546,28)],fill=255); o=np.asarray(o.filter(ImageFilter.GaussianBlur(.9)),float)[...,None]/255; sh=np.roll(o,(2,3),(0,1)); c=c*(1-sh*.8); return c*(1-o)+o*np.array([214,214,206])
def tape(c,noise=13):
    h,w,_=c.shape; c=c.copy(); k=np.array([1,2,3,4,5.]);k/=k.sum() # smear to the right, colour more than light
    for ch,n in ((0,3),(1,1),(2,5)):
        for _ in range(n): c[...,ch]=.55*c[...,ch]+.45*np.roll(c[...,ch],2,1)
    for y in range(h): c[y]=np.roll(c[y],int(round(1.6*np.sin(y*.05)+R.normal(0,.5))),0)
    c*=np.where(np.arange(h)%3==2,1-noise*.013,1+noise*.004)[:,None,None]; g=R.normal(0,noise,(h,w//2)).repeat(2,1)[:,:w,None]; return c+g
def dropout(c,y):
    for q in range(5): yy=y+q*3; a=R.random(c.shape[1])>.45; a=np.repeat(a[::22],22)[:c.shape[1]]; a=np.pad(a,(0,c.shape[1]-len(a))); c[yy:yy+1+q%2,a]=c[yy:yy+1+q%2,a]*.3+165
    return c
f1=dropout(tape(face(False)),248); f2=dropout(tape(face(True)),244)
b=Image.new('RGB',(W*2,360),(28,76,176)); d=ImageDraw.Draw(b); F=ImageFont.truetype(D+'liberation/LiberationSans-BoldItalic.ttf',128); t='IT CAN HEAR YOU'; l=d.textbbox((0,0),t,font=F); x=W-(l[2]+l[0])/2; y=180-(l[3]+l[1])/2
d.text((x+7,y+8),t,(6,10,26),font=F,stroke_width=8,stroke_fill=(6,10,26)); d.text((x,y),t,(250,230,36),font=F,stroke_width=5,stroke_fill=(10,12,14)); b=np.asarray(b.resize((W,180),Image.LANCZOS),float)
o=np.vstack([f1,tape(b,6),f2]); Image.fromarray(np.clip(o,0,255).astype('u1')).save(sys.argv[2],quality=80)
