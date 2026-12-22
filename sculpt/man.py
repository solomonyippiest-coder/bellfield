from face import *
m=Model('man'); S,E,W=(.185,1.445,-.01),(.245,1.155,-.03),(.255,.885,.045); H,K,A=(.095,.92,0),(.105,.50,.015),(.105,.085,-.02)
rig(m,(0,.95,0),(0,1.06,0),(0,1.545,.005),(0,1.60,.03),S,E,W,H,K,A); e=m.ell;c=m.cone
e((0,.95,0),(.165,.12,.115),'hips','coat',.05); e((0,1.12,.0),(.160,.17,.112),'torso','coat',.06); e((0,1.33,-.005),(.185,.17,.120),'torso','coat',.06); c((-.15,1.445,-.01),(.15,1.445,-.01),.062,.062,'torso','coat',.05)
e((0,.80,-.002),(.168,.30,.122),'hips','coat',.05); m.box((0,.50,0),(.30,.17,.30),'hips','lid',.004,op='sub'); c((0,.95,0),(0,.80,0),.07,.07,'hips','trouser',.01); c((0,1.45,.0),(0,1.58,.012),.052,.049,'head','skin',.025)
for s in (1,-1):
    X=lambda q:mx(q,s); t='L' if s>0 else 'R'
    c(X((.012,1.505,.070)),X((.060,1.490,-.03)),.016,.022,'torso','coat',.008)
    e(X(S),(.058,.058,.058),'uarm'+t,'coat',.05); c(X(S),X(E),.060,.050,'uarm'+t,'coat',.03); c(X(E),X(L(E,W,.92)),.050,.046,'farm'+t,'coat',.03); c(X(L(E,W,.85)),X(W),.026,.024,'farm'+t,'skin',.008)
    hand(m,W,(.02,-1,.14),(-.2,.1,1),s,'hand'+t,'skin','nail',1.0,.0105,.032,.45,1.0,k=.006)
    c(X(H),X(K),.080,.060,'thigh'+t,'trouser',.05); c(X(K),X((.107,.11,-.015)),.060,.056,'shin'+t,'trouser',.03); c(X((.105,.045,-.055)),X((.112,.042,.10)),.042,.040,'foot'+t,'shoe',.03); e(X((.114,.044,.135)),(.046,.034,.060),'foot'+t,'shoe',.03)
face(m,(0,1.690,.012),1.12,1.03,'smile','stare',mw=.053,mh=.0105,er=.0172,ex=.034,pup=.0040,hair=True)
m.disp=lambda p,M:-(fbm(p*v(7,2.4,7),2,6)-.5)*.022*sum(M.w(p,'coat','trouser')) # a plain dark coat: the face is the only thing to look at
m.mats=dict(BASE,coat=lambda p,n,c:ramp(fbm(p*5,2,2),(30,29,31),(44,42,44)),trouser=BASE['black'],lid=solid(10,10,10),button=solid(60,58,54))
m.mesh(.0055,8000); m.bake(256); m.save('out/man.glb')
