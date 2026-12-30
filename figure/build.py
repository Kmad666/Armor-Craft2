import sys,numpy as np; sys.path.insert(0,__import__('os').path.dirname(__file__))
from figure import *; from pose import *; import importlib, recipe
def posed():
    v,f=shape(recipe.RECIPE); r,w=rig(); B=bones(r,v)
    # scale the head about the top of the neck, fading in up the neck
    n0=B['neck02'][0]; n1=B['head'][0]; t=np.clip((v[:,1]-n0[1])/(n1[1]-n0[1]),0,1); t=(t*t*(3-2*t))
    s=1+(recipe.HEAD-1)*t; pv=n0*.4+n1*.6; v=pv+(v-pv)*s[:,None]
    B=bones(r,v); u=lambda n:(B[n][1]-B[n][0])/np.linalg.norm(B[n][1]-B[n][0])
    ax=np.cross(u('lowerarm01.L'),u('upperarm02.L')); ang=np.degrees(np.arcsin(np.linalg.norm(ax))); ax/=np.linalg.norm(ax)
    rot={'clavicle.L':E(z=-2),'shoulder01.L':E(z=-9),'upperarm01.L':E(z=-14),
         'lowerarm01.L':Rt.from_rotvec(ax*np.radians(ang-20)),
         'upperleg01.L':E(z=-3.2),'foot.L':E(z=2.5)}
    palm=np.array([-.92,-.39,0]); sp=B['finger5-1.L'][0]-B['finger2-1.L'][0]
    for i,g in enumerate((2,3,4,5)):
        for j,deg in enumerate((2+2*i,8+3*i,6)):
            n=f'finger{g}-{j+1}.L'; d=u(n); a=sp-d*(sp@d); a/=np.linalg.norm(a); a*=np.sign(np.cross(a,d)@palm); rot[n]=Rt.from_rotvec(a*np.radians(deg))
    d=u('finger1-1.L'); a=np.cross(d,u('metacarpal2.L')); a/=np.linalg.norm(a); rot['finger1-1.L']=Rt.from_rotvec(a*np.radians(16)); rot['finger1-2.L']=Rt.from_rotvec(a*np.radians(8))
    rot.update(getattr(recipe,'EXTRA',{}))
    v,P=pose(v,r,w,mir(rot))
    ids=np.unique([i for q in f['body'] for i in q]); y0=v[ids,1].min(); k=recipe.HEIGHT/(v[ids,1].max()-y0)
    off=np.array([0,y0,0]); P={n:((a-off)*k,(b-off)*k,p) for n,(a,b,p) in P.items()}
    return (v-off)*k,f,P,w
