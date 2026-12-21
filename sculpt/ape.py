from lib import *
# the player: a soft round gorilla. big head, bead eyes, mittens
def fur(p,n,c):
    st=noise(p*v(60,18,60),3)*.6+noise(p*v(120,34,120),9)*.4; return ramp(st*.8+fbm(p*5,3,5)*.25,(92,90,94),(150,146,150),(206,202,204))
def skin(p,n,c): return ramp(fbm(p*11,3,8)*.7+noise(p*60)*.3,(150,112,98),(188,146,126),(214,174,152))
def build():
    m=Model('ape'); S,E,W=(.225,1.235,-.01),(.415,.90,.0),(.50,.53,.10); H,K,A=(.11,.56,0),(.125,.32,.05),(.125,.075,-.01)
    rig(m,(0,.62,0),(0,.80,0),(0,1.37,.0),(0,1.455,.12),S,E,W,H,K,A); e=m.ell;c=m.cone
    e((0,.70,.01),(.265,.22,.235),'hips','fur',.08); e((0,.92,.02),(.275,.25,.24),'torso','fur',.12); e((0,1.17,0),(.215,.19,.175),'torso','fur',.12); c((0,1.2,0),(0,1.42,0),.17,.17,'torso','fur',.10)
    e((0,.86,.195),(.165,.185,.078),'torso','skin',.05)
    e((0,1.555,-.015),(.248,.222,.215),'head','fur',.05); e((0,1.765,-.03),(.06,.040,.07),'head','fur',.08); e((0,1.545,.120),(.150,.110,.095),'head','skin',.02)
    for s in (1,-1):
        X=lambda q:mx(q,s); t='L' if s>0 else 'R'
        e(X((.068,1.590,.128)),(.095,.088,.082),'head','skin',.03)
        e(X((.262,1.60,-.01)),(.045,.072,.055),'head','fur',.02); e(X((.274,1.598,.020)),(.028,.047,.032),'head','skin',.01)
        e(X((.082,1.572,.198)),(.0370,.0430,.0220),'head','eye',.002)
        pass
        e(X(S),(.085,.085,.08),'uarm'+t,'fur',.08); c(X(S),X(E),.072,.058,'uarm'+t,'fur',.05); c(X(E),X(L(E,W,.5)),.058,.066,'farm'+t,'fur',.04); c(X(L(E,W,.5)),X(W),.066,.050,'farm'+t,'fur',.04)
        w=np.array(W); dn=np.array((.10,-.97,.16)); dn/=np.linalg.norm(dn); fw=np.array((-.12,.15,1.0)); fw-=dn*(fw@dn); fw/=np.linalg.norm(fw); sd=np.cross(dn,fw); q=lambda a,b,c_:tuple((w+dn*a+fw*b+sd*c_)*np.array((s,1,1)))
        e(q(.055,0,0),(.052,.062,.066),'hand'+t,'skin',.03)
        for i,z in enumerate((-.050,-.017,.017,.050)): l=(.85,1.05,1.05,.85)[i]; m.chain([q(.085,z,0),q(.085+.05*l,z*1.10,-.010),q(.085+.085*l,z*1.08,-.032)],[.0260,.0250,.0215],'hand'+t,'skin',.009)
        m.chain([q(.03,.055,-.005),q(.072,.088,-.02),q(.105,.090,-.035)],[.027,.0245,.0205],'hand'+t,'skin',.012)
        c(X(H),X(K),.100,.082,'thigh'+t,'fur',.07); c(X(K),X(A),.082,.066,'shin'+t,'fur',.05); e(X((.130,.055,.045)),(.066,.052,.100),'foot'+t,'skin',.03)
        for i in range(3): e(X((.095+.036*i,.040,.140-.006*abs(i-1))),(.022,.024,.026),'foot'+t,'skin',.010)
    e((0,1.500,.185),(.088,.058,.060),'head','skin',.03); e((0,1.458,.165),(.070,.032,.060),'jaw','skin',.016); e((0,1.532,.240),(.027,.016,.012),'head','lip',.006)
    m.disp=lambda p,M:-(noise(p*v(26,11,26)+fbm(p*7,2,4)[:,None]*1.4,3)-.35)*.026*M.w(p,'fur')*np.clip((.02-p[:,2])*8*(p[:,1]>1.36)+(p[:,1]<=1.36),.12,1)
    m.mats=dict(fur=fur,skin=skin,lip=lambda p,n,c:skin(p,n,c)*.55,mouth=solid(54,20,20),eye=solid(14,11,12))
    def eyes(p,n,c,col):
        E=M_eye(p); x,y=p[:,0],p[:,1]
        for s in (1,-1):
            d=np.hypot(x-.082*s-.012,y-1.590); f=E&(x*s>0); col=np.where((f&(d<.0105))[:,None],rgb(255,255,255),col); d=np.hypot(x-.082*s+.012,y-1.556); col=np.where((f&(d<.0055))[:,None],rgb(170,170,176),col)
            b=np.clip(1-np.hypot((x-.132*s)/1.3,y-1.512)/.028,0,1)*(p[:,2]>.10)*.7*(~E); col=col*(1-b[:,None])+b[:,None]*rgb(236,120,116)
        k=(np.abs(y-(1.476+x*x*8))<.0042)&(np.abs(x)<.044)&(p[:,2]>.17); return np.where(k[:,None],rgb(60,24,24),col)
    M_eye=lambda p:m.w(p,'eye')>.5
    m.paint=[eyes]; m.groups=lambda n:0 if n=='fur' else 1; return m
if __name__=='__main__':
    m=build(); m.warps=[((0,1.55,.10),.24,1.8)]; m.mesh(.0066,8000); m.bake(256); m.save('out/ape.glb')
