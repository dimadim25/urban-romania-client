"""Partea comuna: scrie .dff, .txd si coliziunea pentru GTA San Andreas (RenderWare 3.6). Geometria vine in coordonatele jocului."""
import struct, math
import numpy as np
VER = 0x1803FFFF
AMBIENT = .85                                                     # cat prind masinile din lumina de umbra; cu .45 pareau murdare sub poduri
def ch(i, d): return struct.pack('<III', i, len(d), VER) + d
def st(t): b = t.encode() + b'\0'; return ch(2, b + b'\0' * (-len(b) % 4))
def tex(n): return ch(6, ch(1, struct.pack('<I', 0x11106)) + st(n) + st('') + ch(3, b''))
def material(c, t, env, spec):
    e = b''
    if env: e += ch(0x120, struct.pack('<IIffI', 2, 2, 1.0, 0, 1) + tex('xvehicleenv128') + struct.pack('<I', 0))
    e += ch(0x253F2FC, struct.pack('<5fI', 1, 1, 1, 1, env, 0))
    if spec: e += ch(0x253F2F6, struct.pack('<f', spec) + b'vehiclespecdot64'.ljust(24, b'\0'))
    return ch(7, ch(1, struct.pack('<I4BIIfff', 0, *c, 0, 1 if t else 0, AMBIENT, 1.0, 1.0)) + (tex(t) if t else b'') + ch(3, e))
class Model:
    """MAT: nume -> (culoare rgba, textura sau None, oglindire, luciu); materialele cu transparenta trebuie sa fie ultimele"""
    def __init__(s, nume, MAT): s.nume, s.MAT, s.FR, s.AT, s.GE, s.fete = nume, MAT, [], [], [], {}
    def cadru(s, n, par, poz=(0, 0, 0)): s.FR.append((n, par, tuple(map(float, poz)))); return len(s.FR) - 1
    def uneste(s, L, orig=(0, 0, 0)):
        V, N, U, F = [], [], [], []; mats = [k for k in s.MAT if any(q['m'] == k for q in L)]
        for mi, k in enumerate(mats):
            for q in L:
                if q['m'] != k or not len(q['f']): continue
                n = q['n'] / (np.linalg.norm(q['n'], axis=1, keepdims=True) + 1e-9); bad = np.abs(n).sum(1) < .5; n[bad] = (0, 0, 1)
                a = np.round(np.hstack([q['v'] - orig, n, q['uv']]), 4); a, inv = np.unique(a, axis=0, return_inverse=True); f = inv.ravel()[q['f']]
                f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]; b = sum(map(len, V)); V.append(a[:, :3]); N.append(a[:, 3:6] / (np.linalg.norm(a[:, 3:6], axis=1, keepdims=True) + 1e-9)); U.append(a[:, 6:8]); F.append(np.column_stack([f + b, np.full(len(f), mi)]))
        return np.vstack(V), np.vstack(N), np.vstack(U), np.vstack(F), mats
    def pune(s, fr, L, orig=(0, 0, 0)):
        V, N, U, F, mats = s.uneste(L, orig); nv = len(V); assert nv < 65000, 'prea multe varfuri'; c = (V.min(0) + V.max(0)) / 2; r = np.linalg.norm(V - c, axis=1).max()
        b = struct.pack('<4I', 0x00010076, len(F), nv, 1) + U.astype('<f4').tobytes() + F[:, [1, 0, 3, 2]].astype('<u2').tobytes()
        b += struct.pack('<4f2I', *c, r, 1, 1) + V.astype('<f4').tobytes() + N.astype('<f4').tobytes()
        ml = ch(8, ch(1, struct.pack('<I', len(mats)) + b'\xff\xff\xff\xff' * len(mats)) + b''.join(material(*s.MAT[k]) for k in mats)); bm = struct.pack('<3I', 0, len(mats), 3 * len(F))
        for i in range(len(mats)): q = F[F[:, 3] == i, :3]; bm += struct.pack('<2I', q.size, i) + q.astype('<u4').tobytes()
        s.GE.append(ch(0xF, ch(1, b) + ml + ch(3, ch(0x50E, bm)))); s.AT.append((fr, len(s.GE) - 1)); s.fete[s.FR[fr][0]] = len(F)
    def scrie(s, cale, col):
        fl = struct.pack('<I', len(s.FR)) + b''.join(struct.pack('<12fiI', 1, 0, 0, 0, 1, 0, 0, 0, 1, *p, a, 0x00020003 if a < 0 else 3) for _, a, p in s.FR)
        frl = ch(0xE, ch(1, fl) + b''.join(ch(3, ch(0x253F2FE, n.encode())) for n, _, _ in s.FR)); gel = ch(0x1A, ch(1, struct.pack('<I', len(s.GE))) + b''.join(s.GE))
        atl = b''.join(ch(0x14, ch(1, struct.pack('<4I', a, b, 5, 0)) + ch(3, ch(0x1F, struct.pack('<2I', 0x120, 0)) + ch(0x120, struct.pack('<I', 1)))) for a, b in s.AT)
        d = ch(0x10, ch(1, struct.pack('<3I', len(s.AT), 0, 0)) + frl + gel + atl + ch(3, ch(0x253F2FA, col))); open(cale, 'wb').write(d); return len(d)

def coliziune(nume, V):
    """V: toate varfurile caroseriei, in coordonatele jocului. Sfere pentru lovituri si o forma simpla pe care se poate sta."""
    b0, b1 = V.min(0), V.max(0); lat = min(-np.percentile(V[:, 0], 2), np.percentile(V[:, 0], 98)); L = b1[1] - b0[1]; zj = b0[2]
    def varf(y, d=.22): q = V[(abs(V[:, 1] - y) < d) & (abs(V[:, 0]) < lat * .75)]; return float(q[:, 2].max()) if len(q) else (b0[2] + b1[2]) / 2
    ys = [b1[1] - L * k for k in (.02, .20, .36, .50, .64, .80, .98)]; pr = []
    H = [varf(y) for y in ys]; umar = np.percentile(V[:, 2], 50)
    for y, h in zip(ys, H): pr.append((y, lat * (.70 if h > umar + .35 else .92), zj + .12, h))
    SF = []
    for i, k in enumerate((.09, .25, .42, .58, .75, .91)):
        y = b1[1] - L * k; h = varf(y); r = min(.36 if L < 7 else 1.0, (h - zj) * .42)
        for x in (-lat * .55, lat * .55): SF.append((x, y, zj + .14 + r, r, 3 if i == 0 else 4 if i == 5 else 1 if i == 1 else 2 if i == 4 else (5 if x < 0 else 6) if i == 2 else (7 if x < 0 else 8)))
        if h > umar + .35: SF += [(x, y, h - .34, .32, 0) for x in (-lat * .35, lat * .35)]
    c = (b0 + b1) / 2; ra = float(np.linalg.norm(b1 - c)); sf = b''.join(struct.pack('<4f4B', *p[:4], 63, p[4], 187, 64) for p in SF); W = []
    for y, l, z0, z1 in pr: W += [(-l, y, z0), (l, y, z0), (l, y, z1), (-l, y, z1)]
    F = [(0, 1, 2), (0, 2, 3)]
    for i in range(len(pr) - 1):
        for j in range(4): a, d = i * 4 + j, i * 4 + (j + 1) % 4; F += [(a, a + 4, d), (d, a + 4, d + 4)]
    k = 4 * (len(pr) - 1); F += [(k, k + 2, k + 1), (k, k + 3, k + 2)]; A = np.array(W); zc = A[:, 2].mean()
    F = [t if np.dot(np.cross(A[t[1]] - A[t[0]], A[t[2]] - A[t[0]]), A[list(t)].mean(0) - np.array((0, A[list(t)][:, 1].mean() * .7, zc))) > 0 else (t[0], t[2], t[1]) for t in F]
    vt = b''.join(struct.pack('<3h', *[int(round(x * 128)) for x in p]) for p in W); vt += b'\0' * (-len(vt) % 4); ft = b''.join(struct.pack('<3H2B', *t, 63, 187) for t in F)
    o1 = 116; o2 = o1 + len(sf); o3 = o2 + len(vt); h = struct.pack('<10f', *b0, *b1, *c, ra) + struct.pack('<3H2BI6I3I', len(SF), 0, len(F), 0, 0, 2, o1, 0, 0, o2, o3, 0, 0, 0, 0)
    d = nume.encode().ljust(22, b'\0') + struct.pack('<H', 0) + h + sf + vt + ft; return b'COL3' + struct.pack('<I', len(d)) + d

# ---- texturi DXT1 / DXT5
def blocuri(a): h, l, c = a.shape; return a.reshape(h // 4, 4, l // 4, 4, c).transpose(0, 2, 1, 3, 4).reshape(-1, 16, c).astype(np.float32)
def dxt_culoare(b):
    m = b.mean(1, keepdims=True); d = b - m; cov = np.einsum('nij,nik->njk', d, d); ax = np.ones((len(b), 3), np.float32) * .577
    for _ in range(6): ax = np.einsum('njk,nk->nj', cov, ax); ax /= np.linalg.norm(ax, axis=1, keepdims=True) + 1e-9
    t = np.einsum('nij,nj->ni', d, ax); lo, hi = t.min(1), t.max(1); e = (hi - lo) / 24; m = m[:, 0]
    def q(k): c = np.clip(m + ax * k[:, None], 0, 255); return (np.round(c[:, 0] * 31 / 255).astype(int) << 11) | (np.round(c[:, 1] * 63 / 255).astype(int) << 5) | np.round(c[:, 2] * 31 / 255).astype(int)
    c0, c1 = q(hi - e), q(lo + e); c0, c1 = np.maximum(c0, c1), np.minimum(c0, c1)
    dc = lambda c: np.stack([(c >> 11) * 255 / 31, (c >> 5 & 63) * 255 / 63, (c & 31) * 255 / 31], 1).astype(np.float32); A, B = dc(c0), dc(c1); pal = np.stack([A, B, (2 * A + B) / 3, (A + 2 * B) / 3], 1)
    i = ((b[:, :, None] - pal[:, None]) ** 2).sum(3).argmin(2); i[c0 == c1] = 0; bits = (i.astype(np.uint32) << (2 * np.arange(16, dtype=np.uint32))).sum(1).astype('<u4')
    r = np.zeros(len(b), [('a', '<u2'), ('b', '<u2'), ('c', '<u4')]); r['a'], r['b'], r['c'] = c0, c1, bits; return r
def dxt5(a):
    b = blocuri(a); al = b[..., 3]; a0, a1 = np.round(al.max(1)), np.round(al.min(1)); pal = np.stack([a0, a1] + [((7 - k) * a0 + k * a1) / 7 for k in range(1, 7)], 1); i = np.abs(al[:, :, None] - pal[:, None]).argmin(2).astype(np.uint64); i[a0 == a1] = 0
    bits = np.zeros(len(b), np.uint64)
    for k in range(16): bits |= i[:, k] << np.uint64(3 * k)
    q = np.zeros((len(b), 16), np.uint8); q[:, 0], q[:, 1] = a0, a1; q[:, 2:8] = bits.astype('<u8').view(np.uint8).reshape(-1, 8)[:, :6]; q[:, 8:] = dxt_culoare(b[..., :3]).view(np.uint8).reshape(-1, 8); return q.tobytes()
def jum(a): h, l, c = a.shape; return a.reshape(h // 2, 2, l // 2, 2, c).mean((1, 3))
def textura(nume, a, alfa=False):
    a = a.astype(np.float32); h, l = a.shape[:2]; niv = []
    while True:
        niv.append(dxt5(a) if alfa else dxt_culoare(blocuri(a[..., :3])).tobytes())
        if min(a.shape[:2]) <= 4: break
        a = jum(a)
    d = struct.pack('<II', 9, 0x1106) + nume.encode().ljust(32, b'\0') + b'\0' * 32 + struct.pack('<I4sHH4B', (0x300 if alfa else 0x200) | 0x8000, b'DXT5' if alfa else b'DXT1', l, h, 16, len(niv), 4, 9 if alfa else 8)
    return ch(0x15, ch(1, d + b''.join(struct.pack('<I', len(x)) + x for x in niv)) + ch(3, b''))
def scrie_txd(cale, T): open(cale, 'wb').write(ch(0x16, ch(1, struct.pack('<HH', len(T), 2)) + b''.join(T) + ch(3, b'')))
