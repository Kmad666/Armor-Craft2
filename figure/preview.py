import sys; from build import *; import render as R, bpy, sculpt
from scipy.spatial import cKDTree
def fine():
    v,f,P,w=posed(); q=f['body']; ids=np.unique([i for t in q for i in t]); m=-np.ones(len(v),int); m[ids]=range(len(ids))
    bpy.ops.wm.read_factory_settings(use_empty=True)
    o=R.to_mesh('b',v[ids],[[int(m[i]) for i in t] for t in q],2); me=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    a=np.zeros(len(me.vertices)*3); me.vertices.foreach_get('co',a); a=a.reshape(-1,3); fv=np.c_[a[:,0],a[:,2],-a[:,1]]
    fq=np.array([list(p.vertices) for p in me.polygons]); base=v[ids]; reg=sculpt.regions(v,w)[ids]
    return v,f,P,w,fv,fq,reg[cKDTree(base).query(fv)[1]],ids,base
if __name__=='__main__':
    v,f,P,w,fv,fq,reg,ids,base=fine(); fv=sculpt.apply(fv,fq,reg,1.0,True); print(len(fv),'verts')
    s,a=R.scene(); R.lights(a); o=R.to_mesh('body',fv,fq.tolist(),0); R.mat(o)
    e=f['helper-l-eye']+f['helper-r-eye']; ie=np.unique([i for t in e for i in t]); me=-np.ones(len(v),int); me[ie]=range(len(ie))
    R.mat(R.to_mesh('eyes',v[ie],[[int(me[i]) for i in t] for t in e],1))
    for l in sys.argv[2:]: R.render(None,f'/tmp/{sys.argv[1]}_{l}.png',l,top=recipe.HEIGHT)
