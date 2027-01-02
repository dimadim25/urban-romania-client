"""Fiecare model al nostru isi gaseste texturile in fisierul .txd pe care il citeste jocul (numele din .ide-ul jocului, nu cel ales de noi). python verifica_texturi.py"""
import os, struct, sys
IDE = {'wshxrefhse2': 'wshxrefhse2', 'fencehaiti': 'fencehaiti', 'carrier_door_sfse': 'carrierxr', 'carrier_lift1_sfse': 'carrierxr', 'carrier_lift2_sfse': 'carrierxr', 'ap_learjet1_01': 'ap_learjets', 'ap_jumbo_01': 'ap_jumbos'}
D = os.path.dirname(os.path.abspath(__file__)) + '/pachete/haine/'; F = {f.lower(): D + f for f in os.listdir(D)}; rau = 0
def texturi(d):                                                     # numele din bucatile 6 (textura) ale unui .dff
    r, p = set(), 0
    while True:
        p = d.find(struct.pack('<I', 6), p)
        if p < 0: return r
        if d[p + 12:p + 16] == b'\1\0\0\0' and d[p + 28:p + 32] == b'\2\0\0\0': n = struct.unpack_from('<I', d, p + 32)[0]; r.add(d[p + 40:p + 40 + n].split(b'\0')[0].decode('latin1').lower())
        p += 4
for m, t in IDE.items():
    d, x = open(F[m + '.dff'], 'rb').read(), F.get(t + '.txd'); n = set(); p = 28
    if x:
        x = open(x, 'rb').read()
        while p + 12 <= len(x) and struct.unpack_from('<I', x, p)[0] == 0x15: n.add(x[p + 32:p + 64].split(b'\0')[0].decode().lower()); p += 12 + struct.unpack_from('<I', x, p + 4)[0]
    c = texturi(d); l = c - n; rau += bool(l) or not c; print('ok' if c and not l else 'PICAT', m, 'din', t + '.txd', len(c), 'texturi', 'lipsesc: ' + ', '.join(sorted(l)) if l else '')
sys.exit(rau)
