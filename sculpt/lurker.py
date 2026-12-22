from face import *
# a naked person made too long, who has been standing there a while
m=Model('lurker'); S,E,W=(.185,1.93,-.02),(.235,1.27,-.05),(.235,.60,.03); H,K,A=(.080,1.16,0),(.095,.62,.02),(.085,.07,-.02)
rig(m,(0,1.18,0),(0,1.32,0),(0,2.10,.0),(0,2.26,.03),S,E,W,H,K,A); e=m.ell;c=m.cone
e((0,1.20,0),(.120,.115,.090),'hips','skin',.05); e((0,1.42,0),(.105,.20,.080),'torso','skin',.07); e((0,1.74,-.005),(.150,.24,.100),'torso','skin',.08); c((-.14,1.935,-.015),(.14,1.935,-.015),.046,.046,'torso','skin',.05); c((0,1.93,0),(0,2.26,.005),.043,.040,'head','skin',.04)
for s in (1,-1):
    X=lambda q:mx(q,s); t='L' if s>0 else 'R'
    e(X(S),(.052,.054,.05),'uarm'+t,'skin',.04); c(X(S),X(E),.038,.029,'uarm'+t,'skin',.03); c(X(E),X(W),.030,.019,'farm'+t,'skin',.02); hand(m,W,(0,-1,.05),(-.2,.0,1),s,'hand'+t,'skin','nail',1.9,.0095,.030,.12,.9,k=.006)
    c(X(H),X(K),.070,.044,'thigh'+t,'skin',.05); c(X(K),X(A),.044,.027,'shin'+t,'skin',.03); c(X((.085,.040,-.05)),X((.095,.028,.13)),.032,.026,'foot'+t,'skin',.03)
face(m,(0,2.385,.03),1.45,1.30,'gape','sunk',mw=.026,mh=.011,er=.0185,ex=.035,gaunt=1.25,glint=.0026,sag=.003,nose=.7)
m.disp=lambda p,M:-(fbm(p*9,2,3)-.5)*.010; m.mats=BASE; m.mesh(.0062,8000); m.bake(256); m.save('out/lurker.glb')
