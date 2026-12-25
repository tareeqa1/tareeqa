"""Small Blender (Cycles) kit for Tareeqa's realistic 3D thumbnails.

Units: 1 Blender unit = 10 cm. Every prop is generic: no real government document,
emblem or banknote is copied. Needs `pip install bpy pillow cairosvg` (not needed by build.py).
"""
import bpy, bmesh, math, os, random, tempfile
import cairosvg

TMP = tempfile.mkdtemp()
HDRI = os.path.join(bpy.utils.resource_path("LOCAL"), "datafiles", "studiolights", "world")
FONT = "Inter, Arial, sans-serif"

def reset(seed=1):
    random.seed(seed)
    bpy.ops.wm.read_factory_settings(use_empty=True)

# ---------------------------------------------------------------- materials
def mat(name, color=(.8, .8, .8), rough=.5, metal=0, coat=0, trans=0, bump=0, bump_scale=200, spec=.5, sheen=0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links; b = n["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1); b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal; b.inputs["Coat Weight"].default_value = coat
    b.inputs["Transmission Weight"].default_value = trans; b.inputs["Specular IOR Level"].default_value = spec
    b.inputs["Sheen Weight"].default_value = sheen
    if bump:
        t = n.new("ShaderNodeTexNoise"); t.inputs["Scale"].default_value = bump_scale; t.inputs["Detail"].default_value = 6
        c = n.new("ShaderNodeTexCoord"); l.new(c.outputs["Object"], t.inputs["Vector"])
        bp = n.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = .01
        l.new(t.outputs[0], bp.inputs["Height"]); l.new(bp.outputs[0], b.inputs["Normal"])
    return m

def svg_image(svg, width):
    p = os.path.join(TMP, f"t{len(os.listdir(TMP))}.png")
    cairosvg.svg2png(bytestring=svg.encode(), write_to=p, output_width=width)
    return bpy.data.images.load(p)

def printed(name, svg, width=1600, rough=.6, emit=0, coat=0, foil=None, bump=0):
    """Material with an SVG printed on it. foil: an SVG mask whose white parts become metallic gold."""
    m = mat(name, rough=rough, coat=coat, bump=bump); n, l = m.node_tree.nodes, m.node_tree.links; b = n["Principled BSDF"]
    t = n.new("ShaderNodeTexImage"); t.image = svg_image(svg, width); t.extension = "EXTEND"
    l.new(t.outputs[0], b.inputs["Base Color"])
    if emit:
        l.new(t.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = emit
    if foil:
        f = n.new("ShaderNodeTexImage"); f.image = svg_image(foil, width); f.image.colorspace_settings.name = "Non-Color"; f.extension = "EXTEND"
        l.new(f.outputs[0], b.inputs["Metallic"])
        r = n.new("ShaderNodeMapRange"); r.inputs["To Min"].default_value = rough; r.inputs["To Max"].default_value = .28
        l.new(f.outputs[0], r.inputs["Value"]); l.new(r.outputs[0], b.inputs["Roughness"])
    return m

def wood(light=(.50, .29, .15), dark=(.20, .095, .04), scale=1.0, rough=.42):
    m = bpy.data.materials.new("wood"); m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links; b = n["Principled BSDF"]
    c = n.new("ShaderNodeTexCoord")
    def noise(sx, sy, s, det, dist=0):
        mp = n.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (sx * scale, sy * scale, 1)
        l.new(c.outputs["Object"], mp.inputs["Vector"])
        t = n.new("ShaderNodeTexNoise"); t.inputs["Scale"].default_value = s; t.inputs["Detail"].default_value = det
        t.inputs["Distortion"].default_value = dist; l.new(mp.outputs[0], t.inputs["Vector"]); return t.outputs[0]
    rings, grain, pores = noise(.10, 1.1, 1.6, 5, 1.2), noise(.25, 9, 2.2, 8, .3), noise(2.2, 40, 3, 5)
    def mix(a, bb, f):
        x = n.new("ShaderNodeMix"); x.data_type = "FLOAT"; x.inputs[0].default_value = f
        l.new(a, x.inputs[2]); l.new(bb, x.inputs[3]); return x.outputs[0]
    v = mix(mix(rings, grain, .45), pores, .22)
    r = n.new("ShaderNodeValToRGB"); e = r.color_ramp.elements
    e[0].position, e[0].color = .36, (*dark, 1); e[1].position, e[1].color = .62, (*light, 1)
    l.new(v, r.inputs[0]); l.new(r.outputs[0], b.inputs["Base Color"])
    q = n.new("ShaderNodeMapRange"); q.inputs["To Min"].default_value = rough + .14; q.inputs["To Max"].default_value = rough - .06
    l.new(v, q.inputs["Value"]); l.new(q.outputs[0], b.inputs["Roughness"])
    bp = n.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = .25; bp.inputs["Distance"].default_value = .01
    l.new(v, bp.inputs["Height"]); l.new(bp.outputs[0], b.inputs["Normal"])
    return m

# ---------------------------------------------------------------- geometry
def _obj(name, bm, material, smooth=True):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    if smooth:
        for p in me.polygons: p.use_smooth = True
    for x in (material if isinstance(material, (list, tuple)) else [material]):
        if x: me.materials.append(x)
    return o

def _place(o, loc, rot):
    o.location = loc; o.rotation_euler = [math.radians(a) for a in rot]; return o

def outline(w, h, r, seg=12, notch=0):
    pts = []
    for cx, cy, a0 in ((w/2-r, h/2-r, 0), (-w/2+r, h/2-r, 90), (-w/2+r, -h/2+r, 180), (w/2-r, -h/2+r, 270)):
        if notch and a0 == 0: pts += [(w/2, h/2-notch), (w/2-notch, h/2)]; continue
        for i in range(seg + 1):
            a = math.radians(a0 + 90 * i / seg); pts.append((cx + r*math.cos(a), cy + r*math.sin(a)))
    return pts

def slab(w, h, t, r, material, bevel=.01, loc=(0, 0, 0), rot=(0, 0, 0), notch=0, uv=None, parent=None, side=None):
    """Rounded plate lying flat, bottom at z=0. The texture is projected from above.
    uv=(cx, cy, w, h) maps the plate to a region of a larger printed sheet. side: material for the edges."""
    bm = bmesh.new(); vs = [bm.verts.new((x, y, 0)) for x, y in outline(w, h, r, notch=notch)]
    f = bm.faces.new(vs); g = bmesh.ops.extrude_face_region(bm, geom=[f])
    bmesh.ops.translate(bm, vec=(0, 0, t), verts=[v for v in g["geom"] if isinstance(v, bmesh.types.BMVert)])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if bevel:
        ed = [e for e in bm.edges if abs(e.verts[0].co.z - e.verts[1].co.z) < 1e-6]
        bmesh.ops.bevel(bm, geom=ed, offset=min(bevel, t * .45), segments=4, profile=.5, affect="EDGES")
    cx, cy, uw, uh = uv or (0, 0, w, h); lay = bm.loops.layers.uv.new()
    for f in bm.faces:
        if side and f.normal.z < .5: f.material_index = 1
        for lp in f.loops: lp[lay].uv = ((lp.vert.co.x + cx) / uw + .5, (lp.vert.co.y + cy) / uh + .5)
    o = _obj("slab", bm, [material, side] if side else material)
    for p in o.data.polygons: p.use_smooth = abs(p.normal.z) < .999
    if parent: o.parent = parent
    return _place(o, loc, rot)

def sheet(w, h, material, fn=lambda x, y: 0, n=90, loc=(0, 0, 0), rot=(0, 0, 0), thick=.0025):
    """Paper: fn(x, y) in -1..1 gives the height, so sheets can curl and fold."""
    bm = bmesh.new(); lay = bm.loops.layers.uv.new()
    g = [[bm.verts.new((w*(i/n-.5), h*(j/n-.5), fn(2*i/n-1, 2*j/n-1))) for i in range(n+1)] for j in range(n+1)]
    for j in range(n):
        for i in range(n):
            f = bm.faces.new((g[j][i], g[j][i+1], g[j+1][i+1], g[j+1][i]))
            for lp, (a, b) in zip(f.loops, ((i, j), (i+1, j), (i+1, j+1), (i, j+1))): lp[lay].uv = (a/n, b/n)
    o = _obj("sheet", bm, material); s = o.modifiers.new("s", "SOLIDIFY"); s.thickness = thick; s.offset = 1
    return _place(o, loc, rot)

def lathe(profile, material, loc=(0, 0, 0), rot=(0, 0, 0), seg=96, parent=None):
    """Solid of revolution around z from (radius, z) points."""
    bm = bmesh.new(); rows = []
    for r, z in profile:
        rows.append([bm.verts.new((r*math.cos(2*math.pi*k/seg), r*math.sin(2*math.pi*k/seg), z)) for k in range(seg)] if r > 1e-6 else [bm.verts.new((0, 0, z))])
    for a, b in zip(rows, rows[1:]):
        for k in range(seg):
            q = (k + 1) % seg
            vs = [a[k % len(a)], a[q % len(a)], b[q % len(b)], b[k % len(b)]]
            vs = list(dict.fromkeys(vs))
            if len(vs) > 2: bm.faces.new(vs)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = _obj("lathe", bm, material); m = o.modifiers.new("e", "EDGE_SPLIT"); m.split_angle = math.radians(35)
    if parent: o.parent = parent
    return _place(o, loc, rot)

def empty(loc=(0, 0, 0), rot=(0, 0, 0)):
    o = bpy.data.objects.new("e", None); bpy.context.collection.objects.link(o); return _place(o, loc, rot)

# ---------------------------------------------------------------- props
def pen(loc, rot, body=(.012, .02, .05)):
    e = empty(loc, rot); b = mat("penbody", body, .18, coat=1); s = mat("chrome", (.8, .8, .82), .16, 1)
    lathe([(0, 0), (.004, 0), (.006, .02), (.022, .13), (.036, .2), (.040, .22)], s, parent=e)
    lathe([(.040, .22), (.046, .26), (.050, .5), (.050, .82)], b, parent=e)
    lathe([(.050, .82), (.053, .823), (.053, .85), (.050, .853)], s, parent=e)
    lathe([(.050, .853), (.050, 1.34), (.046, 1.37)], b, parent=e)
    lathe([(.046, 1.37), (.030, 1.375), (.030, 1.43), (.024, 1.44), (0, 1.44)], s, parent=e)
    slab(.03, .42, .012, .012, s, .004, loc=(0, .056, 1.12), rot=(90, 0, 0), parent=e)
    return e

def coin(loc, rot, r=.12, gold=True):
    c = (.72, .50, .20) if gold else (.62, .62, .62)
    m = mat("coin", c, .3, 1, bump=.5, bump_scale=45)
    return lathe([(0, .012), (r*.55, .013), (r*.6, .018), (r*.66, .012), (r*.86, .012), (r*.9, .02), (r*.97, .02), (r, .016), (r, .004), (r*.97, 0), (0, 0)], m, loc, rot)

def mug(loc, rot=(0, 0, 0), color=(.75, .73, .69)):
    e = empty(loc, rot); m = mat("ceramic", color, .22, coat=.6)
    lathe([(0, 0), (.33, 0), (.36, .02), (.38, .08), (.40, .88), (.395, .91), (.38, .91), (.37, .88), (.35, .1), (.30, .06), (0, .06)], m, parent=e)
    lathe([(0, .74), (.366, .74)], mat("tea", (.16, .06, .02), .06), parent=e)
    bpy.ops.mesh.primitive_torus_add(major_radius=.24, minor_radius=.045, major_segments=64, minor_segments=24)
    t = bpy.context.object; t.data.materials.append(m); t.parent = e; t.location = (.44, 0, .47); t.rotation_euler = (math.pi/2, 0, 0); t.scale = (.8, 1.1, 1)
    for p in t.data.polygons: p.use_smooth = True
    return e

# ---------------------------------------------------------------- stage
def stage(hdri="interior.exr", strength=.7, turn=0, surface=None, key=(420, (1, .93, .82)), key_loc=(-6, 4.5, 5.5)):
    w = bpy.data.worlds.new("w"); bpy.context.scene.world = w; w.use_nodes = True
    n, l = w.node_tree.nodes, w.node_tree.links; bg = n["Background"]
    t = n.new("ShaderNodeTexEnvironment"); t.image = bpy.data.images.load(os.path.join(HDRI, hdri))
    mp = n.new("ShaderNodeMapping"); mp.inputs["Rotation"].default_value[2] = math.radians(turn); c = n.new("ShaderNodeTexCoord")
    l.new(c.outputs["Generated"], mp.inputs["Vector"]); l.new(mp.outputs[0], t.inputs["Vector"]); l.new(t.outputs[0], bg.inputs[0])
    bg.inputs[1].default_value = strength
    slab(16, 9, .4, .05, surface or wood(), .02, loc=(0, 1, -.4))
    ld = bpy.data.lights.new("key", "AREA"); ld.energy, ld.color = key; ld.size = 1.5
    o = bpy.data.objects.new("key", ld); bpy.context.collection.objects.link(o); o.location = key_loc; aim(o, (0, 0, 0))

def aim(o, target):
    from mathutils import Vector
    o.rotation_euler = (Vector(target) - o.location).to_track_quat("-Z", "Y").to_euler()

def shoot(out, cam, target, lens=60, fstop=2.8, focus=None, w=1280, h=720, samples=48, exposure=.3):
    from mathutils import Vector
    s = bpy.context.scene; cd = bpy.data.cameras.new("c"); o = bpy.data.objects.new("c", cd); bpy.context.collection.objects.link(o)
    o.location = cam; aim(o, target); cd.lens = lens; cd.dof.use_dof = True
    cd.dof.aperture_fstop = fstop / 10  # scene units are 10 cm, so scale the aperture to match
    cd.dof.focus_distance = (Vector(focus or target) - o.location).length
    cd.dof.aperture_blades = 9; s.camera = o
    s.render.engine = "CYCLES"; s.cycles.device = "CPU"; s.cycles.samples = samples; s.cycles.use_adaptive_sampling = True
    s.cycles.adaptive_threshold = .04; s.cycles.use_denoising = True; s.cycles.denoiser = "OPENIMAGEDENOISE"
    s.cycles.sample_clamp_indirect = 6; s.cycles.max_bounces = 8
    s.render.resolution_x, s.render.resolution_y = w, h; s.view_settings.view_transform = "AgX"
    s.view_settings.look = "AgX - Medium High Contrast"; s.view_settings.exposure = exposure
    s.render.image_settings.file_format = "JPEG"; s.render.image_settings.quality = 92; s.render.filepath = os.path.abspath(out)
    bpy.ops.render.render(write_still=True)
