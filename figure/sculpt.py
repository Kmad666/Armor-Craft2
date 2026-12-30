"""Muscle definition: strokes drawn on a view of the figure, projected onto the skin, then used
to raise (+) or carve (-) the surface along its normal with a Gaussian falloff. All in metres.
Stroke: (view azimuth, region, [(u, y), ...], radius, height). u is to the viewer's right for the
figure's LEFT side (front view: u = x). Back views use u away from the spine. Mirrored to the right."""
import numpy as np, mathutils
from mathutils.bvhtree import BVHTree
from scipy.spatial import cKDTree
F,B,S=0,180,90
STROKES=[
 # --- chest
 (F,'torso',[(0,1.585),(0,1.50),(0,1.40)],.013,-.0045),
 (F,'torso',[(.012,1.394),(.06,1.374),(.11,1.374),(.155,1.394),(.186,1.432)],.013,-.0065),
 (F,'torso',[(.04,1.415),(.10,1.408),(.15,1.428)],.030,.0055),
 (F,'torso',[(.05,1.53),(.11,1.51)],.035,.003),
 (F,'torso',[(.022,1.598),(.07,1.598),(.12,1.606),(.165,1.594),(.20,1.578)],.009,.0055),
 (F,'torso',[(.05,1.622),(.10,1.632)],.016,-.006),
 (F,'torso',[(.14,1.575),(.165,1.545),(.185,1.50),(.196,1.462)],.012,-.0055),
 (F,'torso',[(.012,1.615)],.012,-.004),
 # --- abdomen
 (F,'torso',[(0,1.385),(0,1.28),(0,1.20)],.010,-.005),(F,'torso',[(0,1.17),(0,1.05)],.010,-.0025),
 (F,'torso',[(.082,1.366),(.090,1.31),(.089,1.24),(.083,1.18),(.066,1.10),(.038,1.02)],.017,-.0050),
 (F,'torso',[(0,1.316),(.03,1.322),(.055,1.332),(.072,1.342)],.0095,-.0042),
 (F,'torso',[(0,1.259),(.03,1.262),(.055,1.268),(.074,1.276)],.0095,-.0042),
 (F,'torso',[(0,1.202),(.03,1.202),(.05,1.204),(.066,1.208)],.0095,-.0034),
 *[(F,'torso',[(.034,y),(.052,y+.004)],.024,h) for y,h in((1.350,.0035),(1.293,.005),(1.233,.005),(1.160,.0035))],
 # serratus fingers and rib edge
 *[(45,'torso',[(.046+.002*i,1.350-.029*i),(.068+.002*i,1.363-.029*i),(.088-.004*i,1.377-.029*i)],.012,.0042-.0008*i) for i in range(4)],
 *[(45,'torso',[(.048+.002*i,1.335-.029*i),(.068+.002*i,1.348-.029*i),(.084-.004*i,1.360-.029*i)],.008,-.0024+.0004*i) for i in range(4)],
 (S,'torso',[(-.03,1.285),(.03,1.285)],.045,.007),
 # obliques and the line over the hip
 (F,'torso',[(.125,1.20),(.140,1.15)],.034,.005),
 (F,'torso',[(.160,1.112),(.135,1.080),(.10,1.040),(.06,.998),(.035,.975)],.014,-.0075),
 # --- neck
 (B,'torso',[(.055,1.655),(.10,1.632)],.026,.007),
 (F,'torso',[(.016,1.607),(.036,1.650),(.054,1.70)],.0095,.0045),
 # --- back
 (B,'torso',[(0,1.60),(0,1.45),(0,1.30),(0,1.13)],.015,-.0075),
 (B,'torso',[(.036,1.33),(.036,1.22),(.034,1.13)],.020,.006),
 (B,'torso',[(.062,1.525),(.066,1.47),(.082,1.415),(.10,1.395)],.013,-.0055),
 (B,'torso',[(.06,1.545),(.12,1.560),(.18,1.572)],.012,-.0045),
 (B,'torso',[(.10,1.505),(.14,1.485)],.032,.006),
 (B,'torso',[(.03,1.52),(.03,1.45)],.024,.004),
 (B,'torso',[(.004,1.33),(.035,1.40),(.06,1.45)],.011,-.0035),
 (B,'torso',[(.168,1.345),(.125,1.265),(.075,1.195),(.03,1.145)],.014,-.0055),
 (B,'torso',[(.13,1.40),(.11,1.33)],.040,.006),
 (B,'torso',[(.165,1.555),(.185,1.505),(.205,1.455)],.012,-.0055),
 (B,'torso',[(.042,1.105)],.012,-.004),
 (B,'torso',[(.05,1.09),(.10,1.10),(.145,1.075)],.014,-.003),
 # --- arms
 (S,'arm',[(-.058,1.545),(-.044,1.47),(-.010,1.395)],.011,-.0055),
 (S,'arm',[(.062,1.545),(.050,1.47),(.012,1.395)],.011,-.0050),
 (S,'arm',[(0,1.51),(0,1.46)],.034,.006),
 (S,'arm',[(.003,1.392),(.0,1.34),(-.004,1.29)],.011,-.0060),
 (F,'arm',[(.243,1.41),(.252,1.355)],.024,.008),
 (B,'arm',[(.262,1.43),(.268,1.37)],.024,.007),
 (B,'arm',[(.240,1.375),(.250,1.32)],.012,-.0045),
 (F,'arm',[(.285,1.262),(.310,1.18)],.020,.005),
 (S,'arm',[(.004,1.25),(-.012,1.17),(-.04,1.08)],.010,-.0045),
 (B,'arm',[(.300,1.235),(.322,1.165)],.018,.0045),
 # --- thighs
 (F,'leg',[(.112,.93),(.118,.84),(.119,.74)],.032,.0050),
 (F,'leg',[(.078,.715),(.086,.665)],.027,.0100),
 (F,'leg',[(.172,.80),(.163,.72)],.032,.0060),
 (F,'leg',[(.078,.80),(.090,.74),(.103,.675),(.112,.630)],.014,-.0050),
 (F,'leg',[(.152,.90),(.149,.80),(.143,.70),(.134,.640)],.015,-.0045),
 (F,'leg',[(.165,1.01),(.120,.93),(.075,.83),(.050,.74),(.046,.66)],.017,-.0050),
 (S,'leg',[(.012,.98),(.018,.82),(.012,.64)],.019,-.0050),
 (B,'leg',[(.108,.84),(.112,.74),(.116,.62)],.017,-.0050),
 (B,'leg',[(.075,.79),(.08,.71)],.030,.006),(B,'leg',[(.147,.79),(.145,.71)],.030,.006),
 # --- knees and lower legs
 (F,'leg',[(.122,.585),(.123,.565)],.020,.0060),(F,'leg',[(.088,.56)],.015,-.005),(F,'leg',[(.156,.56)],.015,-.005),
 (F,'leg',[(.127,.515)],.012,.004),
 (F,'leg',[(.126,.49),(.140,.36),(.150,.20)],.013,-.0030),
 (F,'leg',[(.158,.45),(.164,.36)],.018,.004),
 (B,'leg',[(.122,.45),(.124,.40)],.028,.008),(B,'leg',[(.170,.46),(.172,.41)],.024,.006),
 (B,'leg',[(.146,.48),(.148,.36)],.010,-.0060),
 (B,'leg',[(.108,.350),(.135,.322),(.150,.335),(.166,.355),(.184,.368)],.011,-.0045),
]
def regions(base_v,w):
    n=len(base_v); best=np.zeros(n); reg=np.array(['torso']*n,dtype=object)
    for b,l in w.items():
        if not l: continue
        side='arm' if b.startswith(('upperarm','lowerarm','wrist','finger','metacarpal','shoulder')) else 'leg' if b.startswith(('upperleg','lowerleg','foot','toe')) else 'torso'
        a=np.array(l); i=a[:,0].astype(int); m=a[:,1]>best[i]; best[i[m]]=a[m,1]; reg[i[m]]=side
    return reg
def spline(p,step=.004):
    p=np.array(p,float)
    if len(p)==1: return p
    q=np.vstack([2*p[0]-p[1],p,2*p[-1]-p[-2]]); out=[]
    for i in range(1,len(q)-2):
        n=max(2,int(np.linalg.norm(q[i+1]-q[i])/step)); t=np.linspace(0,1,n,endpoint=False)[:,None]
        a,b,c,d=q[i-1:i+3]; out.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.vstack(out+[p[-1:]])
def normals(v,quads):
    n=np.zeros_like(v); a=np.cross(v[quads[:,2]]-v[quads[:,0]],v[quads[:,3]]-v[quads[:,1]])
    for k in range(4): np.add.at(n,quads[:,k],a)
    return n/np.maximum(np.linalg.norm(n,axis=1),1e-12)[:,None]
def plain_chest(v,reg):
    """A figure for armour, not a portrait: replace the nipples with the pec's own curve (quadratic fit)."""
    v=v.copy()
    for sx in(1,-1):
        x=sx*v[:,0]-.097; y=v[:,1]-1.405; d=np.hypot(x,y); ok=(v[:,2]>.05)&(reg=='torso')&(sx*v[:,0]>0)
        A=lambda m:np.c_[np.ones(m.sum()),x[m],y[m],x[m]**2,x[m]*y[m],y[m]**2,x[m]**3,x[m]**2*y[m],x[m]*y[m]**2,y[m]**3]
        ring=ok&(d>.021)&(d<.038); c=np.linalg.lstsq(A(ring),v[ring,2],rcond=None)[0]
        m=ok&(d<.026); t=np.clip((.026-d[m])/.008,0,1); t=t*t*(3-2*t); v[m,2]=v[m,2]*(1-t)+(A(m)@c)*t
    return v
def apply(v,quads,reg,gain=1.0,log=False):
    v=plain_chest(v,reg)
    N=normals(v,quads); disp=np.zeros(len(v)); trees={}
    for name in('torso','arm','leg'):
        # rays only see faces of their own region (torso strokes may run a little onto the limbs)
        ok=(reg==name) if name!='torso' else (reg!='arm')
        if name=='arm': ok=ok|((reg=='torso')&(abs(v[:,0])>.19))
        fq=quads[ok[quads].all(1)]; trees[name]=BVHTree.FromPolygons(v.tolist(),fq.tolist())
    for az,rg,pts,r,h in STROKES:
        a=np.radians(az); c=spline(pts); u=c[:,0].copy()
        if az==B: u=-u          # away from the spine on the figure's left as seen from behind
        axis=np.array([np.cos(a),0,-np.sin(a)]); view=np.array([np.sin(a),0,np.cos(a)])
        P=[];K=[]; L=len(c)
        for i,(uu,y) in enumerate(zip(u,c[:,1])):
            o=axis*uu+np.array([0,y,0])+view*2
            if az==S: o[0]=2
            hit=trees[rg].ray_cast(mathutils.Vector(o),mathutils.Vector(-view))
            if hit[0] is None: continue
            P.append(hit[0]); e=min(i,L-1-i)*.004/max(r*1.2,.004); K.append(min(1,.35+.65*e) if L>3 else 1)
        if not P:
            if log: print('miss',az,rg,pts); 
            continue
        P=np.array(P);K=np.array(K); nt=cKDTree(v); pn=N[nt.query(P)[1]]
        for sx in(1,-1):
            if sx<0 and np.abs(P[:,0]).max()<1e-3: continue
            Q=P*[sx,1,1]; qn=pn*[sx,1,1]; d,j=cKDTree(Q).query(v,distance_upper_bound=3*r); m=np.isfinite(d); idx=np.where(m)[0]; j=j[m]
            w=np.exp(-(d[m]/r)**2)*K[j]*np.clip((N[idx]*qn[j]).sum(1)*1.5,0,1)
            disp[idx]+=gain*h*w
    return v+N*disp[:,None]
