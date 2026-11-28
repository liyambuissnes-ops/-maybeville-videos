# ================= town =================
road = mat("road", "#3d3f45", 0.9); walk = mat("walk", "#c2bbae", 0.9)
curb = mat("curb", "#ddd7cb", 0.8); line = mat("line", "#f2f0e8", 0.6)
box((0, 30, -0.05), (7, 160, 0.1), road)
for s in (-1, 1):
    box((s * 5.25, 30, 0.08), (3.5, 160, 0.16), walk)
    box((s * 3.55, 30, 0.08), (0.12, 160, 0.17), curb)
    for y in range(-40, 110, 2):          # paving joints
        box((s * 5.25, y, 0.161), (3.4, 0.03, 0.005), mat("joint", "#a9a294"))
for y in range(-40, 110, 4):
    box((0, y, 0.005), (0.12, 1.8, 0.02), line)

facades = ["#f2c49b", "#f4dca0", "#bcd3e6", "#f0a99a", "#cfe2c4", "#f6ead6", "#e8b7c8", "#d9c6ec"]
shutters = ["#4f8fb3", "#5aa07a", "#c0504d", "#3e6e8e", "#7fb6a4"]
flowers = ["#e0475b", "#f29ac0", "#f6d04d", "#ffffff"]
win = mat("win", "#2a3442", 0.12); trim = mat("trim", "#f7f3ea", 0.7)
for s in (-1, 1):
    y = -30.0
    while y < 105:
        w = random.uniform(4.5, 7.0); h = random.choice([7.5, 9.5, 11.0, 12.5]); d = 6
        x = s * (7.0 + d / 2)
        fm = mat("f" + str(random.randrange(len(facades))), random.choice(facades))
        box((x, y + w / 2, h / 2), (d, w - 0.06, h), fm)
        box((x, y + w / 2, h + 0.15), (d + 0.2, w + 0.1, 0.3), trim)
        box((x - s * (d / 2 - 0.05), y + w / 2, 0.45), (0.1, w - 0.06, 0.9), mat("base", "#b9ab98"))
        fx = s * 7.0
        floors = int((h - 1) // 2.6); cols = max(2, int(w // 1.8))
        sm = mat("s" + str(random.randrange(len(shutters))), random.choice(shutters))
        for f in range(floors):
            z = 1.9 + f * 2.6
            for c in range(cols):
                wy = y + (c + 0.5) * (w / cols)
                if f == 0 and c == cols // 2:
                    box((fx - s * 0.03, wy, 1.15), (0.1, 1.1, 2.3), mat("door", "#6b4a35"))
                    box((fx - s * 0.05, wy, 2.4), (0.12, 1.3, 0.12), trim)
                    continue
                box((fx - s * 0.02, wy, z), (0.08, 0.75, 1.2), win)
                box((fx - s * 0.04, wy, z), (0.06, 0.05, 1.2), trim)          # mullion
                box((fx - s * 0.05, wy, z + 0.66), (0.1, 0.9, 0.08), trim)   # lintel
                box((fx - s * 0.06, wy - 0.55, z), (0.06, 0.3, 1.25), sm)
                box((fx - s * 0.06, wy + 0.55, z), (0.06, 0.3, 1.25), sm)
                box((fx - s * 0.1, wy, z - 0.68), (0.18, 0.95, 0.08), trim)
                if f >= 1 and random.random() < 0.35:                        # flower box
                    box((fx - s * 0.2, wy, z - 0.58), (0.2, 0.8, 0.14), mat("pot", "#8a5a3b"))
                    for k in range(4):
                        box((fx - s * 0.2, wy - 0.3 + k * 0.2, z - 0.46), (0.14, 0.14, 0.12),
                            mat("fl" + str(k % 4), random.choice(flowers), 0.8))
        y += w

trunk = mat("trunk", "#6e4b33"); leaf = mat("leaf", "#7fae4f", 0.9); leaf2 = mat("leaf2", "#6a9a42", 0.9)
lampm = mat("lamp", "#2f3640", 0.5); bulb = mat("bulb", "#fff1c9", 0.3, 1.5)
for s in (-1, 1):
    for y in range(-20, 100, 11):
        yy = y + (5 if s > 0 else 0)
        if not near_feature(s, yy):
            box((s * 4.3, yy, 1.3), (0.22, 0.22, 2.6), trunk)
            ico((s * 4.3, yy, 3.4), 1.35, leaf, (1, 1, 0.9))
            ico((s * 4.3 + 0.4, yy - 0.5, 4.2), 0.8, leaf2)
            box((s * 4.3, yy, 0.17), (1.0, 1.0, 0.03), mat("soil", "#5a4636"))
        if not near_feature(s, yy + 5.5):
            box((s * 4.0, yy + 5.5, 1.9), (0.1, 0.1, 3.8), lampm)
            box((s * 4.0, yy + 5.5, 3.9), (0.35, 0.35, 0.45), bulb)
            box((s * 4.0, yy + 5.5, 4.17), (0.45, 0.45, 0.08), lampm)

# parked cars
carcols = ["#d94c3d", "#3f78c4", "#f2c14e", "#5aa07a", "#f4f1ea", "#7a5ac4"]
tire = mat("tire", "#1a1a1a", 0.6); glass = mat("glass", "#2b3a4a", 0.1)
def car(x, y, col):
    cm = mat("car" + col, col, 0.35)
    box((x, y, 0.55), (1.7, 3.8, 0.55), cm)
    box((x, y - 0.2, 1.08), (1.5, 2.0, 0.5), glass)
    box((x, y - 0.2, 1.35), (1.52, 2.02, 0.06), cm)
    box((x, y + 1.92, 0.6), (1.2, 0.04, 0.12), mat("lightw", "#fff4d6", 0.3, 1.0))
    for dx in (-0.8, 0.8):
        for dy in (-1.2, 1.2):
            cyl((x + dx, y + dy, 0.33), 0.33, 0.25, tire, rot=(0, math.radians(90), 0))
for (cx, cy) in [(-2.7, 2), (2.7, 14), (-2.7, 31), (2.7, 44), (-2.7, 48), (2.7, 66), (-2.7, 75), (2.7, 82)]:
    car(cx, cy, random.choice(carcols))

# cafe
CY = 20
wood = mat("wood", "#8a5a3b", 0.7); red = mat("awning", "#c8453b", 0.8); white = mat("white", "#f4f1ea", 0.7)
box((-5.0, CY, 0.66), (0.7, 2.6, 1.0), wood)
box((-5.0, CY, 1.2), (0.85, 2.8, 0.08), white)
for i in range(6):
    box((-6.2, CY - 1.45 + i * 0.58 + 0.29, 3.0), (1.7, 0.58, 0.1), red if i % 2 == 0 else white, rot=(0, math.radians(-18), 0))
bpy.ops.object.text_add(location=(-6.93, CY, 3.75), rotation=(math.radians(90), 0, math.radians(90)))
tx = bpy.context.object; tx.data.body = "COFFEE"; tx.data.align_x = 'CENTER'; tx.data.extrude = 0.03; tx.data.size = 0.7
tx.data.materials.append(mat("signtxt", "#3b2a20", 0.5))
box((-6.98, CY, 3.98), (0.04, 3.2, 0.95), white)
box((-5.0, CY + 0.9, 1.4), (0.3, 0.4, 0.32), mat("machine", "#9aa3ab", 0.3))   # espresso machine
for k in range(3):
    cyl((-4.9, CY - 1.0 + k * 0.18, 1.32), 0.06, 0.16, white)                 # stacked cups
box((-6.2, CY - 2.2, 0.6), (0.5, 0.5, 0.9), mat("board", "#2c2c2c", 0.6))      # chalk board

# bench
BY = 60
box((-5.25, BY, 0.45), (0.6, 2.0, 0.1), wood)
box((-5.6, BY, 0.85), (0.08, 2.0, 0.55), wood)
for dy in (-0.85, 0.85):
    box((-5.25, BY + dy, 0.3), (0.5, 0.1, 0.3), lampm)

