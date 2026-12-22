import bpy, math

FPS = 12
sc = bpy.context.scene
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)

def F(t): return int(t * FPS) + 1

def mat(c):
    m = bpy.data.materials.new("c")
    m.diffuse_color = (*c, 1)
    return m

GOLD=(1,0.65,0.1); WHITE=(0.9,0.9,0.85); GREEN=(0.02,0.3,0.12)
BROWN=(0.2,0.08,0.02); BLUE=(0.15,0.5,0.8); BLACK=(0.01,0.01,0.01)
RED=(0.35,0.02,0.01); SAND=(0.45,0.28,0.1)

def poly(pts, col, x, y, z, s=0, e=120):
    me = bpy.data.meshes.new("m")
    me.from_pydata([(a, b, 0) for a, b in pts], [], [list(range(len(pts)))])
    me.materials.append(mat(col))
    o = bpy.data.objects.new("o", me)
    sc.collection.objects.link(o)
    o.location = (x, y, z)
    for t, hide in ((0, s > 0), (s, False), (e, e < 120)):
        o.hide_render = o.hide_viewport = hide
        o.keyframe_insert("hide_render", frame=F(t))
        o.keyframe_insert("hide_viewport", frame=F(t))
    return o

def rect(x, y, w, h, c, z=0, s=0, e=120):
    w, h = w/2, h/2
    return poly([(-w,-h),(w,-h),(w,h),(-w,h)], c, x, y, z, s, e)

def circle(x, y, r, c, z=0, s=0, e=120, half=False):
    n = 32
    end = math.pi if half else 2*math.pi
    pts = [(r*math.cos(end*i/n), r*math.sin(end*i/n)) for i in range(n+(1 if half else 0))]
    return poly(pts, c, x, y, z, s, e)

def key(o, path, t, v):
    setattr(o, path, v)
    o.keyframe_insert(path, frame=F(t))

# Quran on a stand
for side in (-1, 1):
    poly([(0,-0.3),(side*2.2,0),(side*2.2,0.9),(0,0.6)], GREEN, 0, -3.6, 2)
    poly([(0,-0.15),(side*2,0.12),(side*2,0.8),(0,0.55)], WHITE, 0, -3.55, 3)
rect(0, -4.1, 0.4, 0.8, BROWN, 1)

# Verse panel rising from the book (put Arabic text here in editor)
def verse(s, e):
    for w, h, c, z in ((12, 2.2, GOLD, 4), (11.7, 1.9, WHITE, 5)):
        o = rect(0, -3, w, h, c, z, s, e)
        key(o, "location", s, (0, -3, z)); key(o, "scale", s, (0.05, 0.05, 1))
        key(o, "location", s+4, (0, 2.8, z)); key(o, "scale", s+4, (1, 1, 1))

verse(2, 25); verse(27, 50); verse(55, 85)

# Scene 1 (0-25s): green dome with light
rect(0, -1.3, 4, 1.6, SAND, 0, 0, 25)
circle(0, -0.5, 1.4, GREEN, 1, 0, 25, True)
rect(0, 1.1, 0.12, 0.5, GOLD, 1, 0, 25)
glow = circle(0, -0.5, 2.6, (0.5,0.4,0.12), -2, 0, 25, True)
for t in range(0, 26, 5):
    key(glow, "scale", t, (1,1,1) if t % 10 == 0 else (1.3,1.3,1))

# Scene 2 (25-50s): istighfar, drops of light rising
for i in range(24):
    x = -7 + i*0.6
    if abs(x) < 2.5: continue
    d = circle(x, -4, 0.15, GOLD, 1, 25, 50)
    for k in range(3):
        t = 25 + k*8 + (i % 5)
        key(d, "location", t, (x, -4, 1))
        key(d, "location", t+7, (x, 1, 1))
for i in range(20):
    a = 2*math.pi*i/20
    circle(1.3*math.cos(a), -0.8+1.3*math.sin(a), 0.18, BLUE, 1, 30, 50)

# Scene 3 (50-85s): village, the believers are led away
for x in (-6.5, -4.8, -3.2):
    rect(x, -1.5, 1.3, 1.3, SAND, 1, 50, 85)
    poly([(-0.8,0),(0.8,0),(0,0.8)], BROWN, x, -0.85, 1, 50, 85)
for i in range(4):
    p = circle(-3.5, -2.5, 0.25 - i*0.03, WHITE, 2, 55, 85)
    key(p, "location", 62+i, (-3.5, -2.5, 2))
    key(p, "location", 76+i, (7-i*0.6, -1, 2))
circle(-4.8, -2.1, 3, RED, -1, 78, 85, True)

# Scene 4 (85-115s): mosque, cradle, cattle (weak hadith)
rect(0, -0.6, 3.5, 2, WHITE, 0, 85, 115)
circle(0, 0.4, 1.1, GREEN, 1, 85, 115, True)
rect(0, -1.1, 0.8, 1, BROWN, 1, 85, 115)
for x in (-2.3, 2.3):
    rect(x, 0, 0.4, 3.2, WHITE, 0, 85, 115)
    circle(x, 1.6, 0.35, GREEN, 1, 85, 115, True)
c = circle(-5, -0.5, 1, BROWN, 1, 92, 115, True)
c.scale.y = -1
circle(-5, -0.4, 0.4, WHITE, 2, 92, 115)
for t in range(92, 116, 2):
    key(c, "rotation_euler", t, (0, 0, 0.2 if t % 4 == 0 else -0.2))
for x, y in ((4.3, -0.6), (6.2, -1.3)):
    for dx in (-0.35, 0, 0.35):
        circle(x+dx, y, 0.5, WHITE, 1, 100, 115)
    circle(x-0.9, y+0.2, 0.3, BLACK, 2, 100, 115)
    for dx in (-0.3, 0.3):
        rect(x+dx, y-0.65, 0.12, 0.5, BLACK, 0, 100, 115)

# End (115-120s)
circle(0, 0, 2.2, GOLD, 1, 115)
circle(0.8, 0.4, 1.9, (0.01,0.03,0.1), 2, 115)

# Camera and render
cam = bpy.data.cameras.new("cam")
cam.type = 'ORTHO'
cam.ortho_scale = 16
co = bpy.data.objects.new("cam", cam)
sc.collection.objects.link(co)
co.location = (0, 0, 20)
sc.camera = co
sc.world = bpy.data.worlds.new("w")
sc.world.color = (0.01, 0.03, 0.1)
sc.render.engine = 'BLENDER_WORKBENCH'
sc.display.shading.light = 'FLAT'
sc.display.shading.color_type = 'MATERIAL'
sc.view_settings.view_transform = 'Standard'
sc.render.resolution_x, sc.render.resolution_y = 1280, 720
sc.render.fps = FPS
sc.frame_start, sc.frame_end = 1, 120*FPS
im = sc.render.image_settings
if hasattr(im, "media_type"): im.media_type = 'VIDEO'
im.file_format = 'FFMPEG'
sc.render.ffmpeg.format = 'MPEG4'
sc.render.ffmpeg.codec = 'H264'
sc.frame_set(1)
print("Done")
