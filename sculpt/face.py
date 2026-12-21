from lib import *
def face(m,c,s=1.,ln=1.,mouth='smile',eyes='stare',mw=.050,mh=.013,er=.0165,ex=.034,bone='head',jaw='jaw',pup=.0042,hair=False,nose=1.):
    """an ordinary human face, c = centre of the head, s = 1 is life size; everything wrong with it is in the numbers"""
    c=np.array(c,float); P=lambda x,y,z:tuple(c+np.array((x,y*ln,z))*s); e=lambda p,r,b,mt,k=.03,R=None,op='add':m.ell(P(*p),(r[0]*s,r[1]*s*ln,r[2]*s),b,mt,k*s,R,op)
    e((0,.018,-.005),(.077,.098,.092),bone,'skin',.03); e((0,-.055,.022),(.056,.058,.060),jaw,'skin',.045); e((0,-.094,.052),(.024,.017,.020),jaw,'skin',.03)
    for q in (1,-1):
        e((q*.047,-.018,.055),(.024,.022,.024),bone,'skin',.03); e((q*.0785,.0,-.005),(.009,.027,.016),bone,'skin',.007)
        if eyes!='none':
            e((q*ex,.022,.083),(er*1.22,er*1.12,.017),bone,'hole',.006,op='sub')
            if eyes=='stare': m.ell(P(q*ex,.022,.0665),(er*s,er*s,er*s),bone,'eye',.0008*s)
        else: e((q*ex,.022,.090),(er*1.2,er,.010),bone,'skin',.012,op='sub')
    m.cone(P(0,.020,.082),P(0,-.022,.101),.0065*s*nose,.0105*s*nose,bone,'skin',.012*s)
    for q in (1,-1): e((q*.008,-.025,.096),(.007,.006,.009),bone,'skin',.006); e((q*.0052,-.031,.102),(.0032,.0032,.006),bone,'hole',.0015,op='sub')
    my=-.056; cu=6.5
    if mouth=='smile':
        def lipf(p,g=0.):
            q=(p-c)/s; x=q[:,0]; y=q[:,1]/ln-(my+cu*x*x); h=mh*np.clip(1-(x/mw)**2,0,1)**.5; return (np.maximum(np.abs(y)-h+g,np.maximum(np.abs(x)-mw,.02-q[:,2])))*s*.55
        m.fun(lipf,P(0,my+.008,.06),.085*s*max(1,ln),jaw,'gum',.002*s,'sub')
        sc_=v(.066,.105*ln,.068)*s
        m.fun(lambda p:np.maximum(d_ell(p,(c+np.array((0,-.030*ln,.013))*s).astype(F),sc_,None),lipf(p,-.004)),P(0,my+.008,.05),.085*s*max(1,ln),bone,'tooth',.0004*s)
    elif mouth=='gape':
        e((0,my-.010,.085),(mw*.62,mh,.060),jaw,'hole',.010,op='sub')
        for i in range(8): a=(i-3.5)/3.5; e((a*mw*.42,my-.010+mh*(.90-.28*a*a),.064-.010*a*a),(.0042,.0070/ln,.0034),bone,'tooth',.001)
    else: e((0,my,.092),(mw*.55,.0016,.014),jaw,'gum',.003,op='sub')
    if hair:
        e((0,.050,-.022),(.084,.078,.088),bone,'hair',.006)
    def det(p,n,cv,col):
        q=(p-c.astype(F))/s; x=q[:,0]; y=q[:,1]/ln; nm,W=m.weights(p,'mat',.0015*s); w=lambda k:(W[nm.index(k)]>.5) if k in nm else np.zeros(len(p),bool)
        if eyes=='stare':
            for t in (1,-1):
                d=np.hypot(x-t*ex*.985,(q[:,1]-.022*ln)); f=w('eye')&(np.abs(x-t*ex)<er*1.3); col=np.where((f&(d<pup*2.1))[:,None],rgb(120,116,104),col); col=np.where((f&(d<pup))[:,None],rgb(2,2,2),col)
        # tired bruised sockets, thin eyebrowless brow
        for t in (1,-1):
            d=np.sqrt(((x-t*ex)/1.15)**2+(y-.018)**2); k=(np.clip(1-(d-er)/.016,0,1)*.62*(q[:,2]>.02)*(~w('eye')))[:,None]; col=col*(1-k)+k*rgb(48,34,36)
        if eyes=='hole':
            for t in (1,-1): d=np.hypot((x-t*ex)/1.12,y-.022)/er; k=(np.clip((1.12-d)*7,0,1)*(q[:,2]>.02))[:,None]; col=col*(1-k)+k*rgb(1,1,1)
        if mouth=='gape': d=np.hypot(x/(mw*.62),(y-(my-.010))/mh); k=(np.clip((1.0-d)*9,0,1)*(q[:,2]>.0)*(~w('tooth')))[:,None]; col=col*(1-k)+k*rgb(1,1,1)
        if mouth=='smile':
            f=w('tooth'); yy=y-(my+cu*x*x); ln_=(np.abs(((x+1)/.0088)%1-.5)>.42)|(np.abs(yy)<.0011); col=np.where((f&ln_)[:,None],col*.30,col); k=(np.exp(-((np.abs(yy)-mh)/.0035)**2)*(np.abs(x)<mw*1.05)*(q[:,2]>.02)*(~f)*.55)[:,None]; col=col*(1-k)+k*rgb(120,48,46)
        return col
    m.paint=m.paint+[det]
    m.warps=m.warps+[(P(0,-.01,.05),.12*s*max(1,ln**.5),1.9 if s<1.6 else 1.55)]
def pale(p,n,cv): return ramp(fbm(p*9,3,4),(176,168,156),(214,206,192),(232,226,214))
BASE=dict(skin=pale,hole=solid(3,2,2),eye=solid(250,248,240),gum=solid(30,8,8),tooth=lambda p,n,c:ramp(noise(p*60),(206,192,152),(236,226,196)),hair=lambda p,n,c:ramp(noise(p*v(160,20,160)),(6,6,7),(30,27,26)),
    black=lambda p,n,c:ramp(fbm(p*10,3,3),(5,5,6),(17,16,18)),nail=solid(150,132,116),shoe=solid(9,8,8))
