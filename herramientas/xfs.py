"""Lector/escritor del XFS de MT Framework (MHGU), suficiente para las tablas plcmd.

Objeto:  u16 (clase<<1|1), u16 indice, u32 tamano (desde el propio campo de tamano)
Campo:   u32 cuenta, luego `cuenta` valores
Tipos:   1/2 objeto, 3 bool(1), 5 u16, 6 u32, 0x0a s32, 0x0c float, 0x80 recurso
         recurso = u8 marca, [clase\0, ruta\0] si marca != 0
"""
import struct


class Obj:
    def __init__(self, cls, fields):
        self.cls = cls          # indice de clase
        self.fields = fields    # lista de [nombre, [valores]]

    def get(self, name):
        for k, v in self.fields:
            if k == name: return v
        raise KeyError(name)


class Xfs:
    def __init__(self, data):
        d = self.raw = data
        assert d[:4] == b'XFS\0'
        self.ver, = struct.unpack('<I', d[4:8])
        self.h_unk = d[8:16]            # cuenta de objetos y reservado
        ncls, defsize = struct.unpack('<II', d[16:24])
        base = 24
        self.defs = d[base:base + defsize]
        offs = struct.unpack('<%dI' % ncls, d[base:base + 4 * ncls])
        self.classes = []
        for o in offs:
            p = base + o
            h, nf = struct.unpack('<II', d[p:p + 8]); p += 8
            fl = []
            for _ in range(nf):
                no, ty, flg, sz = struct.unpack('<IBBH', d[p:p + 8]); p += 0x28
                nm = d[base + no:d.index(b'\0', base + no)].decode()
                fl.append((nm, ty, flg, sz))
            self.classes.append((h, fl))
        self.pos = base + defsize
        self.root = self._obj()
        assert self.pos == len(d), (self.pos, len(d))

    def _obj(self):
        d = self.raw; p = self.pos
        ci, idx, size = struct.unpack('<HHI', d[p:p + 8])
        assert ci & 1, hex(ci)
        cls = ci >> 1; end = p + 4 + size; self.pos = p + 8
        fields = []
        for nm, ty, flg, sz in self.classes[cls][1]:
            cnt, = struct.unpack('<I', d[self.pos:self.pos + 4]); self.pos += 4
            vals = [self._val(ty, sz) for _ in range(cnt)]
            fields.append([nm, vals])
        assert self.pos == end, (cls, self.pos, end)
        return Obj(cls, fields)

    def _val(self, ty, sz):
        d = self.raw; p = self.pos
        if ty in (1, 2): return self._obj()
        if ty == 0x80:
            m = d[p]; self.pos += 1
            if not m: return None
            a = d.index(b'\0', self.pos); c = d[self.pos:a].decode(); self.pos = a + 1
            b = d.index(b'\0', self.pos); r = d[self.pos:b].decode(); self.pos = b + 1
            return (m, c, r)
        self.pos += sz
        return bytes(d[p:p + sz])

    # ----------------------------------------------------------- writer
    def dump(self):
        self._n = 0
        body = self._wobj(self.root)
        h = bytearray(self.raw[:24 + len(self.defs)])
        h[8:12] = struct.pack('<I', self._n)    # numero de objetos
        return bytes(h) + body

    def _wobj(self, o):
        idx = self._n; self._n += 1
        out = bytearray()
        for (nm, ty, flg, sz), (_, vals) in zip(self.classes[o.cls][1], o.fields):
            out += struct.pack('<I', len(vals))
            for v in vals:
                if ty in (1, 2): out += self._wobj(v)
                elif ty == 0x80:
                    if v is None: out += b'\0'
                    else: out += bytes([v[0]]) + v[1].encode() + b'\0' + v[2].encode() + b'\0'
                else:
                    assert len(v) == sz; out += v
        return struct.pack('<HHI', o.cls << 1 | 1, idx, len(out) + 4) + out
