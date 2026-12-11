# Сборка учебной модели «Прозрачный человек на стуле» из BodyParts3D (© DBCLS, CC BY-SA 2.1 JP).
# Запуск: blender -b --factory-startup --python build.py -- <out.glb> [preview]
import bpy, bmesh, numpy as np, os, re, sys, math
from mathutils import Vector
ROOT = r"C:\Users\Sergiy Logos\Documents\Мастерская\3D-модель дыхания"
SRC = os.path.join(ROOT, "bodyparts3d_src", "obj", "partof_BP3D_4.0_obj_99")
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0] if argv else os.path.join(ROOT, "сборка", "body_sit.glb")
PREVIEW = "preview" in argv

for o in list(bpy.data.objects): bpy.data.objects.remove(o)
rows = [l.rstrip("\n").split("|") for l in open(os.path.join(ROOT, "bodyparts3d_src", "index.txt"), encoding="utf-8")]
EXC = re.compile(r"(artery|vein|nerve|muscle|ligament|tributary|branch|lobule|plate|tendon|capsule|membrane|sulcus|gyrus|cavity|sinus|marrow|tract|levator|pectoralis|valve|papillary)", re.I)
G = [
    ("skin", r"^Skin$"),
    ("brain", r"^(White matter of (left|right) cerebral hemisphere|Cerebellum|Pons|Medulla oblongata|Midbrain)$"),
    ("skull", r"(Frontal bone|parietal bone|Occipital bone|temporal bone|Sphenoid bone|Ethmoid|maxilla|Mandible|zygomatic bone|nasal bone|lacrimal bone|Vomer|palatine bone|inferior nasal concha|Hyoid bone)"),
    ("spine", r"(vertebra$|^Atlas|^Axis|Intervertebral disk|^Sacrum$|^Coccyx)"),
    ("ribs", r"(\brib$|^Body of sternum$|^Manubrium$|^Xiphoid process$)"),
    ("cartilage", r"costal cartilage"),
    ("girdle", r"(clavicle|scapula)$"),
    ("arms", r"(humerus|radius|ulna|metacarpal bone|phalanx of (left|right) (thumb|index finger|middle finger|ring finger|little finger)|scaphoid|lunate|triquetral|pisiform|trapezium|trapezoid|capitate|hamate)$"),
    ("pelvis", r"hip bone$"),
    ("thigh", r"(femur|patella)$"),
    ("shin", r"(tibia|fibula|talus|calcaneus|navicular bone of (left|right) foot|cuboid bone|cuneiform bone|metatarsal bone|phalanx of (left|right) (big|second|third|fourth|little) toe)$"),
    ("trachea", r"^(Trachea|(Left|Right) main bronchus)$"),
    ("bronchiL", r"^(Left .*bronchial tree|Inferior lingular bronchial tree|Superior lingular bronchial tree)$"),
    ("bronchiR", r"^(Right .*bronchial tree|Lateral segmental bronchial tree|Medial segmental bronchial tree)$"),
    ("diaphragm", r"^Diaphragm$"),
]
pick = {g: [] for g, _ in G}
for f, n, *_ in rows:
    if EXC.search(n): continue
    for g, rx in G:
        if re.search(rx, n, re.I): pick[g].append(f); break
print({g: len(v) for g, v in pick.items()})

def imp(f):
    bpy.ops.wm.obj_import(filepath=os.path.join(SRC, f), forward_axis='Y', up_axis='Z')
    return list(bpy.context.selected_objects)
def join(objs, name):
    objs = [o for o in objs if o.type == 'MESH']
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    if len(objs) > 1: bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active; o.name = name; o.data.name = name
    o.scale = (0.001, 0.001, 0.001); bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return o
OB = {}
for g, _ in G:
    if not pick[g]: continue
    objs = []
    for f in pick[g]: objs += imp(f)
    OB[g] = join(objs, g)
def V(o):
    a = np.zeros(len(o.data.vertices) * 3); o.data.vertices.foreach_get("co", a); return a.reshape(-1, 3)
def setV(o, a): o.data.vertices.foreach_set("co", a.reshape(-1)); o.data.update()

# лёгкие: оболочка бронхиального дерева, сглаженная и расширенная до плевры
def lung(src, name, side):
    bpy.ops.object.select_all(action='DESELECT')
    me = src.data.copy(); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    bpy.context.view_layer.objects.active = o; o.select_set(True)
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.convex_hull(bm, input=bm.verts[:])
    for f in [f for f in bm.faces if not f.is_valid]: pass
    bm.to_mesh(me); bm.free()
    a = V(o); c = a.mean(0); a = c + (a - c) * np.array([1.18, 1.16, 1.12]); setV(o, a)
    m = o.modifiers.new("r", 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = 0.006
    s = o.modifiers.new("s", 'SMOOTH'); s.factor = 0.8; s.iterations = 12
    bpy.ops.object.modifier_apply(modifier="r"); bpy.ops.object.modifier_apply(modifier="s")
    return o
OB["lungL"] = lung(OB["bronchiL"], "lungL", 1); OB["lungR"] = lung(OB["bronchiR"], "lungR", -1)
# бронхи — к трахее
bpy.ops.object.select_all(action='DESELECT')
for k in ("trachea", "bronchiL", "bronchiR"): OB[k].select_set(True)
bpy.context.view_layer.objects.active = OB["trachea"]; bpy.ops.object.join(); OB["trachea"].name = "trachea"
del OB["bronchiL"], OB["bronchiR"]

# суставы
fe = V(OB["thigh"]); ti = V(OB["shin"])
top = fe[fe[:, 2] > fe[:, 2].max() - 0.045]; head = top[np.abs(top[:, 0]) < np.percentile(np.abs(top[:, 0]), 45)]
H = np.array([0, head[:, 1].mean(), head[:, 2].mean() - 0.012])
kt = ti[(ti[:, 2] > 0.33) & (ti[:, 2] < 0.39)]; kf = fe[fe[:, 2] < fe[:, 2].min() + 0.03]
K = np.array([0, (kt[:, 1].mean() + kf[:, 1].mean()) / 2, (ti[ti[:, 2] < 0.4][:, 2].max() + fe[:, 2].min()) / 2])
print("H", H.round(3), "K", K.round(3))
HIP, KNEE = math.radians(-88), math.radians(86)
def rotx(p, c, ang):
    ca, sa = np.cos(ang), np.sin(ang); d = p - c
    return np.stack([d[:, 0], d[:, 1] * ca - d[:, 2] * sa, d[:, 1] * sa + d[:, 2] * ca], 1) + c
def ss(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1); return t * t * (3 - 2 * t)
def pose(a, wh, wk):
    out = a.copy()
    # колено (в исходной позе), затем бедро — угол смешивается весом
    ck, sk = np.cos(KNEE * wk), np.sin(KNEE * wk); d = out - K
    out = np.stack([d[:, 0], d[:, 1] * ck - d[:, 2] * sk, d[:, 1] * sk + d[:, 2] * ck], 1) + K
    ch, sh = np.cos(HIP * wh), np.sin(HIP * wh); d = out - H
    out = np.stack([d[:, 0], d[:, 1] * ch - d[:, 2] * sh, d[:, 1] * sh + d[:, 2] * ch], 1) + H
    return out
# кожа: вес по высоте; руки (|x|>0.19) не сгибаются
sk = V(OB["skin"]); arm = np.abs(sk[:, 0]) > 0.19
wh = ss(H[2] + 0.06, H[2] - 0.07, sk[:, 2]) * (~arm); wk = ss(K[2] + 0.045, K[2] - 0.045, sk[:, 2]) * (~arm)
setV(OB["skin"], pose(sk, wh, wk))
for g, a, b in (("thigh", 1, 0), ("shin", 1, 1)):
    x = V(OB[g]); setV(OB[g], pose(x, np.full(len(x), a), np.full(len(x), b)))
# на пол
zmin = V(OB["shin"])[:, 2].min()
for o in OB.values(): x = V(o); x[:, 2] -= zmin; setV(o, x)
H[2] -= zmin; K[2] -= zmin

# стул: сиденье под бёдрами, спинка за спиной
sk = V(OB["skin"]); under = sk[(np.abs(sk[:, 0]) < 0.17) & (sk[:, 1] < H[1] - 0.08) & (sk[:, 1] > H[1] - 0.32)]
seat = under[:, 2].min() - 0.002
back = sk[(np.abs(sk[:, 0]) < 0.12) & (sk[:, 2] > seat + 0.15) & (sk[:, 2] < seat + 0.45)][:, 1].max() + 0.012
print("seat", round(seat, 3), "back", round(back, 3))
parts = []
def box(cx, cy, cz, sx, sy, sz):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(cx, cy, cz)); o = bpy.context.active_object; o.scale = (sx, sy, sz)
    bpy.ops.object.transform_apply(scale=True); bev = o.modifiers.new("b", 'BEVEL'); bev.width = min(sx, sy, sz) * 0.25; bev.segments = 2; parts.append(o)
W, D, T = 0.46, 0.44, 0.03; y0 = back - 0.02; yc = y0 - D / 2
box(0, yc, seat - T / 2, W, D, T)
for sx in (-1, 1):
    for sy in (y0 - 0.03, y0 - D + 0.03): box(sx * (W / 2 - 0.03), sy, (seat - T) / 2, 0.036, 0.036, seat - T)
    box(sx * (W / 2 - 0.03), y0 + 0.005, seat + 0.42, 0.036, 0.036, 0.84)
for z in (seat + 0.62, seat + 0.78): box(0, y0 + 0.005, z, W - 0.06, 0.03, 0.07 if z > seat + 0.7 else 0.05)
box(0, y0 - D / 2, 0.18, W - 0.06, 0.02, 0.02)
bpy.ops.object.select_all(action='DESELECT')
for o in parts: o.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
for o in parts: bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier="b")
bpy.context.view_layer.objects.active = parts[0]; bpy.ops.object.join(); OB["chair"] = bpy.context.active_object; OB["chair"].name = "chair"

# упрощение для телефона
TARGET = {"skin": 26000, "skull": 9000, "spine": 12000, "ribs": 9000, "cartilage": 2500, "girdle": 3000, "arms": 7000, "pelvis": 4000, "thigh": 2500, "shin": 6000, "brain": 7000, "trachea": 5000, "diaphragm": 4000, "lungL": 4000, "lungR": 4000}
for g, t in TARGET.items():
    o = OB[g]; n = len(o.data.polygons)
    if n > t:
        bpy.context.view_layer.objects.active = o; m = o.modifiers.new("d", 'DECIMATE'); m.ratio = t / n; bpy.ops.object.modifier_apply(modifier="d")
    for p in o.data.polygons: p.use_smooth = True
    print(g, n, "->", len(o.data.polygons))
mats = {}
def mat(name, rgb, alpha=1.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*rgb, 1); b.inputs["Alpha"].default_value = alpha; return m
MC = {"skin": ("skin", (0.5, 0.9, 0.75), 0.15), "chair": ("chair", (0.55, 0.36, 0.18), 1), "lungL": ("lung", (0.94, 0.5, 0.45), 0.7), "lungR": ("lung", (0.94, 0.5, 0.45), 0.7),
      "diaphragm": ("diaphragm", (0.95, 0.68, 0.35), 0.8), "trachea": ("trachea", (0.65, 0.9, 0.95), 0.8), "brain": ("brain", (0.95, 0.8, 0.85), 0.8), "cartilage": ("cartilage", (0.8, 0.92, 0.88), 0.8)}
for g, o in OB.items():
    nm, rgb, al = MC.get(g, ("bone", (0.95, 0.91, 0.82), 1))
    if nm not in mats: mats[nm] = mat(nm, rgb, al)
    o.data.materials.clear(); o.data.materials.append(mats[nm])
for o in OB.values():
    bpy.context.view_layer.objects.active = o; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True)
    bpy.ops.object.origin_set(type='ORIGIN_GEOMETRY', center='BOUNDS')
bpy.ops.object.select_all(action='DESELECT')
for o in OB.values(): o.select_set(True)
bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', use_selection=True, export_apply=True, export_yup=True,
                          export_draco_mesh_compression_enable=True, export_draco_mesh_compression_level=7, export_draco_position_quantization=13, export_draco_normal_quantization=8)
print("OUT", OUT, os.path.getsize(OUT))
if PREVIEW:
    sc = bpy.context.scene; sc.render.engine = 'BLENDER_WORKBENCH'; sc.display.shading.show_xray = True; sc.display.shading.xray_alpha = 0.6
    sc.render.resolution_x, sc.render.resolution_y = 700, 1000
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); bpy.context.collection.objects.link(cam); sc.camera = cam
    for nm, loc in (("front", (0, -3.2, 0.75)), ("side", (3.2, -0.2, 0.75)), ("q", (2.2, -2.3, 0.85))):
        cam.location = loc; d = Vector((0, -0.15, 0.68)) - Vector(loc); cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = 50
        sc.render.filepath = os.path.join(ROOT, "сборка", "prev_" + nm + ".png"); bpy.ops.render.render(write_still=True)
