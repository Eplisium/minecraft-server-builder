#!/usr/bin/env python3
"""Isometric PNG render + block census of a box straight from 26.x region files (no server, no client).

Usage:
  render_region.py <region_dir> <out.png> x0 x1 y0 y1 z0 z1 [scale]     # render (scale = px per block, 2..12)
  render_region.py --count <region_dir> x0 x1 y0 y1 z0 z1                # top 40 block ids in the box

<region_dir> on 26.x: <world>/dimensions/minecraft/<overworld|the_nether|the_end|custom>/region
(plugin-created worlds live there too, NOT in a top-level folder). Run `save-all flush` first.
Colours are approximate (unknown ids get a hash colour): judge shape/coherence, then use --count for real materials.
Needs Pillow. Chunk NBT reader is self-contained (big-endian Java NBT).
Generic port of an in-house arena renderer proven on 26.3 region files (render and the block() census).
Sanity-check its first output against a known build before trusting --count numbers.
"""
import sys, os, io, struct, zlib, collections
from PIL import Image, ImageDraw

# ---------------------------------------------------------------- minimal NBT -> plain python
def _s(f):
    n = struct.unpack('>H', f.read(2))[0]; return f.read(n).decode('utf-8', 'surrogatepass')

def _p(f, t):
    if t == 1: return struct.unpack('>b', f.read(1))[0]
    if t == 2: return struct.unpack('>h', f.read(2))[0]
    if t == 3: return struct.unpack('>i', f.read(4))[0]
    if t == 4: return struct.unpack('>q', f.read(8))[0]
    if t == 5: return struct.unpack('>f', f.read(4))[0]
    if t == 6: return struct.unpack('>d', f.read(8))[0]
    if t == 7: n = struct.unpack('>i', f.read(4))[0]; return f.read(n)
    if t == 8: return _s(f)
    if t == 9:
        et = f.read(1)[0]; n = struct.unpack('>i', f.read(4))[0]
        return [_p(f, et) for _ in range(n)]
    if t == 10:
        d = {}
        while True:
            tt = f.read(1)[0]
            if tt == 0: return d
            k = _s(f); d[k] = _p(f, tt)
    if t == 11: n = struct.unpack('>i', f.read(4))[0]; return list(struct.unpack(f'>{n}i', f.read(4 * n)))
    if t == 12: n = struct.unpack('>i', f.read(4))[0]; return list(struct.unpack(f'>{n}q', f.read(8 * n)))
    raise ValueError(t)

def nbt(data):
    f = io.BytesIO(data); t = f.read(1)[0]; _s(f); return _p(f, t)

# ---------------------------------------------------------------- region access
_chunks, _secs = {}, {}

def chunk(rd, cx, cz):
    k = (cx, cz)
    if k in _chunks: return _chunks[k]
    p = os.path.join(rd, f'r.{cx >> 5}.{cz >> 5}.mca'); out = None
    if os.path.exists(p):
        with open(p, 'rb') as f:
            hdr = f.read(4096); i = 4 * ((cx & 31) + (cz & 31) * 32)
            off = int.from_bytes(hdr[i:i + 3], 'big')
            if off:
                f.seek(off * 4096); ln, comp = struct.unpack('>IB', f.read(5)); raw = f.read(ln - 1)
                out = nbt(zlib.decompress(raw) if comp == 2 else raw)
    _chunks[k] = out; return out

def _name(b):
    # 26.x palette entries: plain strings, {'id':..,'properties':..}, legacy {'Name':..}, or {'': v} in mixed lists
    if isinstance(b, dict): b = b.get('Name') or b.get('id') or b.get('')
    return str(b).replace('minecraft:', '')

def sections(rd, cx, cz):
    k = (cx, cz)
    if k in _secs: return _secs[k]
    res = {}
    for s in (chunk(rd, cx, cz) or {}).get('sections', []):
        bs = s.get('block_states')
        if not bs: continue
        pal = [_name(b) for b in bs['palette']]
        if len(pal) == 1: res[s['Y']] = (pal, None, 0); continue
        res[s['Y']] = (pal, bs['data'], max(4, (len(pal) - 1).bit_length()))
    _secs[k] = res; return res

def block(rd, x, y, z):
    sec = sections(rd, x >> 4, z >> 4).get(y >> 4)
    if not sec: return 'air'
    pal, data, bits = sec
    if data is None: return pal[0]
    idx = ((y & 15) * 16 + (z & 15)) * 16 + (x & 15)
    per = 64 // bits; v = data[idx // per] & ((1 << 64) - 1)   # no cross-long spanning since 1.16
    return pal[(v >> ((idx % per) * bits)) & ((1 << bits) - 1)]

# ---------------------------------------------------------------- colours + render
COL = {'deepslate_bricks': (72, 72, 78), 'polished_deepslate': (68, 68, 74), 'polished_blackstone_bricks': (48, 42, 50),
       'gold_block': (246, 208, 62), 'amethyst_block': (138, 96, 196), 'purpur_block': (170, 124, 170), 'stone': (125, 125, 125),
       'smooth_quartz': (236, 230, 222), 'quartz_block': (236, 230, 222), 'end_stone': (220, 222, 160), 'obsidian': (20, 16, 32),
       'blue_terracotta': (74, 60, 92), 'red_terracotta': (144, 62, 48), 'purple_terracotta': (118, 70, 86),
       'magenta_terracotta': (150, 88, 108), 'sea_lantern': (190, 220, 214), 'bedrock': (60, 60, 60), 'grass_block': (100, 160, 60),
       'dirt': (130, 94, 66), 'mycelium': (112, 98, 106), 'barrier': None, 'light': None, 'structure_void': None}
KEYS = (('blue', (60, 70, 170)), ('red', (170, 50, 45)), ('purple', (120, 60, 160)), ('magenta', (180, 70, 170)),
        ('gold', (240, 200, 60)), ('deepslate', (70, 70, 76)), ('blackstone', (50, 44, 52)), ('amethyst', (140, 100, 200)),
        ('purpur', (170, 124, 170)), ('quartz', (234, 228, 220)), ('glass', (170, 200, 220)), ('lantern', (230, 170, 80)),
        ('oak', (150, 110, 70)), ('leaves', (60, 120, 50)), ('stone', (120, 120, 120)), ('wool', (220, 220, 220)))

def color(n):
    if n in COL: return COL[n]
    for key, c in KEYS:
        if key in n: return c
    h = sum(map(ord, n)); return (110 + h % 90, 100 + (h // 7) % 90, 100 + (h // 13) % 90)

SKIP = ('air', 'cave_air', 'void_air')

def render(rd, out, x0, x1, y0, y1, z0, z1, s=6):
    vox = {}
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            for y in range(y0, y1 + 1):
                n = block(rd, x, y, z)
                if n in SKIP or 'sign' in n or 'button' in n: continue
                c = color(n)
                if c is not None: vox[(x, y, z)] = (c, 'glass' in n)
    proj = lambda x, y, z: ((x - z) * s, (x + z) * s * 0.5 - y * s * 1.15)
    corners = [proj(x, y, z) for x in (x0, x1 + 1) for y in (y0, y1 + 1) for z in (z0, z1 + 1)]
    mu = min(p[0] for p in corners) - 20; mv = min(p[1] for p in corners) - 20
    W = int(max(p[0] for p in corners) + 20 - mu); H = int(max(p[1] for p in corners) + 20 - mv)
    img = Image.new('RGB', (W, H)); d = ImageDraw.Draw(img, 'RGBA')
    for yy in range(H):
        t = yy / H; d.line([(0, yy), (W, yy)], fill=(int(120 + 80 * t), int(170 + 50 * t), int(235 + 10 * t)))
    for (x, y, z) in sorted(vox, key=lambda k: (k[0] + k[2], k[1], k[0])):
        c, glass = vox[(x, y, z)]; a = 120 if glass else 255
        P = lambda dx, dy, dz: tuple(v - o for v, o in zip(proj(x + dx, y + dy, z + dz), (mu, mv)))
        sh = lambda f: tuple(max(0, min(255, int(v * f))) for v in c) + (a,)
        open_ = lambda k: k not in vox or vox[k][1]
        if open_((x, y + 1, z)): d.polygon([P(0, 1, 0), P(1, 1, 0), P(1, 1, 1), P(0, 1, 1)], fill=sh(1.0))
        if open_((x, y, z + 1)): d.polygon([P(0, 0, 1), P(1, 0, 1), P(1, 1, 1), P(0, 1, 1)], fill=sh(0.72))
        if open_((x + 1, y, z)): d.polygon([P(1, 0, 0), P(1, 0, 1), P(1, 1, 1), P(1, 1, 0)], fill=sh(0.86))
    img.save(out); print(out, img.size, len(vox), 'blocks')

def count(rd, x0, x1, y0, y1, z0, z1):
    c = collections.Counter(block(rd, x, y, z) for x in range(x0, x1 + 1) for z in range(z0, z1 + 1) for y in range(y0, y1 + 1))
    for k in SKIP: c.pop(k, None)
    print(sum(c.values()), 'blocks,', len(c), 'kinds'); print(c.most_common(40))

if __name__ == '__main__':
    a = sys.argv
    if len(a) > 1 and a[1] == '--count': count(a[2], *map(int, a[3:9]))
    else: render(a[1], a[2], *map(int, a[3:9]), s=int(a[9]) if len(a) > 9 else 6)
