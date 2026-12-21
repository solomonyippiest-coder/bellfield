from lib import *
# hangs from y=1.05; mouth at 0
m=Model('bell'); m.bone('root',(0,1.05,0)); m.bone('clap',(0,.80,0),'root'); e=m.ell;c=m.cone
ys=np.array([0,.03,.09,.18,.32,.48,.62,.70,.75,.78]); rs=np.array([.445,.450,.415,.355,.300,.268,.245,.205,.120,.0])
def prof(p): return np.interp(p[:,1],ys,rs)
def shell(p):
    r=np.hypot(p[:,0],p[:,2]); o=(r-prof(p))*.86; i=(r-prof(np.stack([p[:,0],p[:,1]+.035,p[:,2]],1))+.032)*.86; return np.maximum(np.maximum(o,-i),np.maximum(-p[:,1],p[:,1]-.775))
m.fun(shell,(0,.39,0),.62,'root','bronze',.004)
for y,r in ((.115,.012),(.165,.009),(.585,.010),(.625,.008)): m.fun(lambda p,y=y,r=r:np.hypot(np.hypot(p[:,0],p[:,2])-np.interp(y,ys,rs),p[:,1]-y)-r,(0,y,0),.50,'root','bronze',.008)
for a in range(6): t=a/6*6.283; X=lambda r,y:(np.cos(t)*r,y,np.sin(t)*r); m.chain([X(.085,.755),X(.115,.83),X(.060,.90)],[.024,.022,.026],['root']*2,'bronze',.012)
e((0,.90,0),(.075,.035,.075),'root','bronze',.02); m.box((0,.985,0),(.34,.060,.070),'root','wood',.012); 
for s in (1,-1): m.box((.15*s,.965,0),(.022,.088,.084),'root','iron',.004); c((.33*s,.985,0),(.43*s,.985,0),.030,.028,'root','iron',.004)
c((0,.80,0),(0,.16,0),.016,.022,'clap','iron',.01); e((0,.13,0),(.060,.070,.060),'clap','iron',.02); c((0,.08,0),(0,-.02,0),.020,.012,'clap','iron',.01)
# a ring of small faces cast into the waist, all with their mouths open
for i in range(9):
    t=(i+.5)/9*6.283; ct,st=np.cos(t),np.sin(t); Q=lambda u,y,o:(ct*(np.interp(y,ys,rs)+o)-st*u,y,st*(np.interp(y,ys,rs)+o)+ct*u)
    e(Q(0,.40,.002),(.052,.068,.052),'root','bronze',.022)
    for s in (1,-1): e(Q(.020*s,.418,.052),(.0125,.0125,.0125),'root','pit',.006,op='sub')
    e(Q(0,.372,.050),(.015,.025,.015),'root','pit',.006,op='sub')
def bronze(p,n,cv): 
    q=ramp(fbm(p*8,4,3),(52,40,22),(112,84,42),(168,130,66)); g=np.clip((fbm(p*v(9,3,9),4,7)-.47)*4,0,1)[:,None]*.75; return q*(1-g)+g*rgb(66,112,92)
m.disp=lambda p,M:-(noise(p*55,3)-.5)*.004-(fbm(p*9,3,5)-.5)*.010
m.mats=dict(bronze=bronze,pit=solid(12,9,6),iron=lambda p,n,c:ramp(fbm(p*16),(30,22,18),(92,56,36)),wood=lambda p,n,c:ramp(noise(p*v(6,60,60),3),(48,32,20),(104,76,48)))
m.mesh(.0066,4200); m.bake(192); m.save('out/bell.glb')
