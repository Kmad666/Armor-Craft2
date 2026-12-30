"""Render a mesh (.npz: v, tris/quads list, extra eye mesh) from several views with Cycles."""
import bpy, numpy as np, sys, math, mathutils
def scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.samples=24; s.cycles.use_denoising=True
    s.render.film_transparent=False; s.view_settings.view_transform='AgX'
    w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True
    w.node_tree.nodes['Background'].inputs[0].default_value=(.5,.52,.56,1); w.node_tree.nodes['Background'].inputs[1].default_value=.35
    def area(loc,size,e,col=(1,1,1)):
        l=bpy.data.lights.new('a','AREA'); l.size=size; l.energy=e; l.color=col
        o=bpy.data.objects.new('a',l); o.location=loc; s.collection.objects.link(o)
        o.rotation_euler=(mathutils.Vector((0,0,1.1))-mathutils.Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
    return s,area
def to_mesh(name,v,faces,subdiv=1):
    # Y-up -> Blender Z-up (x, -z, y)
    me=bpy.data.meshes.new(name); me.from_pydata([(a,-c,b) for a,b,c in v],[],faces); me.update()
    for p in me.polygons: p.use_smooth=True
    o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o)
    if subdiv: m=o.modifiers.new('s','SUBSURF'); m.levels=m.render_levels=subdiv
    return o
VIEWS={'full':[(0,1.0,0,1.0),(38,1.0,0,1.0),(90,1.0,0,1.0),(180,1.0,0,1.0),(215,1.0,0,1.0)],
 'upper':[(0,1.42,0,.5),(38,1.42,0,.5),(90,1.42,0,.5),(180,1.42,0,.5)],
 'face':[(0,None,0,.17),(35,None,0,.17),(90,None,0,.21)],
 'hand':[(0,'h',.39,.15),(90,'h',.39,.15),(50,'h',.39,.15)],
 'lower':[(0,.5,0,.54),(38,.5,0,.54),(90,.5,0,.54),(180,.5,0,.54)]}
def render(objs,out,layout='full',H=1.0,W=440,HT=900,top=None):
    s=bpy.context.scene; from PIL import Image
    cam=bpy.data.cameras.new('c'); cam.type='ORTHO'; co=bpy.data.objects.new('c',cam); s.collection.objects.link(co); s.camera=co
    bpy.context.view_layer.update(); rig=[o for o in s.objects if o.type=='LIGHT']; base=[o.matrix_world.copy() for o in rig]
    ims=[]
    if layout in('face','hand'): W,HT=700,800
    if layout in('upper','lower'): W,HT=560,620
    s.render.resolution_x,s.render.resolution_y=W,HT
    for i,(az,y,_,half) in enumerate(VIEWS[layout]):
        cx=0; cz=0
        if y is None: y=top-.13
        elif y=='h': y=.93; cx=_; cz=.2
        else: y*=(top/1.9 if top else 1)
        half*=1.02*(top/1.9)
        R=mathutils.Matrix.Rotation(math.radians(az),4,'Z')
        co.matrix_world=mathutils.Matrix.Translation((cx,-cz,y))@R@mathutils.Matrix.Translation((0,-6,0))@mathutils.Matrix.Rotation(math.pi/2,4,'X')
        cam.ortho_scale=2*half*max(1,W/HT) if W>HT else 2*half
        for o,b in zip(rig,base): o.matrix_world=R@b
        s.render.filepath=f'/tmp/r_{i}.png'; bpy.ops.render.render(write_still=True); ims.append(Image.open(s.render.filepath).convert('RGB'))
    sh=Image.new('RGB',(W*len(ims),HT)); [sh.paste(m,(i*W,0)) for i,m in enumerate(ims)]; sh.save(out)
    for o,b in zip(rig,base): o.matrix_world=b
def lights(area):
    area((-2.2,-3,3.4),1.2,170,(1,.97,.93)); area((3,-2,1.4),2.5,28,(.85,.92,1)); area((1.5,3,3),1.2,130,(.9,.95,1)); area((-3,2.0,1.5),1.2,60)
def mat(o,col=(.42,.40,.385),rough=.55):
    m=bpy.data.materials.new('m'); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=rough; o.data.materials.append(m)
