"""Assemble v16 from the approved roof project. All inference is local to a new copy."""
from pathlib import Path
import sys, json, hashlib
from math import sin, cos, pi
from mathutils import Vector
import bpy

root=Path(__file__).resolve().parents[1]
sys.dont_write_bytecode=True
sys.path.insert(0,str(root/'scripts'))
import gallery16, suite16, garage16, living16, facade16, pacific16
from studio import group, link


def fireplace(s):
    # Bend and lengthen the tips independently. The base stays on the coals.
    flames=sorted((o for o in s.objects if o.name.startswith('Salon16.Hearth.Flame')),key=lambda o:o.name)
    assert len(flames)==32
    for j,o in enumerate(flames):
        o.shape_key_add(name='Still')
        lo=min(v.co.z for v in o.data.vertices)
        hi=max(v.co.z for v in o.data.vertices)
        phase=(j//2)*1.81
        for n in range(2):
            key=o.shape_key_add(name='Updraft '+str(n))
            key.slider_min=-1
            for v in key.data:
                d=(v.co.z-lo)/(hi-lo)
                v.co.z+=(v.co.z-lo)*(.23 if not n else .12)
                v.co.x+=d*d*.043*cos(3*d+phase+n)
                v.co.y+=d*d*.052*sin(4*d+phase+n)
            for f in range(1,554,3):
                key.value=.63*sin(f*(.41+.07*cos(phase)+.21*n)+phase)+.29*sin(f*.96+phase+2*n)
                key.keyframe_insert(data_path='value',frame=f)
    for j,lamp in enumerate(o.data for o in s.objects if o.name.startswith('Salon | firelight')):
        power=lamp.energy
        for f in range(1,554,3):
            lamp.energy=power*(1.+.095*sin(.39*f+j)+.047*sin(.884*f+2*j))
            lamp.keyframe_insert(data_path='energy',frame=f)


def camera_edit(s):
    group('80 / House • edited camera')
    movie=link(bpy.data.objects.new('TOUR_16',bpy.data.cameras.new('TOUR_16')))
    movie.rotation_mode='QUATERNION'
    movie.data.clip_start=.025
    movie.data.clip_end=12000
    shots=[]
    def take(title,cam,frames,ev=0.,first=None,drift=(0,0,0),target=None,weight=.32,night=False):
        ob=s.objects[cam]
        start=shots[-1]['end']+1 if shots else 1
        shots.append(dict(label=title,source=cam,first=first,start=start,end=start+frames-1,
                          delta_ev=ev,night=night))
        s.timeline_markers.new('16 / '+title,frame=start)
        delta=Vector(drift)
        for i in range(frames):
            if first is not None:s.frame_set(first+i)
            p=ob.matrix_world.translation.copy()
            q=ob.matrix_world.to_quaternion()
            t=i/(frames-1)
            # Gentle, nonzero speed at the cut, with no repeated frames.
            d=(.52*t+.48*t*t*(3.-2*t))
            if target is not None:
                p+=delta*(d-.5 if cam=='WORKSHOP_16' else d)
                q=(Vector(target)+delta*(d*weight)-p).to_track_quat('-Z','Y')
            movie.location=p
            movie.rotation_quaternion=q
            movie.data.lens=ob.data.lens
            movie.data.shift_x=ob.data.shift_x
            movie.data.shift_y=ob.data.shift_y
            for key in ['location','rotation_quaternion']:
                movie.keyframe_insert(data_path=key,frame=start+i)
            for key in ['lens','shift_x','shift_y']:
                movie.data.keyframe_insert(data_path=key,frame=start+i)
    take('Pacific','SEA_PULLBACK',160,first=1)
    take('Arrival','WALK_GARAGE',48,.12,first=61)
    a=s.objects['F004']
    take('Salon','F004',60,.54,drift=(-1.07,-.33,0),
         target=a.location+a.rotation_euler.to_quaternion()@Vector((0,0,-11)))
    take('Piano','LOUNGE_16',48,.18,drift=(.62,.43,.05),target=(4.37,7.21,1.781))
    a=s.objects['SUITE_16']
    take('Suite','SUITE_16',48,a['preview_delta_ev'],drift=a['tracking_delta_m'],target=a['aim_xyz'],weight=.5)
    take('Descent','WALK_GARAGE',84,.24,first=378)
    take('Workshop','WORKSHOP_16',48,0,drift=(.64,.17,0),target=(.32,7.67,-3.224),weight=.0)
    a=s.objects['SITE_13']
    aim=a.location+a.rotation_euler.to_quaternion()@Vector((0,0,-465))
    take('Moonlight','SITE_13',60,0,drift=(-14,19,9),target=aim,weight=.04,night=True)
    movie['edit_json']=json.dumps(shots)
    movie['end_frame']=shots[-1]['end']
    # The deliverable fits the film gate. Preserve 1–1347 for the original walkthroughs.
    s['Edit range']='TOUR_16 / 1–%d'%movie['end_frame']
    movie['description']='Full-frame cuts. Use film16.py for shot exposure and night lighting.'
    s.frame_set(1)
    return movie


def build():
    source=Path(bpy.data.filepath)
    assert bpy.app.background and source.stem=='Malibu_14'
    sha=hashlib.sha256(source.read_bytes()).hexdigest()
    assert sha==json.loads((root/'reports/junction_14.json').read_text())['sha256']
    s=bpy.context.scene
    s.frame_set(1)
    for module in [facade16,living16,suite16,garage16,gallery16,pacific16]:
        module.apply()
    fireplace(s)
    camera_edit(s)
    s.name='Malibu • Pacific rooms 16'
    s['Stage']='16 / 14 shell, living panorama, suite, workshop, coastal breeze and editorial camera.'
    s['Source 14']=sha
    s.render.filepath='//../previews/revision16/'
    s.camera=s.objects['F004']
    for screen in bpy.data.screens:
        if screen.name=='Layout':
            for a in screen.areas:
                if a.type=='VIEW_3D' and not a.spaces.active.use_local_camera:
                    a.spaces.active.camera=s.camera
    s.cycles.use_denoising=True
    s.cycles.max_bounces=8
    s.cycles.transparent_max_bounces=16
    bpy.context.view_layer.update()


if __name__=='__main__':
    build()
    bpy.context.preferences.filepaths.save_version=0
    out=Path(sys.argv[sys.argv.index('--')+1]) if '--' in sys.argv else root/'build/Malibu_16.blend'
    assert out.stem=='Malibu_16'
    bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,relative_remap=False)
