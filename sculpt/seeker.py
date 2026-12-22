from face import *
# plain black clothes, a head far too big for them, no eyes behind the hands
m=Model('seeker'); S,E,W=(.17,2.02,-.01),(.29,1.36,-.05),(.30,.70,.06); H,K,A=(.085,1.30,0),(.10,.70,.03),(.095,.07,-.01)
rig(m,(0,1.32,0),(0,1.45,0),(0,2.12,.0),(0,2.42,.05),S,E,W,H,K,A); e=m.ell;c=m.cone
e((0,1.36,0),(.115,.13,.085),'hips','black',.05); e((0,1.62,0),(.110,.24,.080),'torso','black',.06); e((0,1.88,0),(.145,.18,.092),'torso','black',.06); c((-.13,2.02,-.01),(.13,2.02,-.01),.048,.048,'torso','black',.04); c((0,2.0,0),(0,2.36,.01),.034,.034,'head','skin',.012)
for s in (1,-1):
    X=lambda q:mx(q,s); t='L' if s>0 else 'R'
    e(X(S),(.052,.054,.05),'uarm'+t,'black',.04); c(X(S),X(E),.042,.034,'uarm'+t,'black',.03); c(X(E),X(L(E,W,.93)),.034,.032,'farm'+t,'black',.02); c(X(L(E,W,.85)),X(W),.019,.018,'farm'+t,'skin',.006); hand(m,W,(.03,-1,.12),(-.1,.15,1),s,'hand'+t,'skin','nail',1.8,.0115,.040,.16,1.1,k=.007)
    c(X(H),X(K),.062,.050,'thigh'+t,'black',.05); c(X(K),X((.095,.10,.0)),.050,.046,'shin'+t,'black',.03); c(X((.095,.045,-.05)),X((.105,.040,.15)),.038,.036,'foot'+t,'shoe',.03)
face(m,(0,2.56,.03),2.05,1.08,'thin','sunk',mw=.064,mh=.0036,er=.0215,ex=.034,nose=.55,glint=0,gaunt=.8)
m.disp=lambda p,M:-(fbm(p*v(14,6,14),3,3)-.5)*.022*M.w(p,'black'); m.mats=BASE; m.mesh(.0066,8000); m.bake(256); m.save('out/seeker.glb')
