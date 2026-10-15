"""Original contour-mesh prop. Blender 4.5: --background --python-exit-code 1 --python Art/build_fieldcase.py
No imported meshes/textures. The editable source, UVs and GLB are exported.
"""
import bpy, math, json
from pathlib import Path
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'Art'/'Exports'; OUT.mkdir(parents=True,exist_ok=True)
ASSETS=ROOT/'Demo'/'assets'; ASSETS.mkdir(parents=True,exist_ok=True)
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
scene=bpy.context.scene
scene.render.engine='CYCLES'; scene.cycles.samples=32
scene.cycles.use_denoising=True
scene.render.resolution_x=720; scene.render.resolution_y=600; scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'; scene.render.film_transparent=True
scene.world.color=(.16,.20,.24)
scene.view_settings.view_transform='AgX'
def material(name,color,metal=0,rough=.45):
    m=bpy.data.materials.new(name); m.diffuse_color=(*color,1); m.use_nodes=True
    p=m.node_tree.nodes.get('Principled BSDF'); p.inputs['Base Color'].default_value=(*color,1); p.inputs['Metallic'].default_value=metal; p.inputs['Roughness'].default_value=rough
    return m
paint=material('Enamel — deep teal',(.035,.22,.21),.35)
rubber=material('Gasket and grip',(.014,.026,.032),0,.7)
metal=material('Brushed warm aluminium',(.56,.62,.59),.85,.3)
cream=material('Warm stencil',(.90,.81,.58),0,.6)
red=material('Safety orange',(.82,.22,.065),.15)
def mesh(name,verts,faces,mat,bevel=.018):
    data=bpy.data.meshes.new(name); data.from_pydata(verts,[],faces); data.update()
    ob=bpy.data.objects.new(name,data); scene.collection.objects.link(ob); ob.data.materials.append(mat)
    bpy.context.view_layer.objects.active=ob; ob.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(island_margin=.025); bpy.ops.object.mode_set(mode='OBJECT')
    if bevel:
        mod=ob.modifiers.new('Edge highlights','BEVEL'); mod.width=bevel; mod.segments=3
        ob.modifiers.new('Weighted corner normals','WEIGHTED_NORMAL')
    ob.select_set(False); return ob
def contour(w,d,r,z,cx=0,cy=0):
    pts=[]
    for x,y,start in [(w/2-r,d/2-r,0),(-w/2+r,d/2-r,90),(-w/2+r,-d/2+r,180),(w/2-r,-d/2+r,270)]:
        for j in range(7):
            a=math.radians(start+j*90/6); pts.append((cx+x+r*math.cos(a),cy+y+r*math.sin(a),z))
    return pts
def shell(name,rings,mat):
    n=len(rings[0]); v=sum(rings,[]); f=[tuple(reversed(range(n))),tuple(range((len(rings)-1)*n,len(rings)*n))]
    for k in range(len(rings)-1):
        for i in range(n): f.append((k*n+i,k*n+(i+1)%n,(k+1)*n+(i+1)%n,(k+1)*n+i))
    return mesh(name,v,f,mat,.012)
# A tapered, rounded shell with a stepped lid and a recessed center panel.
shell('Case body — formed shell',[contour(2.2,1.38,.24,.05),contour(2.36,1.48,.25,.17),contour(2.40,1.52,.26,.84),contour(2.35,1.48,.25,.89)],paint)
shell('Continuous lid seal',[contour(2.37,1.50,.25,.88),contour(2.38,1.51,.25,.95)],rubber)
shell('Stepped lid',[contour(2.40,1.53,.25,.94),contour(2.42,1.55,.26,1.05),contour(2.24,1.38,.23,1.19),contour(2.10,1.24,.22,1.20)],paint)
shell('Inset identification panel',[contour(1.17,.69,.12,1.201),contour(1.15,.67,.12,1.218)],rubber)
# Cross is a single custom outline, not intersecting primitive boxes.
outline=[(-.10,-.26),(.10,-.26),(.10,-.10),(.26,-.10),(.26,.10),(.10,.10),(.10,.26),(-.10,.26),(-.10,.10),(-.26,.10),(-.26,-.10),(-.10,-.10)]
mesh('Inlaid medical cross',[(x,y,1.225) for x,y in outline],[tuple(range(12))],cream,0)
def sweep(name,path,radius,mat,sides=10):
    verts=[]
    for i,point in enumerate(path):
        tangent=Vector(path[min(i+1,len(path)-1)])-Vector(path[max(0,i-1)])
        tangent.normalize(); axis=tangent.cross(Vector((0,1,0))).normalized(); other=tangent.cross(axis).normalized()
        for j in range(sides):
            a=j*2*math.pi/sides; verts.append(Vector(point)+radius*(axis*math.cos(a)+other*math.sin(a)))
    faces=[]
    for k in range(len(path)-1):
        for j in range(sides): faces.append((k*sides+j,k*sides+(j+1)%sides,(k+1)*sides+(j+1)%sides,(k+1)*sides+j))
    faces += [tuple(reversed(range(sides))),tuple(range((len(path)-1)*sides,len(path)*sides))]
    return mesh(name,verts,faces,mat,.004)
# Curved, hollow carrying handle, mounting loops and continuous grip.
path=[]
for i in range(25):
    a=math.pi-i*math.pi/24; path.append((.49*math.cos(a),-.82,1.04+.45*math.sin(a)))
sweep('Bent aluminium handle',path,.047,metal)
sweep('Textured rubber handle grip',path[7:18],.067,rubber)
for side in [-1,1]:
    x=side*.77
    shell('Recessed latch bed',[contour(.26,.11,.035,.55,x,-.775),contour(.26,.11,.035,.91,x,-.775)],rubber)
    shell('Over-center latch',[contour(.16,.09,.025,.64,x,-.846),contour(.18,.09,.025,1.06,x,-.846)],metal)
    shell('Latch safety marker',[contour(.12,.095,.02,.72,x,-.85),contour(.12,.095,.02,.78,x,-.85)],red)
    # Protective rib follows the shell contour rather than covering it with a cube.
    for y in [-.53,.53]:
        sweep('Reinforced corner seam',[(side*1.06,y,.1),(side*1.17,y,.23),(side*1.19,y,.81)],.035,rubber)
    sweep('Rear hinge pin',[(x-.16,.77,.93),(x+.16,.77,.93)],.049,metal)
    for y in [-.48,.48]:
        shell('Inset foot',[contour(.28,.29,.07,.00,side*.83,y),contour(.28,.29,.07,.075,side*.83,y)],rubber)
# Stencil typography is editable curve geometry, converted only in the GLB.
def text(body,loc,size):
    data=bpy.data.curves.new('Stencil '+body,'FONT'); data.body=body; data.size=size; data.align_x='CENTER'; data.extrude=.0005
    ob=bpy.data.objects.new('Stencil '+body,data); scene.collection.objects.link(ob); ob.location=loc; ob.data.materials.append(cream)
text('SW / 06',(.0,.47,1.208),.14)
text('FIELD RESERVE',(.0,-.49,1.208),.105)
# Lighting/camera are kept out of the model export.
def area(name,pos,power,size):
    d=bpy.data.lights.new(name,'AREA'); d.energy=power; d.shape='DISK'; d.size=size; ob=bpy.data.objects.new(name,d); scene.collection.objects.link(ob); ob.location=pos; ob.rotation_euler=(Vector((0,0,.5))-ob.location).to_track_quat('-Z','Y').to_euler()
area('Large softbox',(1,-3,5),500,4); area('Cool rim',(-3,1,3),650,3); area('Top fill',(2,3,4),400,3)
# Work at convenient construction coordinates, then establish a real 60 cm prop.
root=bpy.data.objects.new('FieldCase — meter-scale root',None); scene.collection.objects.link(root)
for ob in list(scene.objects):
    if ob!=root:
        ob.parent=root
        if ob.type=='LIGHT': ob.data.energy*=.0625
root.scale=(.25,.25,.25)
scene.unit_settings.system='METRIC'
camd=bpy.data.cameras.new('Camera'); cam=bpy.data.objects.new('Camera',camd); scene.collection.objects.link(cam); scene.camera=cam; camd.type='ORTHO'; camd.ortho_scale=.9375
def camera(angle):
    cam.location=(math.sin(angle),-math.cos(angle),.775); cam.rotation_euler=(Vector((0,0,.17))-cam.location).to_track_quat('-Z','Y').to_euler()
camera(math.radians(32))
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'SupplyWatch_FieldCase.blend'))
bpy.ops.object.select_all(action='DESELECT')
for ob in scene.objects:
    if ob.type in {'MESH','FONT'}: ob.select_set(True)
root.select_set(True)
bpy.ops.export_scene.gltf(filepath=str(OUT/'SupplyWatch_FieldCase.glb'),export_format='GLB',use_selection=True,export_apply=True)
stats={'original':True,'mesh_objects':sum(o.type=='MESH' for o in scene.objects),'base_vertices':sum(len(o.data.vertices) for o in scene.objects if o.type=='MESH'),'uv_mapped':all(bool(o.data.uv_layers) for o in scene.objects if o.type=='MESH'),'turntable_frames':12,'units':'meters','nominal_width_m':.605,'license':'MIT'}
(OUT/'model-report.json').write_text(json.dumps(stats,indent=2))
scene.render.filepath=str(OUT/'fieldcase.png'); bpy.ops.render.render(write_still=True)
scene.render.resolution_x=440; scene.render.resolution_y=360
for frame in range(12):
    camera(math.radians(32+frame*30)); scene.render.filepath=str(ASSETS/f'case_{frame:02}.png'); bpy.ops.render.render(write_still=True)
print('FIELDCASE_COMPLETE',json.dumps(stats))
