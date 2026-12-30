"""Final figure -> .blend + .glb (one mesh, about 120k triangles) and joints/measurements json."""
import sys,json,os; from preview import *
OUT=sys.argv[1]; os.makedirs(OUT,exist_ok=True)
v,f,P,w,fv,fq,reg,ids,base=fine(); fv=sculpt.apply(fv,fq,reg)
bpy.ops.wm.read_factory_settings(use_empty=True)
o=R.to_mesh('Hero',fv,fq.tolist(),0); e=f['helper-l-eye']+f['helper-r-eye']; ie=np.unique([i for t in e for i in t]); me=-np.ones(len(v),int); me[ie]=range(len(ie))
R.mat(o,(.55,.53,.51),.6); eo=R.to_mesh('Eyes',v[ie],[[int(me[i]) for i in t] for t in e],0); eo.data.materials.append(o.data.materials[0])
bpy.ops.wm.save_as_mainfile(filepath=OUT+'/hero.blend',compress=True)
m=o.modifiers.new('d','DECIMATE'); m.ratio=120000/(2*len(fq)); m.use_symmetry=True; m.symmetry_axis='X'
bpy.ops.export_scene.gltf(filepath=OUT+'/hero.glb',export_apply=True,export_texcoords=False,export_animations=False)
def sec(y,xm,xmin=-9,part=None):
    q=fv[(abs(fv[:,1]-y)<.006)&(fv[:,0]<xm)&(fv[:,0]>xmin)&((reg==part) if part else True)]
    from scipy.spatial import ConvexHull
    h=ConvexHull(q[:,[0,2]]); return dict(width=round(float(np.ptp(q[:,0])),3),depth=round(float(np.ptp(q[:,2])),3),girth=round(float(h.area),3))
j=lambda n,t=0:[round(float(c),4) for c in P[n][t]]
M=dict(units='metres, Y up, facing +Z, feet on Y=0',height=recipe.HEIGHT,shoulder_breadth=round(float(np.ptp(fv[(fv[:,1]>1.42)][:,0])),3),
 chest=sec(1.42,.5,-.5,'torso'),waist=sec(1.22,.5,-.5,'torso'),hips=sec(.99,.21,-.21),
 upper_arm=sec(1.36,.5,.0,'arm'),forearm=sec(1.18,.6,0,'arm'),thigh=sec(.80,.24,.005,'leg'),calf=sec(.42,.3,.005,'leg'),ankle=sec(.12,.3,.005,'leg'),
 joints=dict(pelvis=j('root',1),neck=j('neck01'),head=j('head'),**{k+s:j(b+s,t) for s in('.L','.R') for k,b,t in(('shoulder','upperarm01',0),('elbow','lowerarm01',0),('wrist','wrist',0),('hip','upperleg01',0),('knee','lowerleg01',0),('ankle','foot',0))}))
hd=fv[(abs(fv[:,0])<.01)&(fv[:,2]>P['head'][0][2]+.03)&(fv[:,1]>1.6)]
json.dump(M,open(OUT+'/hero.json','w'),indent=1); print(json.dumps(M))
