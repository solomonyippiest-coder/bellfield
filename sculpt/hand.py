from lib import *; import ape
m=Model('hand'); B=m.bone
# right hand once turned to face -z: fingers +z, palm down, thumb +x
B('wrist',(0,0,0)); P=.046
for i,z in enumerate((-.8,-.27,.27,.8)): B('f%d0'%i,(z*P*1.08,0,P*2.1),'wrist'); B('f%d1'%i,(z*P*1.08*1.12,-.012,P*2.1+.055*(.8,1,1.06,.95)[i]),'f%d0'%i)
B('f40',(P*1.35,-P*.45,P*1.2),'wrist'); B('f41',(P*1.75,-P*.75,P*1.95),'f40')
m.cone((0,0,-.30),(0,0,-.10),.062,.052,'wrist','fur',.03); m.cone((0,0,-.10),(0,.0,.02),.052,.038,'wrist','fur',.03); m.ell((0,.012,.035),(.044,.026,.05),'wrist','fur',.02)
hand(m,(0,0,0),(0,0,1),(1,0,0),1,'wrist','skin','skin',.86,.0225,P,.42,1.08,'f%d%d')
m.ell((.020,-.018,.045),(.024,.016,.034),'wrist','skin',.012); m.ell((-.022,-.016,.05),(.02,.013,.036),'wrist','skin',.012)
def fur(p,n,c): return ape.fur(p[:,[0,2,1]],n,c)
def disp(p,M):
    f,s=M.w(p,'fur','skin'); cl=noise(p*v(48,48,13)+fbm(p*14,2,4)[:,None]*1.2,3); q=np.abs(((p[:,2]-.118)/.0215)%1-.5); return -(cl-.35)*.013*f-(fbm(p*30,2,7)-.5)*.003*s
m.disp=disp; m.mats=dict(fur=fur,skin=lambda p,n,c:ape.skin(p*2.2,n,c),nail=lambda p,n,c:ramp(noise(p*300),(28,22,20),(58,48,42)))
m.groups=lambda n:0 if n=='fur' else 1; m.warps=[((0,-.01,.15),.11,1.5)]
m.mesh(.0026,3600); m.bake(192); m.save('out/hand.glb',.006)
