"""Render schematic orthographic views of the actual 05 treads in an unsaved Blender scene."""
import bpy,sys,json
from pathlib import Path
from math import pi
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'scripts'))
sys.dont_write_bytecode=True
from studio import *
src=bpy.context.scene
assert Path(bpy.data.filepath).stem=='Malibu_05'
data=json.loads((root/'reports/flight_05.json').read_text())
assert data['max_plan_difference_m']<.0001 and data['LOW']['count']==data['HIGH']['count']==27
flights=[(name,sorted([ob for ob in src.objects if ob.name.startswith('Flight.'+name+'.')],key=lambda ob:ob.name)) for name in ['HIGH','LOW']]
a=flights[0][1][0].location.x+.155
b=flights[0][1][-1].location.x-.155
ctr=(a+b)*.5
storeys=[('2F',4.72,.58),('1F',0.,.86),('B1',-4.68,.48)]
font_path=Path('/System/Library/Fonts/STHeiti Medium.ttc')
font=bpy.data.fonts.load(str(font_path)) if font_path.exists() else bpy.data.fonts[0]
def flat(name,c):
    m=mat(name,(0,0,0))
    n=m.node_tree.nodes.new('ShaderNodeEmission')
    n.inputs['Color'].default_value=(*c,1)
    m.node_tree.links.new(n.outputs[0],m.node_tree.nodes['Material Output'].inputs['Surface'])
    return m
fg=flat('Ink | ivory',(.88,.89,.83));soft=flat('Ink | soft',(.43,.539,.60))
mint=flat('Ink | stair',(.22,.81,.69));ochre=flat('Ink | amber',(.97,.514,.216))
slate=flat('Ink | datum',(.053,.093,.118));line=flat('Ink | graphite',(.104,.173,.194));navy=flat('Ink | recess',(.011,.026,.035))
def chart(label):
    sc=bpy.data.scenes.new(label)
    bpy.context.window.scene=sc
    sc.world=bpy.data.worlds.new('Graphite')
    sc.world.use_nodes=True
    sc.world.node_tree.nodes.get('Background').inputs['Color'].default_value=(.006,.013,.017,1.)
    sc.view_settings.view_transform='Standard'
    sc.view_settings.exposure=0
    sc.render.engine='CYCLES';sc.cycles.samples=10;sc.cycles.max_bounces=0;sc.cycles.use_denoising=False
    sc.render.resolution_x=1720;sc.render.resolution_y=1230;sc.render.resolution_percentage=100
    sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB'
    group('Drawing | '+label)
    cam=link(bpy.data.objects.new(label+' | orthogonal',bpy.data.cameras.new(label)))
    cam.data.type='ORTHO';cam.data.ortho_scale=17.2;cam.location=(ctr,0,16)
    sc.camera=cam;sc.render.filepath=str(root/'previews/revision05'/(label+'.png'))
    return sc
def txt(t,x,y,size,c,align='LEFT'):
    f=bpy.data.curves.new('Legend',type='FONT')
    f.size=size;f.align_x=align;f.align_y='CENTER';f.font=font;f.body=t;f.materials.append(c)
    o=link(bpy.data.objects.new('Key',f));o.location=(x,y,4.1)
def mark(x,y,x2,y2,c,w=.008,h=2.91):
    rod('Guide',[(x,y,h),(x2,y2,h)],w,c)
def arrow(x,y,u,v,c):
    direct=Vector((u-x,v-y)).normalized();end=Vector((u,v));q=end-direct*.34
    mark(x,y,*q,c,.019,3.4)
    side=Vector((-direct.y,direct.x))*.116
    mesh('Tip',[(*p,3.41) for p in (q+side,q-side,end)],[(0,1,2)],c)
def rect(x1,y1,x2,y2,c,z=-1.76):
    box('Section hatch',((x1+x2)/2,(y1+y2)/2,z),(x2-x1,y2-y1,.031),c)
def copy_treads(items,ink,shift=None):
    for obj in items:
        o=obj.copy();o.data=obj.data.copy();link(o)
        o.data.materials.clear();o.data.materials.append(ink)
        for p in o.data.polygons:p.material_index=0
        x,y,z=obj.location
        if shift is None:
            o.rotation_euler.x=pi/2
            o.location=(x,z,0.)
        else:
            o.location=(x,y-21.92+shift,0.)
            mark(x+.155,shift-.962,x+.155,shift+.962,navy,.009)
def span(y):
    for x in (b,a):mark(x,y-.12,x,y+.12,soft)
    mark(b,y,ctr-.94,y,soft);mark(ctr+.94,y,a,y,soft)
    txt(f'{a-b:.2f} m',ctr,y,.32,soft,'CENTER')
def render(sc):
    bpy.ops.render.render(write_still=True,scene=sc.name)
sc=chart('SECTION')
for k,(name,parts) in enumerate(flights):
    c=(mint,ochre)[k]
    copy_treads(parts,c)
    z=(0.,-4.68)[k]
    txt(('一层至二层   /   悬浮踏板','地下层至一层   /   靠墙扶手')[k],-3.94,z+(1.738 if k==0 else 1.17),.378,c)
    txt('27 级     进深 310 mm',-3.94,z+(1.276 if k==0 else .71),.308,soft)
    if k==0:arrow(3.61,z+1.14,-1.50,z+4.006,c)
    else:arrow(-2.589,-.556,2.694,-3.51,c)
for k,(name,z,d) in enumerate(storeys):
    for left,right in [(-6.41,b),(a,6.31)] if k<2 else [(-6.41,6.31)]:
        rect(left,z-d,right,z,slate)
        mark(left,z,right,z,fg,.015)
    txt(name,-8.38,z-.15,.483,fg)
    txt((' +4.72 m',' ±0.00 m',' −4.68 m')[k],-8.43,z-.602,.281,soft)
    if k<2:
        for x in (a,b):
            for i in range(15):mark(x,z-.171-i*.299,x,z-.295-i*.299,line,.007,-1.91)
for i in range(7):mark(a+.37+i*.278,0,a+.502+i*.278,0,mint,.011)
span(5.464)
mark(-4.61,1.019,3.75,-3.756,soft,.025)
txt('上楼',a+1.06,.351,.35,mint,'CENTER');txt('下楼',b-.89,.351,.35,ochre,'CENTER')
render(sc)
sc=chart('PLAN')
for k,(name,parts) in enumerate(flights):
    y=2.95-k*5.43;c=(mint,ochre)[k]
    txt(('一层上行   /   通往二层','一层下行   /   通往车库')[k],-8.24,y+1.697,.383,c)
    txt('踏板宽度   1.90 m',7.34,y+1.697,.285,soft,'RIGHT')
    rect(-7.535,y-1.096,6.665,y+1.096,slate)
    rect(-7.535,y+.964,6.665,y+1.122,line)
    copy_treads(parts,c,y)
    txt(('二层','一层')[k],-6.03,y,.379,fg,'CENTER')
    txt(('一层','地下层')[k],5.218,y,.379,fg,'CENTER')
    start,end=(a-.39,b+.39) if k==0 else (b+.39,a-.39)
    arrow(start,y,end,y,navy)
    for x in (a,b):
        for i in range(16):mark(x,y-1.04-.148*i,x,y-1.112-.148*i,line,.009,-2.23)
    span(y-1.544)
mark(-8.18,.136,7.31,.136,slate,.008)
txt('两段按相同的平面坐标分开展示，箭头从一层出发。',-8.26,-5.365,.322,soft)
render(sc)
