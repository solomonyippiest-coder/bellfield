from lib import *
# the black one, once it has decided. the same plain shape, but now it has arms, and they are far too long
m=Model('grab'); B=m.bone; B('body',(0,1.0,0)); B('head',(.045,2.02,.10),'body'); c=m.cone; e=m.ell
m.chain([(.03,.0,-.16),(.02,.75,-.10),(-.01,1.30,0),(0,1.55,.05)],[.235,.215,.215,.180],'body','black',.12)
c((-.190,1.50,.05),(.195,1.56,.05),.115,.110,'body','black',.16)
m.chain([(0,1.58,.05),(.035,1.80,.10),(.060,1.96,.16)],[.115,.080,.085],['body','head'],'black',.14)
e((.095,2.14,.19),(.142,.215,.140),'head','black',.12,rot(0,0,-14))
for s,q in ((1,((.25,1.55,.05),(.50,1.86,.34),(.33,1.62,1.00))),(-1,((-.24,1.49,.05),(-.60,1.30,.36),(-.36,1.34,1.12)))):
    m.chain(list(q),[.088,.056,.044],['body','body'],'black',.06)
    w=np.array(q[2]); 
    for i in range(4):
        a=(i-1.5)*.30; k=w+np.array((np.sin(a)*.17,.035-.03*abs(i-1.5),np.cos(a)*.20)); t=k+np.array((np.sin(a)*.13,-.10,.17)); m.chain([tuple(w),tuple(k),tuple(t)],[.040,.021,.009],['body','body'],'black',.012)
    k=w+np.array((-s*.13,-.02,.07)); m.chain([tuple(w),tuple(k),tuple(k+np.array((-s*.03,-.07,.12)))],[.036,.022,.010],['body','body'],'black',.012)
HC,HR=np.array((.095,2.14,.19),F),rot(0,0,-14)
def eyes(p,n,cv,col):
    q=(p-HC)@HR; o=np.zeros(len(p),bool)
    for x,y,w,h in ((-.060,-.010,.036,.026),(.058,-.024,.032,.024)): # wide open now
        a=(q[:,0]-x)/w; b=(q[:,1]-y)/h; o|=(a*a+b*b<1)&~(a*a+b*b<.13)
    return np.where((o&(q[:,2]>0))[:,None],rgb(150,140,150),col)
m.paint=[eyes]; m.warps=[((.095,2.13,.26),.20,2.4)]
m.mats=dict(black=solid(9,6,12)); m.mesh(.009,3600); m.bake(512,relief=0,ao=0); m.save('out/grab.glb')
