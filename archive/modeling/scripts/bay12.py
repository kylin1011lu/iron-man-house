"""In-memory Panorama mock-up. Call build() once, before saving the next version.

Uses the measured sweep between the two existing jambs as its datum. Sizes,
materials and the extent of stone at the perimeter are design estimates.
"""
import sys
from math import floor
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from studio import group, link, mat, mesh

FIRST, LAST = 37, 41
COLLECTION = '43 / Lounge • curved bay study'
Z = Vector((0, 0, 1))


def glazing():
    """Keep two refracting interfaces. Tinted shadow rays approximate direct light."""
    m = mat('Bay | bronze-grey 16 mm', (.305, .336, .342), .027)
    nodes, links = m.node_tree.nodes, m.node_tree.links
    bs = nodes['Principled BSDF']
    bs.inputs['IOR'].default_value = 1.51
    bs.inputs['Transmission Weight'].default_value = 1.
    path = nodes.new('ShaderNodeLightPath')
    shadow = nodes.new('ShaderNodeBsdfTransparent')
    shadow.inputs[0].default_value = (.31, .34, .345, 1)
    mix = nodes.new('ShaderNodeMixShader')
    path.location, shadow.location, mix.location = (0, 520), (0, -610), (360, 0)
    nodes['Material Output'].location = (600, 0)
    links.new(path.outputs['Is Shadow Ray'], mix.inputs[0])
    links.new(bs.outputs[0], mix.inputs[1])
    links.new(shadow.outputs[0], mix.inputs[2])
    links.new(mix.outputs[0], nodes['Material Output'].inputs['Surface'])
    return m


def stone():
    """Honed, vein-cut perimeter stones with open pores at millimetre scale."""
    m = mat('Bay | vein cut limestone', (.38, .303, .215), .36)
    nodes, links = m.node_tree.nodes, m.node_tree.links
    bs = nodes['Principled BSDF']
    pos = nodes.new('ShaderNodeNewGeometry')
    pos.location = (-1200, 130)
    scale = nodes.new('ShaderNodeVectorMath')
    scale.operation = 'MULTIPLY'
    scale.inputs[1].default_value = (1.35, 18., 1.)
    scale.location = (-960, 120)
    links.new(pos.outputs['Position'], scale.inputs[0])
    band = nodes.new('ShaderNodeTexNoise')
    band.location = (-700, 220)
    band.inputs['Scale'].default_value = 1.
    band.inputs['Detail'].default_value = 5.
    band.inputs['Distortion'].default_value = .35
    links.new(scale.outputs[0], band.inputs[0])
    ramp = nodes.new('ShaderNodeValToRGB')
    ramp.location = (-430, 220)
    for element, at, color in zip(ramp.color_ramp.elements, (.31, .69),
                                  ((.231, .169, .121, 1.), (.534, .435, .31, 1.))):
        element.position, element.color = at, color
    links.new(band.outputs['Fac'], ramp.inputs[0])
    links.new(ramp.outputs[0], bs.inputs['Base Color'])
    pore = nodes.new('ShaderNodeTexNoise')
    pore.location = (-680, -170)
    pore.inputs['Scale'].default_value = 310.
    pore.inputs['Detail'].default_value = 2.8
    links.new(pos.outputs['Position'], pore.inputs[0])
    bump = nodes.new('ShaderNodeBump')
    bump.location = (-370, -180)
    bump.inputs['Strength'].default_value = .19
    bump.inputs['Distance'].default_value = .00047
    links.new(pore.outputs['Fac'], bump.inputs['Height'])
    links.new(bump.outputs[0], bs.inputs['Normal'])
    return m


def cut_back(s):
    """Remove exactly four old faces and split both round rails at the jambs."""
    pane = s.objects['Panorama.Panes']
    data = pane.data
    assert data.users == 1 and len(data.vertices) == 200 and len(data.polygons) == 99
    vs = [pane.matrix_world @ v.co for v in data.vertices]
    for number, index in ((7, FIRST), (8, LAST)):
        post = s.objects[f'Panorama.Mullion.{number:03d}']
        for k, point in enumerate(post.data.splines[0].points):
            assert (post.matrix_world @ point.co.xyz - vs[index+100*k]).length < .0001
        bpy.data.objects.remove(post, do_unlink=True)
    for n in ('Panorama.Sill', 'Panorama.Sill.001'):
        rail = s.objects[n].data
        sp = rail.splines[0]
        assert rail.users == 1 and sp.type == 'POLY' and len(sp.points) == 100
        values = [p.co.copy() for p in sp.points]
        rail.splines.remove(sp)
        for part in (values[:FIRST+1], values[LAST:]):
            seg = rail.splines.new('POLY')
            seg.points.add(len(part)-1)
            for pt, value in zip(seg.points, part):
                pt.co = value
    bm = bmesh.new()
    bm.from_mesh(data)
    remove = [v for v in bm.verts if FIRST < v.index % 100 < LAST]
    bmesh.ops.delete(bm, geom=remove, context='VERTS')
    bm.to_mesh(data)
    bm.free()
    data.update()
    assert len(data.polygons) == 95 and len(data.vertices) == 194
    return vs


def sweep(name, rows, material, radius=0):
    """Closed rectangular profiles along the arc or the inclined stiles."""
    verts = [v for row in rows for v in row]
    faces = [(0, 3, 2, 1)]
    for i in range(0, len(verts)-4, 4):
        for j in range(4):
            a, b = i+j, i+(j+1)%4
            faces.append((a, b, b+4, a+4))
    faces.append(tuple(range(len(verts)-4, len(verts))))
    return mesh('Bay | '+name, verts, faces, material, radius, recalc=True)


def build():
    s = bpy.context.scene
    assert COLLECTION not in bpy.data.collections
    group(COLLECTION)
    vs = cut_back(s)
    roof = s.objects['Roof | continuous sweep']
    metal = mat('Bay | dark anodised bronze', (.155, .12, .085), .28, .77)
    edge = mat('Bay | satin champagne', (.386, .283, .174), .32, .82)
    seal = mat('Bay | EPDM gasket', (.013, .011, .009), .54)
    tile = stone()
    glass = glazing()

    # Interpolate the four original chords. Use the actual roof underside for
    # each head and reveal station, since the old rail sits inside the canopy.
    def curve(u, row):
        index = floor(u)
        t = u-index
        a, b, c, d = vs[index+row-1:index+row+3]
        return (2*b+(c-a)*t+(2*a-5*b+4*c-d)*t**2+(-a+3*b-3*c+d)*t**3)*.5

    def soffit(p):
        ok, hit, normal, _ = roof.ray_cast(roof.matrix_world.inverted() @ Vector((p.x, p.y, 2.8)), Z, distance=2.)
        assert ok and normal.z < -.85, p
        return (roof.matrix_world @ hit).z

    def axes(u):
        base, top = curve(u, 0), curve(u, 100)
        tangent = (curve(u+.01, 0)-curve(u-.01, 0)).normalized()
        inward = Z.cross(tangent)
        up = (top-base)/top.z
        height = soffit(top)
        height = soffit(base+up*height)
        return base, tangent, inward, up, height

    def stations(a, b, n=32):
        return [axes(a+(b-a)*i/n) for i in range(n+1)]

    def rail(name, material, side, depth, heights, radius, run=None):
        rows = []
        for base, _, inward, up, height in run or line:
            corners = []
            for d, h in ((depth[0], heights[0]), (depth[1], heights[0]),
                         (depth[1], heights[1]), (depth[0], heights[1])):
                if side == 'floor':
                    p = base+Z*h
                elif side == 'reveal':
                    p = base+up*height
                    p.z = soffit(p+inward*d)+h
                else:
                    p = base+up*(h+(height if side == 'head' else 0))
                corners.append(p+inward*d)
            rows.append(corners)
        return sweep(name, rows, material, radius)

    line = stations(FIRST, LAST)
    length = sum((a[0]-b[0]).length for a, b in zip(line, line[1:]))
    # Glass is closed, including its concealed returns. Offset normal to both
    # the changing tangent and the lean so the two skins are 16 mm apart.
    rows = []
    for base, tangent, _, up, height in stations(FIRST+.022, LAST-.022, 48):
        normal = up.cross(tangent).normalized()
        a, b = base+up*.047, base+up*(height-.058)
        rows.append([a-normal*.008, a+normal*.008, b+normal*.008, b-normal*.008])
    panel = sweep('Curved glass • 16 mm', rows, glass)
    for face in panel.data.polygons:
        if abs(face.normal.y) > .94:
            face.use_smooth = True
    for e in panel.data.edges:
        if e.vertices[0] % 4 == e.vertices[1] % 4:
            e.use_edge_sharp = True
    panel['arc_at_sill_m'] = length
    panel['thickness_m'] = .016
    panel['original_stations'] = [FIRST, LAST]
    panel['soffit_m'] = [min(q[4] for q in line), max(q[4] for q in line)]
    panel['design_note'] = 'Single pane study. Profile and stone sizes inferred. Tinted direct-shadow approximation.'

    rail('Threshold', metal, 'sill', (-.059, .059), (-.002, .052), .0022)
    rail('Head', metal, 'head', (-.05, .05), (-.065, .014), .0022)
    for side in (-1, 1):
        def span(a, b):
            return sorted((a*side, b*side))
        rail('Sill gasket', seal, 'sill', span(.007, .019), (.05, .062), .0012)
        rail('Sill bead', edge, 'sill', span(.019, .049), (.051, .057), .0014)
        rail('Head gasket', seal, 'head', span(.007, .019), (-.074, -.064), .001)
        rail('Soffit shadow trim', metal, 'reveal', span(.047, .118), (-.017, .006), .0018)
        rail('Soffit fillet', edge, 'reveal', span(.111, .117), (-.021, -.016), .0011)
        rail('Expansion joint', seal, 'floor', span(.059, .069), (-.001, .003), .0007)
        rail('Perimeter inlay', edge, 'floor', span(.069, .078), (-.0005, .005), .001)
        # A 5 mm applied finish over the existing deck. Keep the widening
        # interior and exterior stone band well clear of the lounge furniture.
        for i in range(3):
            start = FIRST+i*(LAST-FIRST)/3
            section = stations(start+.0024, start+(LAST-FIRST)/3-.0024, 12)
            rail('Limestone inset', tile, 'floor', span(.078, .548), (-.001, .005), .0013, section)
        rail('Outer inlay', edge, 'floor', span(.548, .554), (-.001, .004), .001)

    for base, tangent, inward, up, height in (line[0], line[-1]):
        def stile(name, material, width, d0, d1, radius):
            rows = [[base+up*h+tangent*x+inward*y for x, y in
                     ((-width/2, d0), (width/2, d0), (width/2, d1), (-width/2, d1))]
                    for h in (.051, height-.064)]
            sweep(name, rows, material, radius)
        stile('Jamb core', seal, .052, -.017, .017, .0013)
        stile('Jamb inner extrusion', metal, .043, .016, .057, .0026)
        stile('Jamb outer extrusion', metal, .041, -.044, -.016, .0023)
        stile('Snap cap', edge, .033, -.048, -.043, .0015)
        stile('Room side bead', edge, .032, .056, .061, .0015)

    for name, pt, aim, lens in (
            ('BAY_OUT', (-5.76, -4.08, 3.42), (-2.09, 1.68, 1.87), 20),
            ('BAY_IN', (-.52, 4.13, 1.54), (-2.2, 1.56, 2.92), 16.4),
            ('BAY_RAKE', (-2.11, .85, .65), (-2.95, 1.91, .095), 34)):
        camera = link(bpy.data.objects.new(name, bpy.data.cameras.new(name)))
        camera.location = pt
        camera.rotation_euler = (Vector(aim)-camera.location).to_track_quat('-Z','Y').to_euler()
        camera.data.lens = lens
        camera.data.clip_start = .025
        camera.data.clip_end = 2000.
        camera["preview_delta_ev"] = {"BAY_OUT": 0., "BAY_IN": 1.5, "BAY_RAKE": 2.}[name]
    bpy.context.view_layer.update()
    print('Panorama bay:', round(length, 4), 'm', list(panel['soffit_m']))
    return panel
