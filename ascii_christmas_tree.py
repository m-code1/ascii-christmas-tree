"""ASCII Christmas tree: numpy + pygame.
Install:  pip install numpy pygame
Run:      python ascii_christmas_tree.py
Controls: drag mouse = spin, R = replay, Esc = quit
"""
import math, sys
import numpy as np
import pygame

rng = np.random.default_rng(2026)
TAU = 2 * np.pi
H, Y0 = 2.75, 0.35
ST = [1.5, 9, 11.5, 14, 17, 19]      # start time of each stage
DU = [7, 3, 3, 2, 1.5, 2.5]          # duration of each stage
RAMP = " .,:;+*ox%#@"
parts = []


def add(pos, nrm, col, k, gp, ph=None, li=None):
    n = len(pos)
    parts.append((pos, nrm, col, np.full(n, k), np.full(n, gp),
                  rng.random(n) * TAU if ph is None else ph,
                  np.zeros(n, int) if li is None else li))


def R(y):
    t = ((y - Y0) * 3.4) % 1
    return 1.2 * (1 - (y - Y0) / (H - Y0)) * (0.7 + 0.3 * (1 - t))


def stack(*c):
    return np.stack(c, 1)


# ---- foliage (stage 0) ------------------------------------------------
n = 16000
y = Y0 + (H - Y0) * (1 - np.sqrt(rng.random(n)))
a = rng.random(n) * TAU
f = 0.3 + 0.7 * np.sqrt(rng.random(n))
rr = R(y) * f
ao = 0.35 + 0.65 * f * f
col = stack((.06 + rng.random(n) * .12) * ao * 1.6,
            (.30 + rng.random(n) * .28) * ao * 1.2,
            (.10 + rng.random(n) * .10) * ao * 1.4)
col[(f > .85) & (rng.random(n) < .05)] = [.85, .92, .95]
add(stack(rr * np.cos(a), y, rr * np.sin(a)), stack(np.cos(a), a * 0 + .55, np.sin(a)), col, 0, 0)
# trunk
n = 400
a, y = rng.random(n) * TAU, rng.random(n) * .5
add(stack(.1 * np.cos(a), y, .1 * np.sin(a)), stack(np.cos(a), a * 0, np.sin(a)),
    np.tile([.4, .24, .12], (n, 1)), 0, 0)

# ---- garland (stage 1) ------------------------------------------------
for g in (0, 1):
    n = 900
    s = np.arange(n) / n
    y = Y0 + .1 + s * (H - Y0 - .35)
    a = s * TAU * 7 + g * np.pi
    r = R(y) * 1.03 + .03
    j = (rng.random((n, 3)) - .5) * .04
    pos = stack(r * np.cos(a), y, r * np.sin(a)) + j
    add(pos, stack(np.cos(a), a * 0 + .4, np.sin(a)),
        np.tile([.85, .12, .12] if g else [1, .8, .3], (n, 1)), 0, 1)

# ---- ornaments (stage 2) ----------------------------------------------
pal = np.array([[.9, .12, .12], [1, .78, .25], [.2, .4, .95], [.95, .45, .7], [.85, .85, .9]])
for o in range(52):
    y = Y0 + .12 + rng.random() * (H - Y0 - .5)
    a = rng.random() * TAU
    c0 = np.array([R(y) * .98 * math.cos(a), y, R(y) * .98 * math.sin(a)])
    v = rng.normal(size=(80, 3))
    v /= np.linalg.norm(v, axis=1)[:, None]
    add(c0 + v * .085, v, np.tile(pal[o % 5], (80, 1)), 4, 2)

# ---- lights (stage 3) -------------------------------------------------
lc = np.array([[1, .85, .45], [1, .3, .3], [.5, .8, 1], [1, .6, .9]])
for i in range(170):
    y = Y0 + .1 + rng.random() * (H - Y0 - .35)
    a = rng.random() * TAU
    r = R(y) * 1.04
    pos = np.array([r * math.cos(a), y, r * math.sin(a)]) + (rng.random((4, 3)) - .5) * .03
    add(pos, np.tile([0, 1, 0], (4, 1)), np.tile(lc[i % 4], (4, 1)), 1, 3,
        ph=np.full(4, rng.random() * TAU), li=np.full(4, i))

# ---- star + rays (stage 4) --------------------------------------------
n = 1100
a = rng.random(n) * TAU
rs = .07 + .19 * np.abs(np.cos(2.5 * (a - np.pi / 2))) ** 1.4
rr = rs * np.sqrt(rng.random(n))
add(stack(rr * np.cos(a), H + .14 + rr * np.sin(a), (rng.random(n) - .5) * .05),
    np.tile([0, 0, 1], (n, 1)), np.tile([1, .82, .3], (n, 1)), 2, 4)
n = 600
a = (rng.integers(0, 8, n) + .5) * TAU / 8
l = .1 + rng.random(n) * .6
add(stack(l * np.cos(a), H + .14 + l * np.sin(a), a * 0),
    stack(1 - l / .7, a * 0, a * 0), np.tile([1, .85, .45], (n, 1)), 5, 4)

# ---- gifts (stage 5) --------------------------------------------------
gifts = [(-1.25, -.2, .46, .44, .46, [.8, .1, .15], [1, .85, .3]),
         (1.3, .1, .5, .3, .42, [.15, .35, .8], [.95, .95, .95]),
         (.2, 1.3, .44, .5, .44, [.1, .55, .3], [.9, .15, .15]),
         (-.5, -1.2, .4, .32, .4, [.9, .55, .1], [.2, .3, .8]),
         (.9, -.95, .34, .28, .34, [.6, .2, .7], [1, .85, .3])]
for gi, (gx, gz, w, h, d, c, rb) in enumerate(gifts):
    n = 700
    ax = rng.integers(0, 3, n)
    sg = np.where(rng.random(n) < .5, -1., 1.)
    u, v, w2 = rng.random(n) - .5, rng.random(n) - .5, rng.random(n)
    p, nm = np.zeros((n, 3)), np.zeros((n, 3))
    m = ax == 0; p[m] = stack(sg * .5, w2, u)[m]; nm[m, 0] = sg[m]
    m = ax == 1; p[m] = stack(u, (sg > 0) * 1., v)[m]; nm[m, 1] = sg[m]
    m = ax == 2; p[m] = stack(u, w2, sg * .5)[m]; nm[m, 2] = sg[m]
    rib = (np.abs(p[:, 0]) < .09) | (np.abs(p[:, 2]) < .09)
    colr = np.where(rib[:, None], np.array(rb), np.array(c))
    add(stack(gx + p[:, 0] * w, p[:, 1] * h, gz + p[:, 2] * d), nm, colr, 0, 5, li=np.full(n, gi))

# ---- ground + snow drifts ---------------------------------------------
n = 8000
a, r = rng.random(n) * TAU, 2.1 * np.sqrt(rng.random(n))
q = 1 - .7 * (r / 2.1) ** 2.2
add(stack(r * np.cos(a), (rng.random(n) - .5) * .01, r * np.sin(a)),
    np.tile([0, 1, 0], (n, 1)), stack(.78 * q, .87 * q, q), 3, -1)
n = 7000
a, r = rng.random(n) * TAU, 1.55 + .55 * np.sqrt(rng.random(n))
e = np.sin((r - 1.55) / .55 * np.pi)
hh = np.maximum(0, .05 + .07 * np.sin(a * 5 + r * 4) + .05 * np.sin(a * 3 - r * 2)) * (.3 + e)
q = 1 - .5 * (r / 2.1) ** 2.2
add(stack(r * np.cos(a), hh, r * np.sin(a)), np.tile([0, 1, 0], (n, 1)),
    stack(.95 * q, .98 * q, q), 6, -1)

# ---- flatten ----------------------------------------------------------
POS = np.concatenate([p[0] for p in parts]); NRM = np.concatenate([p[1] for p in parts])
COL = np.concatenate([p[2] for p in parts]); K = np.concatenate([p[3] for p in parts])
GP = np.concatenate([p[4] for p in parts]); PH = np.concatenate([p[5] for p in parts])
LI = np.concatenate([p[6] for p in parts])
X, Y, Z = POS[:, 0], POS[:, 1], POS[:, 2]
LDIR = np.array([-.39, .58, .68])


def render(t, off, cols, rows, cw, ch, W, Hh):
    ang = t * .5 + off
    c, s, cp, sp = math.cos(ang), math.sin(ang), math.cos(.17), math.sin(.17)
    YM = np.array([(99 if i == 3 else .6 if i == 5 else H + 1) * min(1, max(0, (t - ST[i]) / DU[i]))
                   for i in range(6)])
    ym = np.where(GP >= 0, YM[np.clip(GP, 0, 5)], 0)
    tg = t - ST[5] - LI * .7
    vis = np.where(GP < 0, ~((K == 3) & (t < .3)), np.where(GP == 5, tg >= 0, Y <= ym))
    lights = int(170 * min(1, max(0, (t - 14) / 4)))
    vis &= ~((K == 1) & (LI >= lights))

    # vertical position: drifts grow, gifts drop and bounce
    y = np.where(K == 6, Y * min(1, max(0, (t - 3) / 35)), Y)
    f0 = .843
    fall = np.where(tg < f0, 3.2 - 4.5 * tg ** 2,
                    np.abs(np.sin((tg - f0) * 9)) * .22 * np.exp(-(tg - f0) * 5))
    y = y + np.where((GP == 5) & (tg >= 0), fall, 0)
    sw = np.where((K == 3) | (K == 6) | (Y < .55), 0,
                  np.sin(t * 1.3 + Y * 2) * .035 * (Y / H) + np.where(K == 0, np.sin(t * 2.2 + PH) * .01, 0))
    px = X + sw

    # project
    x1 = px * c + Z * s
    z1 = -px * s + Z * c
    y1 = y - 1.3
    y2 = y1 * cp - z1 * sp
    z2 = y1 * sp + z1 * cp
    D = 8.0
    d = D - z2
    k = D / d
    sc = min(Hh * .8 / 3.5, W * .95 / 3.4)
    ci = np.floor((W / 2 + x1 * sc * k) / cw).astype(int)
    ri = np.floor((Hh * .56 - y2 * sc * k) / ch).astype(int)
    vis &= (ci >= 0) & (ci < cols) & (ri >= 0) & (ri < rows)
    idx = np.nonzero(vis)[0]
    idx = idx[np.argsort(-d[idx])]                 # far first, near last wins
    buf = np.full(cols * rows, -1)
    buf[(ri * cols + ci)[idx]] = idx
    sel = np.nonzero(buf >= 0)[0]
    I = buf[sel]

    # shading
    nx = NRM[I, 0] * c + NRM[I, 2] * s
    nz1 = -NRM[I, 0] * s + NRM[I, 2] * c
    ny = NRM[I, 1] * cp - nz1 * sp
    nz = NRM[I, 1] * sp + nz1 * cp
    lam = np.clip(nx * LDIR[0] + ny * LDIR[1] + nz * LDIR[2], 0, 1)
    kk, ph = K[I], PH[I]
    b = .2 + .8 * lam
    b = np.where(kk == 3, .28 + .4 * lam, b)
    b = np.where(kk == 4, np.minimum(1, .2 + .6 * lam + 1.3 * lam ** 14), b)
    b = np.where(kk == 1, .95, b)
    b = np.where(kk == 2, 1., b)
    b = np.where(kk == 5, np.maximum(.05, NRM[I, 0] * (.65 + .35 * np.sin(t * 4 + ph))), b)
    m = np.ones(len(I))
    m = np.where(kk == 1, .45 + .75 * (.5 + .5 * np.sin(t * 3 + ph)), m)
    m = np.where((kk == 2) | (kk == 5), 1.1, m)

    # white glow at each stage's growth front
    gp = GP[I]
    front = np.clip(1 - (ym[I] - Y[I]) / .6, 0, 1) ** 1.3
    gift_w = np.clip(1 - np.maximum(0, tg[I] - .84) / .7, 0, 1)
    w = np.where(gp < 0, 0, np.where(gp == 5, gift_w, front))
    b = np.minimum(1, b + .35 * w)
    fcol = ((.35 + .9 * b) * m * 255)[:, None]
    wh = (w * 255 * (.7 + .3 * b))[:, None] * np.array([.95, .97, 1])
    rgb = np.minimum(255, COL[I] * fcol * (1 - w)[:, None] + wh).astype(int)

    hj = ((sel.astype(np.uint64) * np.uint64(2654435761)) % np.uint64(2 ** 32)) / 2 ** 32
    ci_ = np.clip(np.round(b * (len(RAMP) - 1) + (hj - .5) * 1.6), 0, len(RAMP) - 1).astype(int)
    return sel, ci_, rgb, lights


def main():
    pygame.init()
    screen = pygame.display.set_mode((1000, 720), pygame.RESIZABLE)
    pygame.display.set_caption("ASCII Christmas Tree")
    font = pygame.font.SysFont("consolas,menlo,dejavusansmono,couriernew,monospace", 12)
    cw, ch = font.size("M")
    clock = pygame.time.Clock()
    cache = {}

    def glyph(chr_, rgb):
        key = (chr_, rgb[0] >> 4, rgb[1] >> 4, rgb[2] >> 4)
        if key not in cache:
            cache[key] = font.render(chr_, True, (min(255, key[1] * 16 + 8), min(255, key[2] * 16 + 8), min(255, key[3] * 16 + 8)))
        return cache[key]

    t0, off, drag = pygame.time.get_ticks(), 0.0, False
    sky, flakes = None, None
    while True:
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT or (ev.type == pygame.KEYDOWN and ev.key == pygame.K_ESCAPE):
                return
            if ev.type == pygame.KEYDOWN and ev.key == pygame.K_r:
                t0 = pygame.time.get_ticks()
            if ev.type == pygame.MOUSEBUTTONDOWN: drag = True
            if ev.type == pygame.MOUSEBUTTONUP: drag = False
            if ev.type == pygame.MOUSEMOTION and drag: off += ev.rel[0] * .012
        W, Hh = screen.get_size()
        cols, rows = W // cw + 1, Hh // ch + 1
        dt = clock.tick(30) / 1000
        t = (pygame.time.get_ticks() - t0) / 1000
        if sky is None or sky[0] != (cols, rows):
            sky = ((cols, rows), rng.integers(0, [cols, int(rows * .75)], (cols * rows // 45, 2)),
                   rng.random(cols * rows // 45) * TAU)
            flakes = np.stack([rng.random(cols * rows // 60) * cols, rng.random(cols * rows // 60) * rows,
                               .8 + rng.random(cols * rows // 60) * 2, rng.random(cols * rows // 60) * TAU], 1)

        screen.fill((6, 11, 24))
        for (sx, sy), p in zip(sky[1], sky[2]):
            al = max(.08, .25 + .35 * math.sin(t * 1.5 + p)) * 255
            screen.blit(glyph(".", (int(al * .8), int(al * .85), int(al))), (sx * cw, sy * ch))

        sel, chars, rgb, lights = render(t, off, cols, rows, cw, ch, W, Hh)
        occupied = set()
        for cell, cc, col_ in zip(sel.tolist(), chars.tolist(), rgb.tolist()):
            if cc == 0:
                continue
            occupied.add(cell)
            screen.blit(glyph(RAMP[cc], col_), ((cell % cols) * cw, (cell // cols) * ch))

        flakes[:, 1] += flakes[:, 2] * dt * 4
        flakes[:, 0] += np.sin(t + flakes[:, 3]) * dt * 1.5
        flakes[flakes[:, 1] > rows, 1] = -1
        for fx, fy, fv, fp in flakes:
            xi, yi = int(fx) % cols, int(fy)
            if 0 <= yi < rows and (yi * cols + xi) not in occupied:
                screen.blit(glyph("*" if fv > 2.2 else ".", (235, 242, 255)), (xi * cw, yi * ch))

        if t > 23.5:
            msg = font.render("Merry Christmas", True, (255, 211, 107))
            msg.set_alpha(int(min(1, (t - 23.5) / 2) * 230))
            screen.blit(msg, (W // 2 - msg.get_width() // 2, Hh - ch * 3))
        hud = [f"rotation {math.degrees(t * .5 + off) % 360:7.2f} deg", f"lights   {lights}",
               f"letters  {len(occupied):,}"]
        for i, line in enumerate(hud):
            screen.blit(font.render(line, True, (159, 179, 214)), (14, Hh - 14 - (3 - i) * ch))
        screen.blit(font.render(f"t {t:5.2f}s   [R] replay", True, (255, 138, 138)), (W - 190, 10))
        pygame.display.flip()


if __name__ == "__main__":
    main()
