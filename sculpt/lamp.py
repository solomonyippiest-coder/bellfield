from lib import *
# a street lamp from somewhere that had streets
m=Model('lamp'); m.bone('body',(0,1,0)); c=m.cone; e=m.ell; b=m.box
c((0,0,0),(0,.10,0),.26,.24,'body','iron',.02); c((0,.10,0),(0,.62,0),.15,.085,'body','iron',.05); c((0,.6,0),(0,3.0,0),.055,.042,'body','iron',.03)
for y,r in ((.66,.095),(1.05,.07),(2.70,.068),(3.0,.085)): e((0,y,0),(r,.030,r),'body','iron',.015)
c((-.24,2.78,0),(.24,2.78,0),.020,.020,'body','iron',.01)
c((0,3.0,0),(0,3.10,0),.05,.15,'body','iron',.01)
b((0,3.30,0),(.125,.21,.125),'body','glass',.004,None,.02)
for x in (-1,1):
    for z in (-1,1): c((x*.115,3.07,z*.115),(x*.165,3.54,z*.165),.016,.016,'body','iron',.004)
c((0,3.53,0),(0,3.74,0),.235,.06,'body','iron',.01); e((0,3.80,0),(.04,.06,.04),'body','iron',.01)
m.mats=dict(iron=lambda p,n,cv:ramp(fbm(p*14,3,3),(10,10,12),(30,30,34)),glass=solid(255,226,150)); m.mesh(.011,900); m.bake(128,ao=.6); m.save('out/lamp.glb')
