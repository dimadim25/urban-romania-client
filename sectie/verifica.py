"""Verifica date.npz: peretii ascunsi nu se vad in camere si nu inchid nicio trecere; celulele sunt inchise. python verifica.py <folder>"""
import sys, collections, numpy as np
C = np.load(sys.argv[1] + '/date.npz')['col']; D = {19449: (.09, 4.815, 1.75, -1.75), 19357: (.09, 1.605, 1.75, -1.75), 11729: (.335, .255, 2.05, 0), 19302: (.875, .03, 1.25, -1.25), 19303: (.875, .03, 1.25, -1.25)}
PAS = .05; X, Y = np.meshgrid(np.arange(0, 21, PAS) + PAS / 2, np.arange(0, 14, PAS) + PAS / 2); B = np.zeros(X.shape, bool)
DESCHIS = len(sys.argv) > 2                                                # python verifica.py <folder> deschis
for m, x, y, z, rx, ry, rz in C:
    if DESCHIS and int(m) == 19302: x -= 1.68
    if int(m) not in D: continue
    a, b, top, jos = D[int(m)]; a, b = (b, a) if round(rz) == 90 else (a, b); assert z + top > .2
    B |= (abs(X - x) < a) & (abs(Y - y) < b)
R = 7; G = B.copy()                                                          # jucatorul are raza de cam 35 cm
for dx in range(-R, R + 1):
    for dy in range(-R, R + 1):
        if dx * dx + dy * dy <= R * R: G |= np.roll(np.roll(B, dx, 1), dy, 0)
def umple(x, y):
    V = np.zeros_like(B); i, j = int(y / PAS), int(x / PAS); assert not G[i, j], ('loc blocat', x, y); q = collections.deque([(i, j)]); V[i, j] = 1
    while q:
        i, j = q.popleft()
        for a, b in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
            if 0 <= a < B.shape[0] and 0 <= b < B.shape[1] and not V[a, b] and not G[a, b]: V[a, b] = 1; q.append((a, b))
    return V
L = dict(iesire=(5.1, 1.1), receptie=(5.5, 4.7), spate_receptie=(5.5, 6.9), vestiar=(16.5, 4.5), arest=(7.8, 10.4), paza=(15.7, 9.3)); V = umple(*L['iesire'])
for k, (x, y) in L.items(): i, j = int(y / PAS), int(x / PAS); print('ok' if V[i, j] else 'PICAT', 'se ajunge:', k, 'liber', round(float(np.sqrt(np.where(B, (X - x) ** 2 + (Y - y) ** 2, 99).min())), 2))
for n, (x, y) in enumerate(((11.9, 12.1), (15.4, 12.1), (18.9, 12.1))): U = umple(x, y); print('ok' if (U & V).any() == DESCHIS and (DESCHIS or U.sum() * PAS ** 2 < 12) else 'PICAT', 'celula', n + 1, 'deschisa' if DESCHIS else 'inchisa', round(U.sum() * PAS ** 2, 1), 'm2')
print('ok' if not V[0].any() and not V[-1].any() and not V[:, 0].any() and not V[:, -1].any() else 'PICAT', 'nu se iese din cladire')
for y in np.arange(13.9, 0, -.35): print(''.join('#' if B[int(y / PAS), int(x / PAS)] else '.' if V[int(y / PAS), int(x / PAS)] else ' ' for x in np.arange(.05, 21, .2)))
