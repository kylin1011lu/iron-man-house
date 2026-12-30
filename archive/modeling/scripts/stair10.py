"""Malibu 10. Build two distinct circulation paths from the finished roof study."""
import sys
from pathlib import Path
from math import sin, cos, radians
import bpy
from mathutils import Vector

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root/'scripts'))
sys.dont_write_bytecode = True
from studio import group, slab, strip, rod, box, bevel, cut, area
from stair05 import UP, DOWN, LAND, A, B, U, Y, rm, lookup, cam
import routes

scene = bpy.context.scene
# Signed distance from the back of the water screen, positive toward the upper gallery.
# The lower stair follows the same bearing wall, then leaves on its eastward tangent.
R = 7.65
FLAT = .656
UPPER_END = 22*.303
LOWER_START = 15*.29
MOUTH = -22
PLATFORM = '21g / L1 • short flight and level turn'
LINER = '21h / Stair • curved stone cheek'


def line(d, offset=0.):
    if d <= 0:
        return -d, Y+offset
    a = d/R
    return -(R+offset)*sin(a), Y-R+(R+offset)*cos(a)


def pool(a, offset=0.):
    r = 3.42+offset
    return A[0]+r*cos(radians(a)), A[1]+r*sin(radians(a))


def path(fn, start, end, offset, n):
    return [fn(start+(end-start)*i/n, offset) for i in range(n+1)]


def band(fn, a, b, near, far, n):
    return path(fn, a,b,near,n) + path(fn, b,a,far,n)


def cleanup():
    for key in (UP, DOWN, LAND):
        for ob in list(bpy.data.collections[key].objects):
            if ob.name not in ('Upper lightwell guard', 'Oculus | edging'):
                rm(ob)
    bpy.data.collections[LAND].name = '21c / Gallery and stair openings'


def decks():
    """Weld the obsolete rectangular wells closed, then subtract the new footprints."""
    group('21c / Gallery and stair openings')
    for name,lo,hi in [('01 | Main continuous slab',-.86,0.),('Upper gallery',4.14,U)]:
        deck = scene.objects[name]
        for mod in list(deck.modifiers):
            assert mod.type=='BEVEL'
            deck.modifiers.remove(mod)
        # Keep clear of the original circular oculus at the front of the gallery.
        fill = box('Old well',(-.435,Y,(lo+hi)*.5),(8.52,2.075,hi-lo),deck.data.materials[0])
        mod = deck.modifiers.new('Close straight opening','BOOLEAN')
        mod.operation='UNION'
        mod.solver='EXACT'
        mod.object=fill
        bpy.context.view_layer.objects.active = deck
        bpy.ops.object.modifier_apply(modifier=mod.name)
        rm(fill)
        if hi == U:
            # Keep a soffit above the low treads. Cut through at the sixth riser.
            outline = band(line,1.515,UPPER_END,-1.073,1.018,66)
        else:
            # The B1 landing remains under the intact east portion of the main slab.
            outline = [line(-1.25,-.876)] + band(line,0,LOWER_START,-.876,1.018,55) + [line(-1.25,1.018)]
        cut(deck,slab('New stairwell',outline,lo-.22,hi+.22,None))
        if hi == 0:
            for face in deck.data.polygons:
                if face.normal.z>.99:
                    face.material_index=1
        bevel(deck,.024)
    # Recess the final limestone tread into the garage finish without changing
    # the existing slab perimeter or leaving two faces fighting at -4.68 m.
    garage=scene.objects['Garage slab']
    bpy.context.view_layer.objects.active=garage
    for mod in list(garage.modifiers):
        assert mod.type=='BEVEL'
        bpy.ops.object.modifier_apply(modifier=mod.name)
    cut(garage,box('Flush threshold pocket',(3.58975,Y+.0825,B),(.3245,1.861,.218),None))
    # Keep both returns open where the stairs actually meet the floor.
    edge=[line(1.48,.985)] + path(line,1.48,UPPER_END,-1.101,72)
    strip('Upper | swept gallery glass',edge,U,U+1.014,glass,.018,.003)
    rod('Upper | swept trim',[(x,y,U+1.014) for x,y in edge],.014,steel)
    lip=path(line,LOWER_START,.014,-.901,60)
    strip('Lower | curved side glass',lip,0,.645,glass,.016,.003)
    rod('Lower | fine edging',[(x,y,.645) for x,y in lip],.009,steel)
    for name,d,inner,z,h in [('West',LOWER_START,-.863,0,.86),('Gallery',UPPER_END,-1.06,U,.58)]:
        slab('Landing | '+name+' fascia',band(line,d,d+.081,inner,.976,2),z-h+.006,z-.002,stone,.006)


def profile(ob,fn,d,z,i):
    xy=fn(d)
    ob['station']=i
    ob['level_m']=z
    ob['walk_xy']=list(xy)
    ob['normal_xy']=list(Vector(fn(d,1))-Vector(xy))
    return ob


def vestibule():
    group(PLATFORM)
    # Four closed, splayed risers. The fourth tread and the complete landing are flush.
    for i in range(4):
        a,b=MOUTH*(4-i)/4,MOUTH*(3-i)/4
        z=FLAT*(i+1)/4
        ob=slab('Flight.SHORT.%02d'%(i+1),band(pool,a,b,-1.057,.987,7),0,z,stone,.009)
        profile(ob,pool,(a+b)/2,z,i+1)
    # The landing bridges the B1 flight at its western end. Never fill that void.
    turn=slab('Landing | level turn',band(pool,0,90,-1.089,.987,96),FLAT-.155,FLAT,stone,.009)
    turn['level_m']=FLAT
    slab('Landing | curved plinth',band(pool,0,56,-1.066,.976,56),0,FLAT-.154,lining,.008)
    slab('Landing | inner apron',band(pool,56,90,-1.066,-.975,36),0,FLAT-.154,lining,.004)
    # Matching curved return on the right of the short steps, touching the back wall at 90°.
    strip('Landing | returning limestone',path(pool,MOUTH,90,1.065,112),0,4.145,lining,.156,.008)
    for i in range(1,11):
        x,y=pool(MOUTH+i*10,.988)
        rod('Landing | recessed joint',[(x,y,.02),(x,y,4.138)],.003,joint)
    # Narrow strip on the inside of the fourth tread, against the screen curb.
    slab('Landing | threshold',band(pool,0,90,-1.123,-1.084,96),FLAT-.056,FLAT-.004,stone,.005)


def wall():
    group(LINER)
    # Two flights share this face only in the west quadrant. Leave a passage into
    # the lower flight below the final cantilevers, next to the prints.
    for a,b,bottom in [(0,LOWER_START,B),(LOWER_START,UPPER_END,2.985)]:
        slab('Stair | curved receiver',band(line,a,b,.988,1.162,55),bottom,5.765,lining,.006)
    x,y=line(LOWER_START,1.069)
    strip('Stair | west jamb',[(x,y),(x,22.928)],B,2.99,lining,.154,.006)
    for i in range(1,10):
        d=i*UPPER_END/10
        x,y=line(d,.988)
        rod('Stair | fine joint',[(x,y,B if d<LOWER_START else 2.99),(x,y,5.753)],.003,joint)
    rod('Stair | gallery coping', [(*line(i*UPPER_END/80,1.067),5.768) for i in range(81)],.014,steel)


def flying(label,i,a,b,z,inner,depth):
    mid=(a+b)/2
    start,end=sorted((a,b))
    # The ends enter a bronze socket in the stone wall. No spine, post or riser.
    ext=.008 if i else 0.
    p=start-ext if a<b else start
    q=end+ext if a>b else end
    ob=slab('Flight.%s.%02d'%(label,i+1),band(line,p,q,inner,1.011,4),z-depth,z,stone,.008)
    profile(ob,line,mid,z,i+1)
    ob.data.materials.append(under)
    for face in ob.data.polygons:
        if face.normal.z<-.9:
            face.material_index=1
    slab('Tread | socket',band(line,start+.011,end-.011,.938,1.019,3),z-depth+.007,z-.009,joint,.004)
    slab('Tread | honed inset',band(line,start+.032,end-.032,inner+.062,.92,3),z-depth-.007,z-depth+.003,under,.004)


def low_station(i):
    return (15-i)*(.29 if i<=15 else 3.75/12)


def flights():
    group(UP)
    for i in range(22):
        flying('HIGH',i,i*.303,(i+1)*.303,FLAT+(U-FLAT)*(i+1)/22,-1.039,.092)
    group(DOWN)
    for i in range(27):
        flying('LOW',i,low_station(i),low_station(i+1),B*(i+1)/27,-.846,.098)
    # Wall rail follows the exact same tangent as the treads below it.
    def rail(t):
        return (*line(low_station(t),.883),.933+B*t/27)
    rod('B1 | wall rail',[rail(i/4) for i in range(109)],.031,steel,res=4)
    for t in [.32,3.4,6.5,9.56,12.64,15.76,18.84,21.92,25.,26.76]:
        x,y,z=rail(t)
        d=low_station(t)
        rod('B1 | bracket',[(x,y,z),(x,y,z-.072),(*line(d,.998),z-.072)],.012,steel)
        box('B1 | mounting plate',(*line(d,.981),z-.072),(.071,.018,.092),steel,.007,max(d/R,0))


def walks(up):
    pts=[(-3.6,34,0),(-3.6,28.75,0),(-3.59,27.29,0)]
    if up:
        pts += [(0,25.45,0),(6.96,25.28,0),(8.60,24.55,0),(8.93,23.19,0),(8.,21.92,0),
                (6.26,20.39,0),(5.61,17.11,0),(4.87,16.16,0),(3.86,16.12,0),(3.19,16.65,0)]
        pts += [(*pool(MOUTH*(1-i/4)),i*FLAT/4) for i in range(5)]
        pts += [(*pool(i*2),FLAT) for i in range(1,46)]
        pts += [(*line(i*.303),FLAT+(U-FLAT)*i/22) for i in range(1,23)]
        pts += [(x,y,U) for x,y in [(-6.58,18.58),(-7.56,18.46),(-8.56,18.96),(-10.99,21.13),
                                      (-14.93,21.71),(-18,21.67),(-20.85,21.32),(-24,20.74)]]
    else:
        pts += [(-6.83,25.827,0),(-9.19,25.16,0),(-9.725,24.065,0),(-9.46,22.173,0),
                (-8.61,21.485,0),(-7.24,20.42,0),(-6.03,20.01,0),(-5.06,20.12,0)]
        pts += [(*line(low_station(i)),B*i/27) for i in range(28)]
        pts += [(x,y,B) for x,y in [(4.56,Y),(5.228,21.725),(5.46,21.232),(5.46,20.4),(5.46,16.44),
                                      (5.46,12.42),(4.98,10.76),(3.99,9.82),(1.87,9.39),(-.5,9.37)]]
    return routes.Path(pts).smooth(.31)


def accents():
    s=scene
    group('21f / Atrium • evening fixtures')
    def point(name,xyz,target,energy):
        ob=s.objects[name]
        ob.location=xyz
        ob.rotation_euler=(Vector(target)-Vector(xyz)).to_track_quat('-Z','Y').to_euler()
        ob.data.energy=energy
    point('Evening | Landing',(-3.6,19.95,.20),(-4.0,21.3,.2),9)
    point('Evening | Rivulets',(1.13,20.15,1.29),(2.6,21.81,.9),15)
    point('Stair | wash.001',(-3.45,19.65,3.58),(-3.71,21.93,1.9),12)
    point('Stair | wash.002',(1.1,21.,3.95),(1.15,21.63,.5),34)
    point('Stair | slot',(-2.9,21.35,-1.15),(-1.64,22.66,-2.9),29)
    point('Descending | step wash',(-3.4,20.34,-.655),(-3.63,21.45,-.14),24)
    point('Hall | reflected wash',(-2.2,20.14,.69),(-3.35,22.11,1.23),7)
    point('Cove | amber grazing',(.98,19.65,.79),(1.6,20.79,3.51),62)
    s.objects['Evening | Prints'].data.energy=53
    area('Short | wash',(2.8,16.37,3.42),(2.98,18.19,.38),79,1.38,.44,(1,.75,.41))
    area('Turn | glow',(1.94,19.88,1.03),(2.24,20.97,.656),14,1.13,.07,(1,.84,.5))
    for ob in bpy.data.collections['21f / Atrium • evening fixtures'].objects:
        ob.hide_render=ob.hide_viewport=True


def cameras():
    def reuse(name,loc,aim,f):
        ob=scene.objects[name]
        ob.animation_data_clear()
        ob.rotation_euler=(Vector(aim)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
        return ob
    routes.install(scene,reuse,walk=walks,walk_only=True)
    for name in ('WALK_GARAGE','WALK_SUITE'):
        scene.timeline_markers[name+' end'].frame=scene.objects[name]['end_frame']
    scene.frame_set(1)
    for name in ('ATRIUM_LANDING','ATRIUM_TURN','ATRIUM_WIDE'):
        scene.camera=atrium_camera(name)
    # In Solid mode opaque proxy glass hides the tread edges. Cycles still
    # renders the full water film, glints and glazing.
    for name in ('Water screen','Upper | swept gallery glass','Lower | curved side glass'):
        scene.objects[name].display_type='WIRE'
    scene.objects['Curtain | highlights'].display_type='BOUNDS'
    for screen in bpy.data.screens:
        for area_ui in screen.areas:
            if screen.name=='Layout' and area_ui.type=='VIEW_3D':
                view=area_ui.spaces.active
                if view.camera and not view.use_local_camera:
                    view.camera=scene.camera
                view.region_3d.view_perspective='CAMERA'
                view.region_3d.view_camera_zoom=3.
                view.region_3d.view_camera_offset=(0,0)


def atrium_camera(name):
    views={
        'ATRIUM_LANDING': ((-.51,13.52,1.28),(1.29,18.5,1.31),29.8),
        'ATRIUM_WIDE': ((-3.44,10.78,1.42),(-.65,18.5,1.52),24.85),
        'ATRIUM_TURN': ((-1.41,12.44,1.30),(-.79,18.5,1.27),26.1)
    }
    return cam(name,*views[name])


def build():
    assert bpy.app.background and Path(bpy.data.filepath).stem=='Malibu_09'
    global stone, lining, joint, steel, under, glass
    stone,lining,joint,steel,under,glass=map(lookup,[
        'Step | umber limestone','Stair | champagne limestone','Lining | recessed bronze',
        'Stair | brushed champagne','Step | honed underside','Stair | crystal'])
    cleanup()
    decks()
    vestibule()
    wall()
    flights()
    accents()
    cameras()
    scene.name='Malibu • atrium 10'
    scene['Stage']='10 / Entry in four rises, level quarter-turn and floating arc. Separate B1 tangent.'
    scene.render.filepath='//../previews/revision10/'
    bpy.context.view_layer.update()
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(root/'build/Malibu_10.blend'),compress=True,relative_remap=False)


if __name__=='__main__':
    build()
