from face import *
# one ordinary face. there are hundreds of it, so it has to be very cheap, and all of them have to be exactly the same
m=Model('same'); m.bone('body',(0,-.9,0)); m.bone('head',(0,-.3,0),'body'); m.bone('jaw',(0,-.2,.05),'head')
face(m,(0,0,0),4.0,1.0,'thin','sunk',mw=.058,mh=.0042,er=.0200,ex=.034,glint=.0032,nose=.8,gaunt=.8)
m.cone((0,-.30,-.05),(0,-.62,-.08),.19,.22,'head','skin',.12); m.ell((0,-.72,-.10),(.52,.17,.20),'body','skin',.16)
m.box((0,0,-.62),(1.5,1.5,.50),'head','skin',.01,op='sub') # nobody ever sees the back
m.mats=BASE; m.mesh(.022,340); m.bake(256); m.save('out/same.glb')
