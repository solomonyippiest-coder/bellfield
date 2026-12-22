from face import *
# a black shape you take for a coat stand, until the face comes down out of the dark on its neck
m=Model('stilt'); B=m.bone; B('body',(0,1.0,-.10)); N=[(0,1.86,-.12),(0,2.20,-.10),(0,2.52,-.04),(0,2.80,.06)]
for i,q in enumerate(N): B('n%d'%i,q,'n%d'%(i-1) if i else 'body')
B('head',(0,2.98,.12),'n3'); B('jaw',(0,2.95,.16),'head'); e=m.ell;c=m.cone
m.chain([(0,.02,-.12),(0,.7,-.12),(0,1.35,-.12),(0,1.78,-.12)],[.24,.19,.17,.13],['body']*3,'black',.08); c((-.15,1.70,-.12),(.15,1.70,-.12),.075,.075,'body','black',.08)
for s,t in ((1,'L'),(-1,'R')): c(mx((.20,1.68,-.11),s),mx((.235,1.05,-.05),s),.055,.042,'body','black',.05); c(mx((.235,1.05,-.05),s),mx((.22,.52,.02),s),.040,.026,'body','black',.02); hand(m,(.22,.52,.02),(0,-1,.05),(-.2,0,1),s,'body','skin','nail',1.9,.0095,.030,.12,.9,k=.006)
m.chain([(0,1.72,-.12)]+N+[(0,3.03,.10)],[.075,.052,.043,.041,.043,.050],['body','n0','n1','n2','n3'],'skin',.04)
face(m,(0,3.08,.12),1.75,1.45,'gape','sunk',mw=.046,mh=.036,er=.0195,ex=.034,gaunt=1.3,glint=.0021,sag=-.003,nose=.7)
m.disp=lambda p,M:-(fbm(p*v(9,2,9),3,3)-.5)*.05*M.w(p,'black')-(fbm(p*10,2,5)-.5)*.008; m.mats=BASE; m.mesh(.0072,8000); m.bake(256); m.save('out/stilt.glb')
