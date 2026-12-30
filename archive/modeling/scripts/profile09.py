"""Read-only comparison of actual visible contour pixels in the saved Blender files."""
from pathlib import Path
import json
import bpy
from mathutils import Vector

ROOT=Path(__file__).resolve().parents[1]
ROOF='Roof | continuous sweep'
# Stations on the visible lower edges, manually picked in the 1700 x 1080 film
# crop. At shadow transitions choose the lower arris, not the top of the fascia.
STATIONS={
    'upper':[(167,214),(230,215),(280,214),(310,215),(350,219),(400,220),(450,225),
             (530,229),(570,231),(600,234),(620,235),(650,239),(670,241)],
    'visor':[(167,327),(230,328),(250,327),(280,327),(550,308),(570,309),
              (600,307),(650,305),(700,302),(750,300),(800,295),(850,291),(900,287)],
    'front':[(230,440),(250,442),(280,441),(310,441),(350,439),(400,434),(450,430),
             (500,425),(550,419),(600,414),(650,409),(700,403),(750,400),(800,395),
             (850,392),(880,390),(1000,387),(1060,387),(1100,387),(1150,390)]}
BANDS={'upper':(148,262),'visor':(254,342),'front':(350,464)}

def measure(ver):
    bpy.ops.wm.open_mainfile(filepath=str(ROOT/'build'/f'Malibu_{ver}.blend'),load_ui=False)
    scene=bpy.context.scene
    scene.frame_set(1)
    graph=bpy.context.evaluated_depsgraph_get()
    sea=scene.objects['EXT_NEAR']
    land=scene.objects['SITE_MATCH']
    def cast(cam,x,y):
        d=cam.matrix_world.to_quaternion()@Vector((36*(x/3840-.5+cam.data.shift_x),
            36*((804-y)/3840+cam.data.shift_y),-cam.data.lens))
        ok,hit,n,i,obj,m=scene.ray_cast(graph,cam.location,d)
        return obj.name if ok else ''
    ans={}
    for region,pts in STATIONS.items():
        tags=('Lounge | intermediate visor',) if region=='visor' else (ROOF,'Roof | shaded edge')
        a,b=BANDS[region]
        ys=[max(y for y in range(a,b) if cast(sea,1670+x,265+y) in tags) for x,_ in pts]
        errors=[abs(y-z) for y,(_,z) in zip(ys,pts)]
        ans[region]={'model_y_px':ys,'mean_abs_y_error_px':round(sum(errors)/len(pts),2),
                     'max_abs_y_error_px':max(errors)}
    # Trace the foreground edge from bottom to top, where it covers the
    # intermediate visor. Report deviation from its own end-to-end chord.
    xs=list(range(625,801,5))
    ey=[]
    for x in xs:
        v=[y for y in range(175,285) if cast(land,805+x,675+y)=='Lounge | intermediate visor']
        ey.append(max(v)+1)
    excursion=[(ey[0]+(ey[-1]-ey[0])*(x-xs[0])/(xs[-1]-xs[0]))-v for x,v in zip(xs,ey)]
    ans['land_edge']={'x_px':xs,'y_px':ey,'peak_above_chord_px':round(max(excursion),2),
                      'min_y':min(ey),'max_y':max(ey)}
    print(ver,[(k,d.get('mean_abs_y_error_px',d.get('peak_above_chord_px'))) for k,d in ans.items()])
    return ans

if __name__=='__main__':
    assert bpy.app.background
    import sys
    versions=tuple(sys.argv[sys.argv.index('--')+1:]) if '--' in sys.argv else ('08','09')
    assert versions and all(v in ('08','09','10','11','12','13','14','16','17','18','19','20') for v in versions)
    out={'unit':'pixels at 3840 x 1608, local crop coordinates',
         'stations_film_xy_px':STATIONS,'film_crop':'previews/audit/film/core.png',
         'notes':'Selected sea-view lower edges only. The land-side excursion measures the model relative to its own chord, not film accuracy.',
         'versions':{v:measure(v) for v in versions}}
    (ROOT/'reports'/f'profiles_{versions[-1]}.json').write_text(json.dumps(out,indent=2)+'\n')
