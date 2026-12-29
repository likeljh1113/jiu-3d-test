#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.6 — Tripo H3.5 무기 6종 웹 최적화 (0 크레딧 · downloads 원본 읽기 전용)

- MeshLab texture-aware quadric decimation (UV 아일랜드 보존 · target tris)
- 4096 텍스처 -> base/normal 1024 WebP · metallicRoughness 512 WebP
- wedge(정점,UV) 분할 -> glTF uint16 인덱스 + 스무스 노멀
- 원본과 동일한 좌표계(Y-up · 바닥 y=0 · 높이 1.0) 유지

Usage:
  LD_LIBRARY_PATH=work/jiu-3d-test/shimlib python3 shots_v5_6_6/optimize_weapon_webp.py \
      --src downloads/tripo_h35_weapons_6/greatsword.glb \
      --out work/jiu-3d-test-ghpages/assets/weapons/greatsword_opt.glb --target 7000
"""
import argparse, io, json, os, struct, time
import numpy as np
from PIL import Image
import pymeshlab


def load_glb(path):
    d = open(path, 'rb').read()
    magic, ver, length = struct.unpack('<4sII', d[:12])
    assert magic == b'glTF', 'not a GLB: ' + path
    off = 12
    j = None
    binc = b''
    while off < len(d):
        clen, ctype = struct.unpack('<I4s', d[off:off + 8])
        off += 8
        chunk = d[off:off + clen]
        off += clen
        if ctype == b'JSON':
            j = json.loads(chunk)
        elif ctype == b'BIN\x00':
            binc = chunk
    return j, binc


def align4(n):
    return (n + 3) & ~3


def image_role(j, img_index):
    roles = {}
    for m in j.get('materials', []):
        pbr = m.get('pbrMetallicRoughness', {})

        def src(texinfo):
            if not texinfo:
                return None
            t = j['textures'][texinfo['index']]
            return t.get('source')
        s = src(m.get('normalTexture'))
        if s is not None:
            roles[s] = 'normal'
        s = src(m.get('occlusionTexture'))
        if s is not None:
            roles.setdefault(s, 'mr')
        s = src(pbr.get('baseColorTexture'))
        if s is not None:
            roles[s] = 'base'
        s = src(pbr.get('metallicRoughnessTexture'))
        if s is not None:
            roles[s] = 'mr'
    return roles.get(img_index, 'unknown')


def optimize_tex(raw, role, base_size, rm_size, q_base, q_normal, q_rm):
    im = Image.open(io.BytesIO(raw)).convert('RGB')
    size = rm_size if role == 'mr' else base_size
    q = {'base': q_base, 'normal': q_normal, 'mr': q_rm}.get(role, q_base)
    if im.size != (size, size):
        im = im.resize((size, size), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, 'WEBP', quality=q, method=6)
    return buf.getvalue(), list(im.size)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--src', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--target', type=int, default=6500)
    ap.add_argument('--tex', type=int, default=1024)
    ap.add_argument('--rm-tex', type=int, default=512)
    ap.add_argument('--base-q', type=int, default=84)
    ap.add_argument('--normal-q', type=int, default=86)
    ap.add_argument('--rm-q', type=int, default=80)
    ap.add_argument('--stats', default='')
    args = ap.parse_args()

    t0 = time.time()
    src_bytes = os.path.getsize(args.src)
    j, binc = load_glb(args.src)
    prim = j['meshes'][0]['primitives'][0]
    acc = j['accessors'][prim['attributes']['POSITION']]
    src_bounds = {'min': [round(float(x), 4) for x in acc['min']], 'max': [round(float(x), 4) for x in acc['max']]}
    src_tris = j['accessors'][prim['indices']]['count'] // 3
    src_verts = acc['count']

    # ---- textures (role-aware, from original 4K) ----
    imgs = []
    tex_report = []
    roles = {}
    for ii, img in enumerate(j.get('images', [])):
        bv = j['bufferViews'][img['bufferView']]
        raw = binc[bv.get('byteOffset', 0): bv.get('byteOffset', 0) + bv['byteLength']]
        role = image_role(j, ii)
        old_im = Image.open(io.BytesIO(raw))
        webp, newsize = optimize_tex(raw, role, args.tex, args.rm_tex, args.base_q, args.normal_q, args.rm_q)
        name = (img.get('name') or ('tex_%d' % ii)).rsplit('.', 1)[0] + '.webp'
        imgs.append({'name': name, 'role': role, 'mimeType': 'image/webp', 'data': webp})
        roles[role] = len(imgs) - 1
        tex_report.append({'index': ii, 'name': img.get('name', ''), 'role': role, 'old_size': list(old_im.size),
                           'old_bytes': len(raw), 'new_size': newsize, 'new_bytes': len(webp), 'new_name': name})
    for need in ('base', 'mr', 'normal'):
        assert need in roles, 'missing texture role: ' + need + ' (roles=' + str(roles) + ')'

    # ---- MeshLab texture-aware quadric decimation ----
    ms = pymeshlab.MeshSet()
    ms.load_new_mesh(os.path.abspath(args.src))
    ms.meshing_decimation_quadric_edge_collapse_with_texture(
        targetfacenum=args.target, qualitythr=0.3, preserveboundary=False,
        boundaryweight=1.0, optimalplacement=True, preservenormal=True,
        planarquadric=False, selected=False)
    m = ms.current_mesh()
    mv = m.vertex_matrix().astype(np.float64)
    mf = m.face_matrix().astype(np.int64)
    mw = m.wedge_tex_coord_matrix().astype(np.float64)
    assert len(mw) == len(mf) * 3, (mw.shape, mf.shape)

    # ---- split per (vertex, uv) ----
    keymap = {}
    out_pos = []
    out_uv = []
    out_f = np.zeros_like(mf)
    for fi in range(len(mf)):
        for k in range(3):
            vi = int(mf[fi, k])
            u, v = mw[fi * 3 + k]
            v = 1.0 - v  # MeshLab OpenGL UV (origin bottom-left) -> glTF (origin top-left)
            key = (vi, round(float(u), 6), round(float(v), 6))
            ni = keymap.get(key)
            if ni is None:
                ni = len(out_pos)
                keymap[key] = ni
                out_pos.append(mv[vi])
                out_uv.append((u, v))
            out_f[fi, k] = ni
    v2 = np.asarray(out_pos, dtype=np.float64)
    uv2 = np.asarray(out_uv, dtype=np.float64)

    # ---- smooth normals on position-welded topology ----
    a = v2[out_f[:, 0]]; b = v2[out_f[:, 1]]; c = v2[out_f[:, 2]]
    fn = np.cross(b - a, c - a)
    wkey = np.round(v2, 5)
    wuniq, winv = np.unique(wkey, axis=0, return_inverse=True)
    wn = np.zeros((len(wuniq), 3))
    for k in range(3):
        np.add.at(wn, winv[out_f[:, k]], fn)
    ln = np.linalg.norm(wn, axis=1, keepdims=True)
    wn = wn / np.maximum(ln, 1e-12)
    vn = wn[winv]

    # ---- pack GLB ----
    bin_parts = []
    views = []

    def add_view(data, target=None):
        while sum(len(x) for x in bin_parts) % 4:
            bin_parts.append(b'\x00')
        offset = sum(len(x) for x in bin_parts)
        bin_parts.append(data)
        v = {'buffer': 0, 'byteOffset': offset, 'byteLength': len(data)}
        if target is not None:
            v['target'] = target
        views.append(v)
        return len(views) - 1

    pos32 = v2.astype(np.float32); nrm32 = vn.astype(np.float32); uv32 = uv2.astype(np.float32)
    v_pos = add_view(pos32.tobytes(), 34962)
    v_nrm = add_view(nrm32.tobytes(), 34962)
    v_uv = add_view(uv32.tobytes(), 34962)
    assert len(v2) <= 65535
    v_idx = add_view(out_f.astype(np.uint16).reshape(-1).tobytes(), 34963)
    v_img = [add_view(im['data']) for im in imgs]
    while sum(len(x) for x in bin_parts) % 4:
        bin_parts.append(b'\x00')
    binc_out = b''.join(bin_parts)

    gw = {'bufferView': v_pos, 'componentType': 5126, 'count': len(v2), 'type': 'VEC3',
          'min': [float(x) for x in pos32.min(0)], 'max': [float(x) for x in pos32.max(0)]}
    gn = {'bufferView': v_nrm, 'componentType': 5126, 'count': len(v2), 'type': 'VEC3'}
    gu = {'bufferView': v_uv, 'componentType': 5126, 'count': len(v2), 'type': 'VEC2',
          'min': [float(x) for x in uv32.min(0)], 'max': [float(x) for x in uv32.max(0)]}
    gi = {'bufferView': v_idx, 'componentType': 5123, 'count': int(out_f.size), 'type': 'SCALAR'}
    gltf = {
        'asset': {'version': '2.0', 'generator': 'Tripo + JIU web-opt v5.6.6 (MeshLab decimate + WebP 1K)'},
        'scene': 0, 'scenes': [{'nodes': [0]}], 'nodes': [{'name': 'weapon_node', 'mesh': 0}],
        'meshes': [{'name': 'weapon', 'primitives': [{
            'mode': 4, 'material': 0, 'indices': 3,
            'attributes': {'POSITION': 0, 'NORMAL': 1, 'TEXCOORD_0': 2}}]}],
        'materials': [{'name': 'weapon_mat',
                       'pbrMetallicRoughness': {
                           'baseColorTexture': {'index': roles['base']},
                           'metallicRoughnessTexture': {'index': roles['mr']},
                           'metallicFactor': 1.0, 'roughnessFactor': 1.0},
                       'normalTexture': {'index': roles['normal'], 'scale': 1.0},
                       'doubleSided': False}],
        'textures': [{'source': i, 'sampler': 0} for i in range(len(imgs))],
        'samplers': [{'magFilter': 9729, 'minFilter': 9987, 'wrapS': 33071, 'wrapT': 33071}],
        'images': [{'name': im['name'], 'mimeType': im['mimeType'], 'bufferView': v_img[i]} for i, im in enumerate(imgs)],
        'accessors': [gw, gn, gu, gi],
        'bufferViews': views, 'buffers': [{'byteLength': len(binc_out)}],
    }
    jb = json.dumps(gltf, separators=(',', ':')).encode('utf-8')
    jb += b' ' * ((4 - len(jb) % 4) % 4)
    total = 12 + 8 + len(jb) + 8 + len(binc_out)
    out = b'glTF' + struct.pack('<II', 2, total)
    out += struct.pack('<I4s', len(jb), b'JSON') + jb
    out += struct.pack('<I4s', len(binc_out), b'BIN\x00') + binc_out
    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    with open(args.out, 'wb') as f:
        f.write(out)

    stats = {
        'source': args.src, 'source_bytes': src_bytes, 'source_tris': src_tris, 'source_verts': src_verts,
        'source_bounds': src_bounds,
        'out': args.out, 'out_bytes': total, 'tris': int(len(out_f)), 'verts': int(len(v2)),
        'bounds': {'min': [round(float(x), 4) for x in pos32.min(0)], 'max': [round(float(x), 4) for x in pos32.max(0)]},
        'geom_bytes': int(sum(bv['byteLength'] for k, bv in enumerate(views) if k not in v_img)),
        'textures': tex_report,
        'method': 'MeshLab texture-aware quadric decimation + WebP 1K + wedge split uint16',
        'elapsed_s': round(time.time() - t0, 2),
    }
    print(json.dumps(stats, ensure_ascii=False, indent=1))
    if args.stats:
        os.makedirs(os.path.dirname(args.stats), exist_ok=True)
        with open(args.stats, 'w', encoding='utf-8') as f:
            json.dump(stats, f, ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main()
