from lib import *
# one shape, one colour. no arms, no mouth, no detail: it is too tall for the room, so it has bent its head to fit, and it looks at you
m=Model('shade'); B=m.bone; B('body',(0,1.0,0)); B('head',(.045,2.02,.0),'body'); c=m.cone; e=m.ell
m.chain([(.03,.0,0),(.02,.75,0),(-.01,1.30,0),(0,1.52,0)],[.250,.225,.215,.170],'body','black',.12)
c((-.150,1.430,0),(.160,1.520,0),.120,.110,'body','black',.16)
m.chain([(0,1.55,0),(.035,1.80,0),(.060,1.98,.01)],[.115,.078,.085],['body','head'],'black',.14)
e((.100,2.175,.02),(.142,.215,.140),'head','black',.12,rot(0,0,-14))
HC,HR=np.array((.100,2.175,.02),F),rot(0,0,-14)
def eyes(p,n,cv,col): # two heavy lids. barely lighter than the rest of it, not level, too low and too far apart
    q=(p-HC)@HR; o=np.zeros(len(p),bool)
    for x,y,w,h in ((-.060,-.010,.034,.0190),(.058,-.024,.030,.0170)):
        a=(q[:,0]-x)/w; b=(q[:,1]-y)/h; eye=(a*a+(b*1.0)**2<1)&(b<.62-.30*a*a); pup=(a*a*3.4+(b-.12)**2*1.05<.62); o|=eye&~pup
    return np.where((o&(q[:,2]>0))[:,None],rgb(82,74,87),col)
m.paint=[eyes]; m.warps=[((.10,2.16,.10),.20,2.4)]
m.mats=dict(black=solid(9,6,12)); m.mesh(.010,1800); m.bake(512,relief=0,ao=0); m.save('out/shade.glb')
