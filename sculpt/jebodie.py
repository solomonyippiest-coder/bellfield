from face import *
# a big black heap. somebody's happy face is on the front of it
m=Model('jebodie'); S,E,W=(.50,1.55,.0),(.72,1.02,-.02),(.70,.46,.14); H,K,A=(.22,.72,0),(.25,.40,.04),(.24,.08,-.02)
rig(m,(0,.80,0),(0,1.0,0),(0,1.62,.10),(0,1.50,.24),S,E,W,H,K,A); e=m.ell;c=m.cone
e((0,.92,0),(.46,.36,.38),'hips','black',.12); e((0,1.25,-.02),(.53,.46,.40),'torso','black',.14); e((0,1.72,-.04),(.40,.42,.32),'head','black',.14)
for s in (1,-1):
    X=lambda q:mx(q,s); t='L' if s>0 else 'R'
    e(X(S),(.17,.19,.17),'uarm'+t,'black',.12); c(X(S),X(E),.135,.105,'uarm'+t,'black',.08); c(X(E),X(W),.105,.060,'farm'+t,'black',.06); hand(m,W,(0,-1,.2),(-.25,.1,1),s,'hand'+t,'skin','nail',2.0,.020,.062,.25,1.0,k=.012)
    c(X(H),X(K),.19,.15,'thigh'+t,'black',.10); c(X(K),X(A),.15,.11,'shin'+t,'black',.08); c(X((.24,.07,-.04)),X((.26,.06,.17)),.09,.08,'foot'+t,'black',.05)
face(m,(0,1.68,.115),3.0,.96,'smile','sunk',mw=.060,mh=.0150,er=.0175,ex=.036,nose=.7,glint=.0020,gaunt=.7)
def disp(p,M): k=M.w(p,'black'); return -(noise(p*v(26,7,26)+fbm(p*6,2,3)[:,None]*2,3)-.4)*.060*k
m.disp=disp; m.mats=BASE; m.mesh(.0095,9000); m.bake(256); m.save('out/jebodie.glb')
