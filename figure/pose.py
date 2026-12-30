"""Skeleton + skinning for the figure (linear blend, rotations given in world axes)."""
import numpy as np, json
from figure import DATA
from scipy.spatial.transform import Rotation as Rt
def rig():
    r=json.load(open(DATA+'/rigs/default.mhskel')); w=json.load(open(DATA+'/rigs/default_weights.mhw'))['weights']
    return r,w
def joints(r,v): return {k:v[i].mean(0) for k,i in r['joints'].items()}
def bones(r,v):
    J=joints(r,v); return {n:(J[b['head']],J[b['tail']],b['parent']) for n,b in r['bones'].items()}
def order(B):
    out=[]
    def vis(n):
        if n in out: return
        if B[n][2]: vis(B[n][2])
        out.append(n)
    for n in B: vis(n)
    return out
def pose(v,r,w,rot):
    """rot: bone -> scipy Rotation, applied about the bone's head in the already posed parent frame's rest axes."""
    B=bones(r,v); M={}
    for n in order(B):
        h,t,p=B[n]; P=M[p] if p else np.eye(4)
        L=np.eye(4)
        if n in rot: L[:3,:3]=rot[n].as_matrix(); L[:3,3]=h-L[:3,:3]@h
        M[n]=P@L
    acc=np.zeros((len(v),4,4)); tot=np.zeros(len(v))
    for n,lst in w.items():
        if n not in M or not lst: continue
        a=np.array(lst); i=a[:,0].astype(int); acc[i]+=a[:,1][:,None,None]*M[n]; tot[i]+=a[:,1]
    z=tot<1e-6; acc[z]=np.eye(4); tot[z]=1; acc/=tot[:,None,None]
    vh=np.c_[v,np.ones(len(v))]; out=np.einsum('nij,nj->ni',acc,vh)[:,:3]
    return out,{n:((M[n]@np.r_[B[n][0],1])[:3],(M[n]@np.r_[B[n][1],1])[:3],B[n][2]) for n in B}
def E(x=0,y=0,z=0): return Rt.from_euler('xyz',[x,y,z],degrees=True)
def mir(rot):
    out={}
    for n,q in rot.items():
        if n.endswith('.L'):
            out[n]=q; x,y,z=q.as_rotvec(); out[n[:-1]+'R']=Rt.from_rotvec([x,-y,-z])
        else: out[n]=q
    return out
