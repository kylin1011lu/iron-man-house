"""Connected paths for the 01 study, authored in metres and baked into the .blend."""
from bisect import bisect_right
from math import ceil, cos, exp, pi, radians, sin

from mathutils import Vector

LOWER = -4.68
UPPER = 4.72
EYE = 1.61
DRIVER = 1.17


class Path:
    """Piecewise-linear stations, parametrised by 3D arc length."""
    def __init__(self, pts):
        self.pts = [Vector(pts[0])]
        self.d = [0.]
        for pt in map(Vector,pts[1:]):
            ds = (pt-self.pts[-1]).length
            if ds > 1e-5:
                self.pts.append(pt)
                self.d.append(self.d[-1]+ds)
        self.length = self.d[-1]

    def at(self, s):
        if s <= 0:
            return self.pts[0]
        if s >= self.length:
            return self.pts[-1]
        i = bisect_right(self.d,s)-1
        return self.pts[i].lerp(self.pts[i+1],(s-self.d[i])/(self.d[i+1]-self.d[i]))

    def smooth(self, sigma):
        # Round the joins in metric space before the final constant-speed resampling.
        n = ceil(self.length/.045)
        weights = [exp(-.5*(i/5)**2) for i in range(-15,16)]
        result = []
        for i in range(n+1):
            s = i*self.length/n
            ds = min(sigma,s/3,(self.length-s)/3)/5
            result.append(sum((self.at(s+(j-15)*ds)*w for j,w in enumerate(weights)),
                              Vector((0,0,0)))/sum(weights))
        return Path(result)


def _walk(up):
    pts=[(-3.6,34,0),(-3.6,28.75,0),(-3.39,26.49,0),(-2.02,24.2,0),
         (-.65,23.32,0),(0,22.55,0),(0,21.75,0)]
    sign,level = (-1,UPPER) if up else (1,LOWER)
    for i in range(181):
        a = radians(90+sign*i)
        pts.append((3.25*cos(a),18.5+3.25*sin(a),level*max(0,(i-20)/160)))
    if up:
        # Clear both rail ends before crossing the rim, then follow the sea glass.
        onward=[(-.74,15.3),(-1.3,14.87),(-1.9,14.54),(-2.47,14.5),
                (-3.6,14.97),(-5.7,16.2),(-8.3,18.26),(-10.7,20.26),
                (-13.6,21.48),(-15.7,21.75),(-18,21.67),(-20.85,21.32),(-24,20.74)]
    else:
        # The lower handrail ends on the door axis. Pass on its east side.
        onward=[(.48,15.21),(.55,14.88),(.55,14.22),(.36,13.74),
                (.06,12.93),(-.08,11.8),(-.13,10.49),(-.5,9.37)]
    pts.extend((x,y,level) for x,y in onward)
    return Path(pts).smooth(.235)


def _drive():
    # Match the slope transitions in residence.garage() at each mesh station.
    pts=[]
    for j in range(30):
        t,k=j/29,.15
        level=(t*t/(2*k) if t<k else (1-k-(1-t)**2/(2*k) if t>1-k else t-k/2))/(1-k)
        pts.append((28.4,49-j,LOWER*level))
    for i in range(121):
        a = -i*pi/240
        pts.append((18.4+10*cos(a),19.25+10*sin(a),LOWER))
    return Path(pts+[(.35,9.25,LOWER)]).smooth(.32)


def _ease(t):
    t = min(1,max(t,0))
    return t*t*(3-2*t)


def install(s,cam,walk=_walk,walk_only=False):
    """Add independent, roll-free cameras. No cuts or active-camera assignment."""
    rate = s.render.fps/s.render.fps_base
    for name,path,speed,eye,end,lens in (
        ('WALK_GARAGE',walk(False),1.16,EYE,(-6.19,9.22,LOWER+1.12),18.5),
        ('WALK_SUITE',walk(True),1.16,EYE,(-25.02,24.3,UPPER+.95),19.0),
        ('DRIVE_IN',_drive(),3.3,DRIVER,(-6.19,9.25,LOWER+1.12),20.0)):
        if walk_only and name=="DRIVE_IN":continue
        frames = 1+round(rate*path.length/speed)
        height = Vector((0,0,eye))
        ob = cam(name,path.at(0)+height,path.at(1)+height,lens)
        ob['end_frame'] = frames
        ob['distance_m'] = path.length
        ob['eye_height_m'] = eye
        ob['speed_m_s'] = path.length*rate/(frames-1)
        ob['route'] = 'Static building. Select camera and scrub frames 1 to %d.' % frames
        previous = ob.rotation_euler.copy()
        for f in range(1,frames+1):
            d = (f-1)*path.length/(frames-1)
            pos = path.at(d)+height
            drive = name=='DRIVE_IN'
            start,stop = ((1.4,3.6) if drive else (1.06,1.72))
            forward = (path.at(d+stop)-path.at(d-start)).normalized()
            forward.z = (.85 if drive else .61)*forward.z-(.025 if drive else .112)
            target = (Vector(end)-pos).normalized()
            amount = _ease(1-(path.length-d)/(6 if drive else 3.8))
            direction = forward.normalized().lerp(target,amount)
            previous = direction.to_track_quat('-Z','Y').to_euler('XYZ',previous)
            ob.location = pos
            ob.rotation_euler = previous
            ob.keyframe_insert(data_path='location',frame=f)
            ob.keyframe_insert(data_path='rotation_euler',frame=f)
        ad = ob.animation_data
        ad.action.name = name+'.Motion'
        for fc in ad.action.layers[0].strips[0].channelbag(ad.action_slot).fcurves:
            for key in fc.keyframe_points:
                key.interpolation = 'LINEAR'
        s.frame_end = max(s.frame_end,frames)
    s.frame_set(1)
