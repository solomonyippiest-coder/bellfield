"""Sculpting kit: blend signed-distance volumes -> one surface -> decimate -> unwrap -> bake a small texture -> rigged GLB. Models face +Z, metres."""
import numpy as np, json, struct, io, time
from skimage.measure import marching_cubes
import fast_simplification, xatlas
from PIL import Image
F=np.float32
def v(*a): return np.array(a,F)
# ---------- noise ----------
def _h(i,j,k,s):
    n=(i*374761393+j*668265263+k*2147483647%4294967291+s*1274126177)&0xffffffff
    n=((n^(n>>13))*1274126177)&0xffffffff
    return ((n^(n>>16))&0xffff)/65535.0
def noise(p,seed=0):
    p=np.asarray(p,np.float64); f=np.floor(p); u=p-f; i=f.astype(np.int64); u=u*u*(3-2*u); o=0
    for a in (0,1):
        for b in (0,1):
            for c in (0,1):
                w=(u[:,0] if a else 1-u[:,0])*(u[:,1] if b else 1-u[:,1])*(u[:,2] if c else 1-u[:,2])
                o=o+w*_h(i[:,0]+a,i[:,1]+b,(i[:,2]+c)*7919,seed)
    return o.astype(F)
def fbm(p,oct=4,seed=0):
    o=0;a=.5;t=0
    for q in range(oct): o=o+a*noise(p*(2**q)+q*17.3,seed+q); t+=a; a*=.5
    return o/t
def ridge(p,oct=3,seed=0):
    o=0;a=.5;t=0
    for q in range(oct): o=o+a*(1-np.abs(2*noise(p*(2**q)+q*9.1,seed+q)-1)); t+=a; a*=.5
    return o/t
def rot(rx=0,ry=0,rz=0):
    x,y,z=np.radians([rx,ry,rz]); c,s=np.cos,np.sin
    X=np.array([[1,0,0],[0,c(x),-s(x)],[0,s(x),c(x)]]);Y=np.array([[c(y),0,s(y)],[0,1,0],[-s(y),0,c(y)]]);Z=np.array([[c(z),-s(z),0],[s(z),c(z),0],[0,0,1]])
    return (Y@X@Z).astype(F)
# ---------- primitives ----------
class Prim: pass
def d_ell(p,c,r,R):
    q=(p-c)@R if R is not None else p-c
    k0=np.sqrt(((q/r)**2).sum(1)); k1=np.sqrt(((q/(r*r))**2).sum(1))
    return np.where(k0<1e-4,-r.min(),k0*(k0-1)/np.maximum(k1,1e-6))
def d_cone(p,a,b,r1,r2):
    ba=b-a; l2=float(ba@ba); rr=r1-r2; a2=l2-rr*rr; il=1/l2; pa=p-a; y=pa@ba; z=y-l2
    x2=((pa*l2-y[:,None]*ba)**2).sum(1); y2=y*y*l2; z2=z*z*l2; k=np.sign(rr)*rr*rr*x2
    o=(np.sqrt(np.maximum(x2*a2*il,0))+y*rr)*il-r1
    c1=np.sign(z)*a2*z2>k; c2=(np.sign(y)*a2*y2<k)&~c1
    o=np.where(c1,np.sqrt(x2+z2)*il-r2,o); return np.where(c2,np.sqrt(x2+y2)*il-r1,o)
def d_box(p,c,h,R,r):
    q=np.abs((p-c)@R if R is not None else p-c)-(h-r)
    return np.sqrt((np.maximum(q,0)**2).sum(1))+np.minimum(q.max(1),0)-r
class Model:
    def __init__(s,name): s.name=name;s.pr=[];s.bones={};s.order=[];s.mats={};s.paint=[];s.disp=None;s.groups=lambda m:0;s.warps=[];s._use=None
    def warp(s,p,inv=False):
        for c,R,f in (s.warps[::-1] if inv else s.warps):
            d=p-v(*c); q=np.maximum(np.linalg.norm(d,axis=1,keepdims=True),1e-6); g=np.where(q<R*(f if inv else 1),q/f if inv else q*f,q-(f-1)*R if inv else q+(f-1)*R); p=(v(*c)+d*g/q).astype(F)
        return p
    def w(s,p,*names):
        nm,W=s.weights(p,'mat',.012,s._use); z=np.zeros(len(p),F); r=[W[nm.index(n)] if n in nm else z for n in names]; return r if len(r)>1 else r[0]
    def bone(s,n,pos,parent=None): s.bones[n]=(v(*pos),parent); s.order.append(n)
    def _add(s,fn,k,bone,mat,op,c,rad):
        q=Prim(); q.fn=fn;q.k=k;q.bone=bone;q.mat=mat;q.op=op;q.c=v(*c);q.rad=rad; s.pr.append(q); return q
    def ell(s,c,r,bone,mat,k=.04,R=None,op='add'):
        c=v(*c);r=v(*(r if hasattr(r,'__len__') else (r,r,r))); s._add(lambda p:d_ell(p,c,r,R),k,bone,mat,op,c,float(r.max()))
    def cone(s,a,b,r1,r2,bone,mat,k=.04,op='add'):
        a=v(*a);b=v(*b)
        if abs(r1-r2)>=np.linalg.norm(b-a)*.98: r2=r1
        s._add(lambda p:d_cone(p,a,b,r1,r2),k,bone,mat,op,(a+b)/2,float(np.linalg.norm(b-a)/2+max(r1,r2)))
    def box(s,c,h,bone,mat,k=.02,R=None,r=.01,op='add'):
        c=v(*c);h=v(*h); s._add(lambda p:d_box(p,c,h,R,r),k,bone,mat,op,c,float(np.linalg.norm(h)))
    def fun(s,fn,c,rad,bone,mat,k=.02,op='add'): s._add(fn,k,bone,mat,op,c,rad)
    def chain(s,pts,rs,bone,mat,k=.03,op='add'):
        for i in range(len(pts)-1): s.cone(pts[i],pts[i+1],rs[i],rs[i+1],bone if isinstance(bone,str) else bone[i],mat,k,op)
    def raw(s,p,prims):
        d=np.full(len(p),1e3,F)
        for q in prims:
            e=q.fn(p).astype(F)
            if q.op=='add':
                h=np.maximum(q.k-np.abs(d-e),0)/q.k; d=np.minimum(d,e)-h*h*q.k*.25
            else:
                h=np.maximum(q.k-np.abs(d+e),0)/q.k; d=np.maximum(d,-e)+h*h*q.k*.25
        return d
    def sdf(s,p,prims=None,disp=True):
        d=s.raw(p,prims or s.pr)
        if disp and s.disp is not None:
            m=np.abs(d)<.12
            if m.any(): d=d.copy(); s._use=prims; d[m]+=s.disp(p[m],s); s._use=None
        return d
    def weights(s,p,key,sharp=.012,prims=None):
        """soft membership of each point in each prim group (bone / material)"""
        names=[];D=[]
        for q in (prims or s.pr):
            if q.op!='add' and key=='bone': continue
            e=np.abs(q.fn(p)) if q.op!='add' else q.fn(p)
            if q.op!='add': e=e+.004
            n=getattr(q,key)
            if n is None: continue
            if n in names: i=names.index(n); D[i]=np.minimum(D[i],e)
            else: names.append(n); D.append(e.astype(F))
        D=np.array(D); D=D-D.min(0); W=np.exp(-D/sharp); return names,W/W.sum(0)
    # ---------- mesh ----------
    def mesh(s,vox,tris):
        t=time.time(); lo=np.min([q.c-q.rad for q in s.pr if q.op=='add'],0)-.06; hi=np.max([q.c+q.rad for q in s.pr if q.op=='add'],0)+.06
        B=12; n=(np.ceil((hi-lo)/vox/B).astype(int))*B+1; vol=np.full(n,1.0,F)
        nb=(n-1)//B; ctr=np.stack(np.meshgrid(*[np.arange(b) for b in nb],indexing='ij'),-1).reshape(-1,3); cp=(lo+(ctr+.5)*B*vox).astype(F); hd=B*vox*.5*1.7321
        E=np.array([q.fn(cp) for q in s.pr]); add=np.array([q.op=='add' for q in s.pr]); fc=E[add].min(0)
        g=np.stack(np.meshgrid(*[np.arange(B+1)]*3,indexing='ij'),-1).reshape(-1,3)
        for bi in range(len(ctr)):
            if fc[bi]>hd*1.5+.05: continue
            use=[q for i,q in enumerate(s.pr) if (E[i,bi]<max(fc[bi],-hd)+2*hd*1.5+.06+q.k if add[i] else E[i,bi]<hd*1.5+q.k+.03)]
            i0=ctr[bi]*B; p=(lo+(g+i0)*vox).astype(F); vol[tuple(slice(a,a+B+1) for a in i0)]=s.sdf(p,use).reshape(B+1,B+1,B+1)
        V,Fc,_,_=marching_cubes(vol,0,spacing=(vox,)*3); V=(V+lo).astype(F); Fc=Fc[:,::-1].astype(np.int32)
        import trimesh; m=trimesh.Trimesh(V,Fc,process=True); parts=m.split(only_watertight=False)
        parts=[q for q in parts if len(q.faces)>60]; m=trimesh.util.concatenate(parts); V,Fc=np.array(m.vertices,F),np.array(m.faces,np.int32); raw=len(Fc)
        V,Fc=fast_simplification.simplify(s.warp(V),Fc,target_reduction=max(0,1-tris/len(Fc)),agg=4); V=s.warp(V.astype(F),True)
        m=trimesh.Trimesh(V,Fc,process=True); trimesh.repair.fix_normals(m); 
        if m.volume<0: m.invert()
        s.V,s.F=np.array(m.vertices,F),np.array(m.faces,np.int32); print(s.name,'raw',raw,'->',len(s.F),'tris %.1fs'%(time.time()-t))
    def grad(s,p,e=.003,disp=True):
        g=np.stack([s.sdf(p+v(*d)*e,disp=disp)-s.sdf(p-v(*d)*e,disp=disp) for d in ((1,0,0),(0,1,0),(0,0,1))],1); return g/np.maximum(np.linalg.norm(g,axis=1,keepdims=True),1e-6)
    # ---------- bake ----------
    def bake(s,size,relief=.55,ao=1.0,pad=3):
        t=time.time(); at=xatlas.Atlas(); at.add_mesh(s.warp(s.V),s.F.astype(np.uint32)); po=xatlas.PackOptions(); po.resolution=size; po.padding=pad; po.bruteForce=True
        co=xatlas.ChartOptions(); co.max_cost=3.0; at.generate(co,po); vm,idx,uv=at[0]; s.src=vm; s.V=s.V[vm]; s.F=idx.astype(np.int32); s.UV=uv.astype(F); 
        P=np.zeros((size,size,3),F);NN=np.zeros((size,size,3),F);M=np.zeros((size,size),bool)
        a,b,c=s.V[s.F[:,0]],s.V[s.F[:,1]],s.V[s.F[:,2]]; fn=np.cross(b-a,c-a); s.N=np.zeros_like(s.V)
        # smooth normals over welded verts
        nv=vm.max()+1; acc=np.zeros((nv,3)); 
        for k in range(3): np.add.at(acc,vm[s.F[:,k]],fn)
        acc/=np.maximum(np.linalg.norm(acc,axis=1,keepdims=True),1e-9); s.N=acc[vm].astype(F)
        T=s.UV[s.F]*size
        for i in range(len(s.F)):
            tr=T[i]; x0,y0=np.maximum(np.floor(tr.min(0)-1).astype(int),0); x1,y1=np.minimum(np.ceil(tr.max(0)+1).astype(int),size)
            if x1<=x0 or y1<=y0: continue
            X,Y=np.meshgrid(np.arange(x0,x1)+.5,np.arange(y0,y1)+.5); d=(tr[1,1]-tr[2,1])*(tr[0,0]-tr[2,0])+(tr[2,0]-tr[1,0])*(tr[0,1]-tr[2,1])
            if abs(d)<1e-9: continue
            w0=((tr[1,1]-tr[2,1])*(X-tr[2,0])+(tr[2,0]-tr[1,0])*(Y-tr[2,1]))/d; w1=((tr[2,1]-tr[0,1])*(X-tr[2,0])+(tr[0,0]-tr[2,0])*(Y-tr[2,1]))/d; w2=1-w0-w1
            m=(w0>-.35)&(w1>-.35)&(w2>-.35)&((~M[y0:y1,x0:x1])|((w0>=0)&(w1>=0)&(w2>=0)))
            if not m.any(): continue
            W=np.stack([w0[m],w1[m],w2[m]],1).astype(F); P[y0:y1,x0:x1][m]=W@s.V[s.F[i]]; NN[y0:y1,x0:x1][m]=W@s.N[s.F[i]]; M[y0:y1,x0:x1]|=m
        p=P[M]; n=NN[M]; n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-6)
        for _ in range(2): p=p-n*np.clip(s.sdf(p),-.02,.02)[:,None]
        g=s.grad(p); occ=0; 
        for h,w in ((.012,.3),(.035,.35),(.09,.35)): occ=occ+w*np.clip(1-s.sdf(p+g*h,disp=False)/h,0,1)
        cav=np.clip(1-ao*occ,0,1)
        names,W=s.weights(p,'mat',.006); col=np.zeros((len(p),3),F)
        for i,nm in enumerate(names):
            m=W[i]>.01
            if m.any(): col[m]+=W[i][m][:,None]*np.asarray(s.mats[nm](p[m],g[m],cav[m]),F)
        for fn2 in s.paint: col=fn2(p,g,cav,col)
        lit=1+relief*((g-n)@v(.25,.85,.45))+.0; col=col*np.clip(lit,.35,1.7)[:,None]*(.28+.72*cav**1.1)[:,None]*(1+.14*g[:,1:2])
        img=np.zeros((size,size,3),F); img[M]=np.clip(col,0,255); m=M.copy()
        for _ in range(6):
            for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)):
                r=np.roll(m,(dy,dx),(0,1))&~m; img[r]=np.roll(img,(dy,dx),(0,1))[r]; m|=r
        s.img=Image.fromarray(img.astype(np.uint8)); print('  bake %.1fs fill %.0f%%'%(time.time()-t,M.mean()*100))
    # ---------- export ----------
    def save(s,path,sharp=.03):
        V,N,UV,Fi=s.V,s.N,s.UV,s.F; blob=bytearray(); views=[];acc=[]
        def put(a,ct,ty,tgt=None,mm=False):
            while len(blob)%4: blob.append(0)
            views.append(dict(buffer=0,byteOffset=len(blob),byteLength=a.nbytes,**({'target':tgt} if tgt else {}))); blob.extend(a.tobytes()); d=dict(bufferView=len(views)-1,componentType=ct,count=len(a),type=ty)
            if mm: d['min']=a.min(0).tolist(); d['max']=a.max(0).tolist()
            acc.append(d); return len(acc)-1
        at=dict(POSITION=put(V.astype('<f4'),5126,'VEC3',34962,True),NORMAL=put(np.round(N*127).astype('i1') if 0 else N.astype('<f4'),5126,'VEC3',34962),TEXCOORD_0=put(UV.astype('<f4'),5126,'VEC2',34962))
        js=dict(asset=dict(version='2.0',generator='Bellfield sculpt'),scene=0,scenes=[dict(nodes=[0])],nodes=[dict(name=s.name,children=[])],materials=[],textures=[dict(source=0,sampler=0)],samplers=[dict(magFilter=9728,minFilter=9728)])
        if s.order:
            nm,W=s.weights(V,'bone',sharp); W=W.T; o=np.argsort(-W,1)[:,:4]; w=np.take_along_axis(W,o,1); 
            if w.shape[1]<4: w=np.pad(w,((0,0),(0,4-w.shape[1]))); o=np.pad(o,((0,0),(0,4-o.shape[1])))
            w[w<.02]=0; w/=w.sum(1,keepdims=True); mp=np.array([s.order.index(x) for x in nm]); J=mp[o].astype('u1'); J[w==0]=0
            at['JOINTS_0']=put(J,5121,'VEC4',34962); at['WEIGHTS_0']=put(w.astype('<f4'),5126,'VEC4',34962)
            ib=np.tile(np.eye(4,dtype='<f4'),(len(s.order),1,1))
            for i,b in enumerate(s.order): ib[i,3,:3]=-s.bones[b][0]
            ibm=put(ib.reshape(-1,16),5126,'MAT4'); idx={b:i+2 for i,b in enumerate(s.order)}
        js['nodes'].append(dict(name=s.name+'_mesh',mesh=0)); js['nodes'][0]['children'].append(1)
        if s.order:
            js['nodes'][1]['skin']=0
            for b in s.order: 
                pos,par=s.bones[b]; js['nodes'].append(dict(name=b,translation=(pos-(s.bones[par][0] if par else 0)).astype(float).round(5).tolist(),children=[idx[c] for c in s.order if s.bones[c][1]==b]))
                if not js['nodes'][-1]['children']: del js['nodes'][-1]['children']
                if not par: js['nodes'][0]['children'].append(idx[b])
            js['skins']=[dict(joints=[idx[b] for b in s.order],inverseBindMatrices=ibm)]
        nm,W=s.weights(V[Fi].mean(1),'mat',.004); gi=np.array([s.groups(nm[k]) for k in W.argmax(0)]); pr=[]
        for g in sorted(set(gi)):
            js['materials'].append(dict(name='m%d'%g,pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0,roughnessFactor=1))); pr.append(dict(attributes=at,indices=put(Fi[gi==g].reshape(-1).astype('<u2' if len(V)<65536 else '<u4'),5123 if len(V)<65536 else 5125,'SCALAR',34963),material=len(js['materials'])-1))
        js['meshes']=[dict(primitives=pr)]; b=io.BytesIO(); s.img.save(b,'PNG',optimize=True); 
        while len(blob)%4: blob.append(0)
        views.append(dict(buffer=0,byteOffset=len(blob),byteLength=len(b.getvalue()))); blob.extend(b.getvalue()); js['images']=[dict(bufferView=len(views)-1,mimeType='image/png')]
        while len(blob)%4: blob.append(0)
        js['bufferViews']=views; js['accessors']=acc; js['buffers']=[dict(byteLength=len(blob))]; j=json.dumps(js,separators=(',',':')).encode(); j+=b' '*(-len(j)%4)
        open(path,'wb').write(struct.pack('<4sII',b'glTF',2,28+len(j)+len(blob))+struct.pack('<I4s',len(j),b'JSON')+j+struct.pack('<I4s',len(blob),b'BIN\0')+blob); s.img.save(path.replace('.glb','.png')); print('  saved',path,(28+len(j)+len(blob))//1024,'KB verts',len(V))
def L(a,b,t): return tuple(np.array(a)+(np.array(b)-np.array(a))*t)
def mx(p,s): return (p[0]*s,p[1],p[2])
def rgb(*c): return np.array(c,F)
def ramp(t,*cols):
    t=np.clip(t,0,1)*(len(cols)-1); i=np.minimum(t.astype(int),len(cols)-2); f=(t-i)[:,None]; C=np.array(cols,F); return C[i]*(1-f)+C[i+1]*f
def spot(p,c,r): return np.clip(1-np.linalg.norm((p-v(*c))/np.array(r,F),axis=1),0,1)

def hand(m,w,dn,fw,s,bone,mat='skin',nail='nail',ln=1.,r=.0165,palm=.04,curl=.5,spread=1.,bones=None,fur=None,k=.009):
    """palm + 4 jointed fingers + thumb. w wrist (left side), dn finger direction, fw thumb side"""
    w=np.array(w,float); dn=np.array(dn,float); dn/=np.linalg.norm(dn); fw=np.array(fw,float); fw-=dn*(fw@dn); fw/=np.linalg.norm(fw); sd=np.cross(dn,fw)
    q=lambda a,b,c:tuple((w+dn*a+fw*b+sd*c)*np.array((s,1,1))); P=palm
    m.chain([q(0,0,0),q(P*1.0,0,0)],[P*.8,P*.95],bone,fur or mat,.02); 
    for z in (-.8,-.27,.27,.8): m.cone(q(P*.5,z*P*.6,0),q(P*2.1,z*P*1.08*spread,0),P*.5,r*1.25,bone,mat,.014)
    for i,z in enumerate((-.8,-.27,.27,.8)):
        l=(.80,1.0,1.06,.95)[i]*ln; z*=P*1.08*spread; a=q(P*2.1,z,0); ph=(.052*l,.042*l,.030*l); an=0; pts=[a]; x=P*2.1; y=0
        for h in ph:
            an+=curl*.55; x+=h*np.cos(an); y-=h*np.sin(an); pts.append(q(x,z*(1+.12*spread*len(pts)),y))
        bb=[bone]*3 if not bones else [bones%(i,0),bones%(i,1),bones%(i,1)]
        m.chain(pts,[r*1.12,r,r*.9,r*.62],bb,mat,k)
        m.cone(L(pts[2],pts[3],.75),L(pts[2],pts[3],1.28),r*.62,r*.34,bb[2],nail,.003)
    b2=[bone]*3 if not bones else [bone,bones%(4,0),bones%(4,1)]
    t=[q(P*.35,P*.55,-P*.1),q(P*1.2,P*1.35,-P*.45),q(P*1.95*ln**.5,P*1.75,-P*.75),q(P*2.55*ln**.5,P*1.85,-P*1.0)]
    m.chain(t,[r*1.5,r*1.2,r*1.05,r*.72],b2,mat,k*1.4); m.cone(L(t[2],t[3],.8),L(t[2],t[3],1.3),r*.65,r*.35,b2[2],nail,.003)
def solid(*c): return lambda p,n,cv:np.tile(rgb(*c),(len(p),1))
def rig(m,hips,torso,head,jaw,S,E,W,H,K,A):
    B=m.bone; B('hips',hips);B('torso',torso,'hips');B('head',head,'torso')
    if jaw:B('jaw',jaw,'head')
    for s,t in ((1,'L'),(-1,'R')):
        B('uarm'+t,mx(S,s),'torso');B('farm'+t,mx(E,s),'uarm'+t);B('hand'+t,mx(W,s),'farm'+t);B('thigh'+t,mx(H,s),'hips');B('shin'+t,mx(K,s),'thigh'+t);B('foot'+t,mx(A,s),'shin'+t)
