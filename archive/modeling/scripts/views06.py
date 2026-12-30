"""Still cameras for comparing 05 and 06 without changing the saved camera poses."""
import bpy,sys
from math import radians
from mathutils import Vector
from pathlib import Path

def cameras(s):
    def new(name,xyz,target,lens):
        o=bpy.data.objects.new(name,bpy.data.cameras.new(name))
        s.objects['EXT_NEAR'].users_collection[0].objects.link(o)
        o.location=xyz
        o.rotation_euler=(Vector(target)-Vector(xyz)).to_track_quat('-Z','Y').to_euler()
        o.data.lens=lens
        o.data.clip_end=2200
        o.data.sensor_fit='HORIZONTAL'
        return o
    # 10 image observations in the 00:09:25.816 pullback. 36 mm sensor width.
    o=new('EXT_BUTTRESS',(-13.12478612,-77.58076261,11.89834281),(0,0,0),45.98173593)
    o.rotation_euler=(radians(90-7.28845675),0,radians(1.88313332))
    new('CURVES',(-23,-8.3,3.45),(-15.41,4.76,2.36),30.)
    new('PLAN',(0.,-10.,76.),(-.7,8.1,5.),35.1)

def render():
    s=bpy.context.scene
    if 'EXT_BUTTRESS' not in s.objects:cameras(s)
    args=sys.argv[sys.argv.index('--')+1:]
    dst=Path(args[0]).resolve();dst.mkdir(exist_ok=True,parents=True)
    w=int(args[1]);r=s.render
    r.resolution_x=w;r.resolution_y=round(w*1608/3840);r.resolution_percentage=100
    r.use_persistent_data=True
    r.image_settings.file_format='PNG';r.image_settings.color_mode='RGB'
    s.cycles.samples=int(args[2]);s.cycles.use_denoising=True;s.cycles.max_bounces=5
    crops={'F032':(1700,110,1100,320),'EXT_BUTTRESS':(1280,120,1460,858),'core':(1670,265,1700,1080)}
    for key in args[3:]:
        cam={'core':'EXT_NEAR','EXT_SITE':'SITE_MATCH','EXT_SITE_fixed':'EXT_SITE'}.get(key,key)
        s.camera=s.objects[cam]
        r.use_border=r.use_crop_to_border=key in crops
        if key in crops:
            x,y,a,b=crops[key]
            r.border_min_x=(x+.03)/3840;r.border_max_x=(x+a+.03)/3840
            r.border_min_y=(1608-y-b+.03)/1608;r.border_max_y=(1608-y+.03)/1608
        r.filepath=str(dst/(('05-' if Path(bpy.data.filepath).stem=='Malibu_05' else '')+key+'.png'))
        bpy.ops.render.render(write_still=True)

if __name__=='__main__':render()
