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
    ("upperL", r"^Left humerus$"), ("upperR", r"^Right humerus$"),
    ("foreL", r"^Left (radius|ulna)$"), ("foreR", r"^Right (radius|ulna)$"),
    ("handL", r"(^Left (scaphoid|lunate|triquetral|pisiform|trapezium|trapezoid|capitate|hamate)$|^Left (first|second|third|fourth|fifth) metacarpal bone$|phalanx of left (thumb|index finger|middle finger|ring finger|little finger)$)"),
    ("handR", r"(^Right (scaphoid|lunate|triquetral|pisiform|trapezium|trapezoid|capitate|hamate)$|^Right (first|second|third|fourth|fifth) metacarpal bone$|phalanx of right (thumb|index finger|middle finger|ring finger|little finger)$)"),
    ("pelvis", r"hip bone$"),
    ("thighL", r"^Left (femur|patella)$"), ("thighR", r"^Right (femur|patella)$"),
    ("shinL", r"(^Left (tibia|fibula|talus|calcaneus|cuboid bone|medial cuneiform bone|intermediate cuneiform bone|lateral cuneiform bone)$|^Left (first|second|third|fourth|fifth) metatarsal bone$|^Navicular bone of left foot$|phalanx of left (big|second|third|fourth|little) toe$)"),
    ("shinR", r"(^Right (tibia|fibula|talus|calcaneus|cuboid bone|medial cuneiform bone|intermediate cuneiform bone|lateral cuneiform bone)$|^Right (first|second|third|fourth|fifth) metatarsal bone$|^Navicular bone of right foot$|phalanx of right (big|second|third|fourth|little) toe$)"),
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
for k in ("bronchiL", "bronchiR"): OB[k].select_set(True)
bpy.context.view_layer.objects.active = OB["bronchiL"]; bpy.ops.object.join(); OB["bronchi"] = bpy.context.active_object; OB["bronchi"].name = "bronchi"; OB["bronchi"].data.name = "bronchi"
del OB["bronchiL"], OB["bronchiR"]

# суставы и риг: кожа привязывается к костям автоматически (bone heat), поза — поворотом костей
from mathutils import Matrix
def ctr(a): return Vector(a.mean(0))
J = {}
for sd, sg in (("L", 1), ("R", -1)):
    fe = V(OB["thigh" + sd]); ti = V(OB["shin" + sd]); hu = V(OB["upper" + sd]); fo = V(OB["fore" + sd]); ha = V(OB["hand" + sd])
    top = fe[fe[:, 2] > fe[:, 2].max() - 0.045]; head = top[np.abs(top[:, 0]) < np.percentile(np.abs(top[:, 0]), 45)]
    J["H" + sd] = ctr(head) + Vector((0, 0, -0.012))
    J["K" + sd] = Vector(((fe[fe[:, 2] < fe[:, 2].min() + 0.03].mean(0) + ti[(ti[:, 2] > 0.33) & (ti[:, 2] < 0.39)].mean(0)) / 2))
    J["A" + sd] = ctr(ti[(ti[:, 2] < 0.1) & (ti[:, 2] > 0.04)])
    J["T" + sd] = ctr(ti[ti[:, 2] < 0.03]) + Vector((0, -0.12, 0))
    J["S" + sd] = ctr(hu[hu[:, 2] > hu[:, 2].max() - 0.03])
    J["E" + sd] = ctr(hu[hu[:, 2] < hu[:, 2].min() + 0.025])
    J["W" + sd] = ctr(fo[fo[:, 2] < fo[:, 2].min() + 0.02])
    J["F" + sd] = ctr(ha[ha[:, 2] < ha[:, 2].min() + 0.02])
print({k: tuple(round(x, 3) for x in v) for k, v in J.items()})
# скелет-риг
arm_d = bpy.data.armatures.new("rig"); RIG = bpy.data.objects.new("rig", arm_d); bpy.context.collection.objects.link(RIG)
bpy.context.view_layer.objects.active = RIG; bpy.ops.object.select_all(action='DESELECT'); RIG.select_set(True)
bpy.ops.object.mode_set(mode='EDIT'); eb = arm_d.edit_bones
def bone(n, h, t, par=None, conn=False):
    b = eb.new(n); b.head = h; b.tail = t
    if par: b.parent = eb[par]; b.use_connect = conn
    return b
pel = (J["HL"] + J["HR"]) / 2
bone("torso", pel + Vector((0, 0.02, 0.02)), Vector((0, pel.y + 0.02, 1.45)))
bone("head", Vector((0, pel.y + 0.02, 1.45)), Vector((0, pel.y, 1.7)), "torso", True)
for sd in "LR":
    bone("thigh" + sd, J["H" + sd], J["K" + sd], "torso")
    bone("shin" + sd, J["K" + sd], J["A" + sd], "thigh" + sd, True)
    bone("foot" + sd, J["A" + sd], J["T" + sd], "shin" + sd, True)
    bone("upper" + sd, J["S" + sd], J["E" + sd], "torso")
    bone("fore" + sd, J["E" + sd], J["W" + sd], "upper" + sd, True)
    bone("hand" + sd, J["W" + sd], J["F" + sd], "fore" + sd, True)
RAD = {"torso": (0.14, 0.12, 0.06), "head": (0.07, 0.09, 0.05), "thigh": (0.095, 0.06, 0.045), "shin": (0.055, 0.04, 0.035), "foot": (0.04, 0.025, 0.03), "upper": (0.055, 0.042, 0.035), "fore": (0.042, 0.032, 0.03), "hand": (0.03, 0.022, 0.025)}
for b in eb:
    k = b.name.rstrip("LR") if b.name not in ("torso", "head") else b.name
    hr, tr, ed = RAD[k]; b.head_radius = hr; b.tail_radius = tr; b.envelope_distance = ed
bpy.ops.object.mode_set(mode='OBJECT')
# кожа: сначала упростить (bone heat на плотной сетке медленный), затем авто-веса
sk = OB["skin"]; n0 = len(sk.data.polygons)
bpy.context.view_layer.objects.active = sk
m = sk.modifiers.new("vr", 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = 0.004; m.adaptivity = 0; bpy.ops.object.modifier_apply(modifier="vr")
m = sk.modifiers.new("d", 'DECIMATE'); m.ratio = 60000 / len(sk.data.polygons); bpy.ops.object.modifier_apply(modifier="d")
print("closed skin", len(sk.data.polygons))
bpy.ops.object.select_all(action='DESELECT'); sk.select_set(True); RIG.select_set(True); bpy.context.view_layer.objects.active = RIG
bpy.ops.object.parent_set(type='ARMATURE_AUTO')
bpy.ops.object.select_all(action='DESELECT'); sk.select_set(True); bpy.context.view_layer.objects.active = sk
try:
    bpy.ops.object.mode_set(mode='WEIGHT_PAINT'); bpy.ops.object.vertex_group_normalize_all(lock_active=False)
    bpy.ops.object.vertex_group_smooth(group_select_mode='ALL', factor=0.5, repeat=8); bpy.ops.object.vertex_group_normalize_all(lock_active=False)
    bpy.ops.object.mode_set(mode='OBJECT'); print("weights smoothed")
except Exception as e:
    print("smooth fail", e); bpy.ops.object.mode_set(mode='OBJECT')
print("skin groups", [g.name for g in sk.vertex_groups], "verts", len(sk.data.vertices))
print("unweighted", sum(1 for v in sk.data.vertices if sum(g.weight for g in v.groups) < 1e-3))
# вершины кожи без весов (bone heat не нашёл решения) — к ближайшей кости
import mathutils
segs = [(b.name, b.head_local.copy(), b.tail_local.copy()) for b in arm_d.bones]
vgi = {g.name: g.index for g in sk.vertex_groups}
for v in sk.data.vertices:
    if sum(g.weight for g in v.groups) < 1e-3:
        best = min(segs, key=lambda s: (mathutils.geometry.intersect_point_line(v.co, s[1], s[2])[0] - v.co).length if 0 <= mathutils.geometry.intersect_point_line(v.co, s[1], s[2])[1] <= 1 else min((v.co - s[1]).length, (v.co - s[2]).length))
        sk.vertex_groups[best[0]].add([v.index], 1.0, 'REPLACE')
# кожа туловища — только к туловищу: веса рук гасятся внутри плечевого пояса, веса бёдер — выше паха
def sstep(a, b, x): t = min(1.0, max(0.0, (x - a) / (b - a))); return t * t * (3 - 2 * t)
gi = {g.name: g.index for g in sk.vertex_groups}; tor = sk.vertex_groups["torso"]
ARM = {"L": ["upperL", "foreL", "handL"], "R": ["upperR", "foreR", "handR"]}; LEG = {"L": ["thighL", "shinL", "footL"], "R": ["thighR", "shinR", "footR"]}
moved = 0
LOCK = False
for v in (sk.data.vertices if LOCK else []):
    co = v.co; gw = {sk.vertex_groups[g.group].name: g.weight for g in v.groups}
    if not gw: continue
    take = 0.0
    for sd, names in ARM.items():
        sg_ = 1 if sd == "L" else -1; f = 1.0
        if co.x * sg_ < 0.0: f = 0.0
        elif co.z < J["S" + sd].z - 0.05 and co.z > J["W" + sd].z - 0.1:
            t_ = min(1.0, max(0.0, (J["S" + sd].z - co.z) / max(1e-6, J["S" + sd].z - J["W" + sd].z)))
            bx = abs(J["S" + sd].x + (J["W" + sd].x - J["S" + sd].x) * t_)
            if v.normal.x * sg_ > 0.25 and abs(co.x) < bx - 0.012: f = 0.0
            elif v.normal.x * sg_ > 0.05 and abs(co.x) < bx - 0.03: f = 0.0
        for n in names:
            if n in gw and f < 1.0: d = gw[n] * (1 - f); take += d; gw[n] -= d
    for sd, names in LEG.items():
        f = 1.0
        for n in names:
            if n in gw and f < 1.0: d = gw[n] * (1 - f); take += d; gw[n] -= d
    if take > 1e-4:
        moved += 1
        for n, w in gw.items(): sk.vertex_groups[n].add([v.index], w, 'REPLACE')
        tor.add([v.index], gw.get("torso", 0.0) + take, 'REPLACE')
print("torso-locked verts", moved)
cs = sk.modifiers.new("cs", 'CORRECTIVE_SMOOTH'); cs.factor = 1.0; cs.iterations = 14; cs.scale = 1.0; cs.smooth_type = 'LENGTH_WEIGHTED'; cs.rest_source = 'ORCO'
print("skin modifiers", [m.type for m in sk.modifiers])
# кости скелета — жёстко к своим костям рига
RIGID = {"thighL": "thighL", "thighR": "thighR", "shinL": "shinL", "shinR": "shinR", "upperL": "upperL", "upperR": "upperR", "foreL": "foreL", "foreR": "foreR", "handL": "handL", "handR": "handR"}
for g, bn in RIGID.items():
    o = OB[g]; vg = o.vertex_groups.new(name=bn); vg.add(list(range(len(o.data.vertices))), 1.0, 'REPLACE')
    md = o.modifiers.new("arm", 'ARMATURE'); md.object = RIG
# поза: абсолютная ориентация каждой кости (направление + поворот вокруг оси)
from mathutils import Quaternion
bpy.context.view_layer.objects.active = RIG; bpy.ops.object.mode_set(mode='POSE')
POS = {}
def place(name, head, d, twist=0.0, ref=None):
    b = arm_d.bones[name]; pb = RIG.pose.bones[name]; rd = (b.tail_local - b.head_local).normalized(); d = Vector(d).normalized()
    q = rd.rotation_difference(d)
    if ref is not None:   # ref = (вектор в покое, желаемое направление) — докрутить вокруг оси кости
        n1 = q @ Vector(ref[0]); want = Vector(ref[1]); want = (want - d * want.dot(d)).normalized(); n1 = (n1 - d * n1.dot(d)).normalized()
        ang = n1.angle(want); ang = ang if n1.cross(want).dot(d) > 0 else -ang; q = Quaternion(d, ang * twist) @ q
    pb.matrix = Matrix.Translation(head) @ q.to_matrix().to_4x4() @ Matrix.Translation(-b.head_local) @ b.matrix_local
    bpy.context.view_layer.update(); POS[name] = (head.copy(), head + d * b.length)
    return head + d * b.length
def ik(S, W, L1, L2, pole):
    D = W - S; dd = min(D.length, L1 + L2 - 1e-4); u = D.normalized()
    a = (L1 * L1 + dd * dd - L2 * L2) / (2 * L1 * dd); a = max(-1, min(1, a)); h = L1 * math.sqrt(1 - a * a)
    p = (Vector(pole) - u * Vector(pole).dot(u)).normalized()
    return S + u * (L1 * a) + p * h
for sd, sg in (("L", 1), ("R", -1)):
    Hh = J["H" + sd]
    K2 = place("thigh" + sd, Hh, (sg * 0.03, -1, -0.04))
    A2 = place("shin" + sd, K2, (0, -0.1, -1))
    place("foot" + sd, A2, (sg * 0.05, -1, -0.25))
    L1 = arm_d.bones["upper" + sd].length; L2 = arm_d.bones["fore" + sd].length
    Wt = Vector((sg * 0.135, K2.y + 0.15, K2.z + 0.095))
    E2 = ik(J["S" + sd], Wt, L1, L2, (sg * 0.55, 1, 0))
    place("upper" + sd, J["S" + sd], E2 - J["S" + sd])
    W2 = place("fore" + sd, E2, Wt - E2, 0.5, ((0, -1, 0), (0, 0, -1)))
    place("hand" + sd, W2, (sg * -0.08, -1, -0.42), 1.0, ((0, -1, 0), (0, 0, -1)))
    print("pose", sd, "knee", tuple(round(x, 3) for x in K2), "wrist", tuple(round(x, 3) for x in W2), "elbow", tuple(round(x, 3) for x in E2))
bpy.ops.object.mode_set(mode='OBJECT')
# применить позу: взять вычисленную сетку
dg = bpy.context.evaluated_depsgraph_get()
SK_REST = V(OB["skin"]).copy()
for g in ["skin"] + list(RIGID):
    o = OB[g]; ev = o.evaluated_get(dg); me = bpy.data.meshes.new_from_object(ev); old = o.data
    o.modifiers.clear(); o.parent = None; o.matrix_world = Matrix.Identity(4); o.data = me; o.vertex_groups.clear(); me.name = g
bpy.data.objects.remove(RIG)
# убрать растянутые позой перепонки (площадь грани выросла в разы)
def face_areas(o, co):
    f = np.array([list(p.vertices) for p in o.data.polygons if len(p.vertices) == 3]); idx = [i for i, p in enumerate(o.data.polygons) if len(p.vertices) == 3]
    a, b, c = co[f[:, 0]], co[f[:, 1]], co[f[:, 2]]; return np.array(idx), 0.5 * np.linalg.norm(np.cross(b - a, c - a), axis=1)
sk_ = OB["skin"]; bpy.context.view_layer.objects.active = sk_; bpy.ops.object.select_all(action='DESELECT'); sk_.select_set(True)
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.quads_convert_to_tris(); bpy.ops.object.mode_set(mode='OBJECT')
print("skin verts after tris", len(sk_.data.vertices), "rest", len(SK_REST))
if len(sk_.data.vertices) == len(SK_REST):
    i0, a0 = face_areas(sk_, SK_REST); i1, a1 = face_areas(sk_, V(sk_)); r = a1 / np.maximum(a0, 1e-12)
    bad = set(i0[(r > 3.0) | (r < 0.15)].tolist()); print("stretched faces removed", len(bad), "of", len(i0))
    for p in sk_.data.polygons: p.select = p.index in bad
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_mode(type='FACE'); bpy.ops.mesh.delete(type='FACE'); bpy.ops.object.mode_set(mode='OBJECT')
def merge(names, new):
    bpy.ops.object.select_all(action='DESELECT')
    for n in names: OB[n].select_set(True)
    bpy.context.view_layer.objects.active = OB[names[0]]; bpy.ops.object.join(); o = bpy.context.active_object; o.name = new; o.data.name = new
    for n in names: OB.pop(n, None)
    OB[new] = o
merge(["upperL", "upperR", "foreL", "foreR", "handL", "handR"], "arms"); merge(["thighL", "thighR"], "thigh"); merge(["shinL", "shinR"], "shin")
H = np.array(J["HL"] + J["HR"]) / 2
# на пол
zmin = V(OB["shin"])[:, 2].min()
for o in OB.values(): x = V(o); x[:, 2] -= zmin; setV(o, x)
H[2] -= zmin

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


# ---------- дыхательные пути: точные пути воздуха по анатомии атласа ----------
import json
def pts_of(fname):
    bpy.ops.object.select_all(action='DESELECT')
    objs = imp(fname); a = np.concatenate([V(o) for o in objs if o.type == 'MESH']) * 0.001
    for o in objs: bpy.data.objects.remove(o)
    a[:, 2] -= zmin; return a
IDX = {n: f for f, n, *_ in rows}
nose = np.concatenate([pts_of(IDX[n]) for n in ("Left lateral nasal cartilage", "Septal nasal cartilage", "Right lateral nasal cartilage")])
conL = pts_of(IDX["Left inferior nasal concha"]); conR = pts_of(IDX["Right inferior nasal concha"]); vom = pts_of(IDX["Vomer"])
tra = pts_of(IDX["Trachea"]); tng = pts_of(IDX["Tongue"]); skinP = V(OB["skin"])
def P(x, y, z): return [float(x), float(y), float(z)]
# ноздри: низ носовых хрящей, чуть позади кончика
nz0 = nose[:, 2].min(); tipY = nose[:, 1].min()
nostril = {s: P(s * 0.011, tipY + 0.014, nz0 + 0.004) for s in (1, -1)}
outside = {s: P(s * 0.016, tipY - 0.03, nz0 - 0.035) for s in (1, -1)}
# носовой ход: под нижней раковиной, от переднего края к заднему
def concha(c, s):
    zc = c[:, 2].min() + 0.002
    return [P(s * 0.009, c[:, 1].min() - 0.004, zc + 0.006), P(s * 0.008, c[:, 1].min() + 0.012, zc), P(s * 0.007, (c[:, 1].min() + c[:, 1].max()) / 2, zc - 0.001), P(s * 0.005, c[:, 1].max(), zc)]
choana = P(0, vom[:, 1].max() + 0.006, vom[:, 2].min() + 0.012)
naso = P(0, choana[1] + 0.008, choana[2] - 0.004)
# глотка: перед передней поверхностью шейных позвонков
traTop = tra[tra[:, 2] > tra[:, 2].max() - 0.006].mean(0); larynx = P(traTop[0], traTop[1] - 0.004, traTop[2] + 0.018)
sp = V(OB["spine"]); phar = []
for z in np.linspace(naso[2] - 0.012, larynx[2] + 0.012, 5):
    band = sp[np.abs(sp[:, 2] - z) < 0.006]
    yf = band[np.abs(band[:, 0]) < 0.02][:, 1].min() if len(band) else naso[1]
    phar.append(P(0, yf - 0.011, z))
# трахея: центр по высоте до бифуркации
traC = []
for z in np.linspace(tra[:, 2].max() - 0.01, tra[:, 2].min() + 0.012, 6):
    band = tra[np.abs(tra[:, 2] - z) < 0.005]; traC.append(P(band[:, 0].mean(), band[:, 1].mean(), z))
carina = P(traC[-1][0], traC[-1][1], tra[:, 2].min() + 0.002)
# рот: от губ над языком к ротоглотке
mz = nz0 - 0.03; band = skinP[(np.abs(skinP[:, 2] - mz) < 0.004) & (np.abs(skinP[:, 0]) < 0.012)]
lipY = band[:, 1].min() if len(band) else tipY + 0.02
tz = tng[:, 2].max() + 0.004
mouth = [P(0, lipY - 0.035, mz - 0.02), P(0, lipY + 0.004, mz), P(0, lipY + 0.022, tz + 0.002), P(0, (tng[:, 1].min() + tng[:, 1].max()) / 2, tz + 0.003), P(0, tng[:, 1].max() - 0.004, tz - 0.006)]
# сегментарные бронхи
br = []; seen = set()
for f, n, *_ in rows:
    if re.search(r"(segmental|lingular) bronchial tree$", n) and n not in seen:
        seen.add(n); a = pts_of(f); c = np.array(carina)
        d = np.linalg.norm(a - c, axis=1); st = a[d.argmin()]; en = a[d.argmax()]; mid = a[np.argsort(np.abs(d - (d.min() + d.max()) / 2))[:50]].mean(0)
        side = 1 if a[:, 0].mean() > carina[0] else -1
        main = P(carina[0] + side * 0.025, carina[1] + 0.004, carina[2] - 0.018)
        br.append({"n": n, "p": [main, P(*st), P(*mid), P(*en)]})
print("bronchi segments", len(br))
inlet = {"noseL": [outside[1], nostril[1]] + concha(conL, 1) + [choana, naso], "noseR": [outside[-1], nostril[-1]] + concha(conR, -1) + [choana, naso], "mouth": mouth}
down = phar[1:] + [larynx] + traC + [carina]
AIR = {"inlet": inlet, "pharynx": phar, "down": down, "bronchi": br, "lab": {"nose": nostril[1], "cavity": concha(conL, 1)[2], "pharynx": phar[2], "larynx": larynx, "carina": carina}}
# видимая трубка дыхательных путей (нос → носоглотка → глотка → гортань)
def tube(points, name, r):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 3; cu.use_fill_caps = False
    sp_ = cu.splines.new('NURBS'); sp_.points.add(len(points) - 1)
    for i, p in enumerate(points): sp_.points[i].co = (*p, 1)
    sp_.use_endpoint_u = True; sp_.order_u = 3
    o = bpy.data.objects.new(name, cu); bpy.context.collection.objects.link(o)
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.convert(target='MESH'); return bpy.context.active_object
parts_ = [tube(inlet["noseL"][1:] + phar[1:] + [larynx, traC[0]], "awL", 0.0055), tube(inlet["noseR"][1:-2] + [choana], "awR", 0.0055), tube(mouth[1:] + [phar[3]], "awM", 0.0075)]
bpy.ops.object.select_all(action='DESELECT')
for o in parts_: o.select_set(True)
bpy.context.view_layer.objects.active = parts_[0]; bpy.ops.object.join(); OB["airway"] = bpy.context.active_object; OB["airway"].name = "airway"; OB["airway"].data.name = "airway"
OB["airway"]["air"] = json.dumps(AIR)

# упрощение для телефона
TARGET = {"skin": 26000, "skull": 9000, "spine": 12000, "ribs": 9000, "cartilage": 2500, "girdle": 3000, "arms": 7000, "pelvis": 4000, "thigh": 2500, "shin": 6000, "brain": 7000, "trachea": 5000, "diaphragm": 4000, "lungL": 4000, "lungR": 4000, "bronchi": 14000}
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
      "diaphragm": ("diaphragm", (0.95, 0.68, 0.35), 0.8), "trachea": ("trachea", (0.65, 0.9, 0.95), 0.8), "brain": ("brain", (0.95, 0.8, 0.85), 0.8), "cartilage": ("cartilage", (0.8, 0.92, 0.88), 0.8), "bronchi": ("trachea", (0.65, 0.9, 0.95), 0.8), "airway": ("airway", (0.6, 0.85, 0.95), 0.5)}
for g, o in OB.items():
    nm, rgb, al = MC.get(g, ("bone", (0.95, 0.91, 0.82), 1))
    if nm not in mats: mats[nm] = mat(nm, rgb, al)
    o.data.materials.clear(); o.data.materials.append(mats[nm])
for o in OB.values():
    bpy.context.view_layer.objects.active = o; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True)
    bpy.ops.object.origin_set(type='ORIGIN_GEOMETRY', center='BOUNDS')
bpy.ops.object.select_all(action='DESELECT')
for o in OB.values(): o.select_set(True)
bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', use_selection=True, export_apply=True, export_yup=True, export_extras=True,
                          export_draco_mesh_compression_enable=True, export_draco_mesh_compression_level=7, export_draco_position_quantization=13, export_draco_normal_quantization=8)
print("OUT", OUT, os.path.getsize(OUT))
if PREVIEW:
    sc = bpy.context.scene; sc.render.engine = 'BLENDER_WORKBENCH'; sc.display.shading.show_xray = True; sc.display.shading.xray_alpha = 0.6
    sc.render.resolution_x, sc.render.resolution_y = 700, 1000
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); bpy.context.collection.objects.link(cam); sc.camera = cam
    for nm, loc in (("front", (0, -3.2, 0.75)), ("side", (3.2, -0.2, 0.75)), ("q", (2.2, -2.3, 0.85))):
        cam.location = loc; d = Vector((0, -0.15, 0.68)) - Vector(loc); cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = 50
        sc.render.filepath = os.path.join(ROOT, "сборка", "prev_" + nm + ".png"); bpy.ops.render.render(write_still=True)
