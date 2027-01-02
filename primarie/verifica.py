"""Verifica date.npz al primariei: se ajunge la fiecare ghiseu si in sala, nu si dupa ghisee. python verifica.py <folder>"""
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
L = dict(iesire=(7.0, 1.8), ghiseu1=(2.8, 9.15), ghiseu2=(7.0, 9.15), ghiseu3=(11.2, 9.15), altar=(17.5, 11.0), sala=(17.5, 2.0)); V = umple(*L['iesire'])
for k, (x, y) in L.items(): i, j = int(y / PAS), int(x / PAS); print('ok' if V[i, j] else 'PICAT', 'se ajunge:', k)
print('ok' if not V[int(12 / PAS), int(7 / PAS)] else 'PICAT', 'nu se trece dupa ghisee')
print('ok' if not V[0].any() and not V[-1].any() and not V[:, 0].any() and not V[:, -1].any() else 'PICAT', 'nu se iese din cladire')
for y in np.arange(13.9, 0, -.35): print(''.join('#' if B[int(y / PAS), int(x / PAS)] else '.' if V[int(y / PAS), int(x / PAS)] else ' ' for x in np.arange(.05, 21, .2)))
