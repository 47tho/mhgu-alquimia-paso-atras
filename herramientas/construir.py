"""Paso atrás y Tajo cargado de Gremio para la Espada y Escudo en estilo Alquimia (MHGU 1.4.0).

Identificación verificada en el ejecutable (tabla de Hunter Arts por estilo = [2,3,1,1,3,1]):
  arma w01 = Espada y Escudo (w00 es la Gran Espada)
  estilo _m0 = Gremio (plcmd_w01_guild)   _m4 = ALQUIMIA (plcmd_w01_kizuna)
  _m5 = Valor (plcmd_w01_tatsujin), NO Alquimia.

Cambios en w01_m4.arc (todo lo demás de Alquimia queda igual, barril incluido):
  1. Se añaden los comandos de Gremio que Alquimia no tiene: 025a (paso atrás: ataque
     especial + stick atrás) y 026a/027a/028a (soltar la carga). 024a ya existe.
  2. Tabla plcmd_w01_kizuna:
     - huecos de fin de ataque (1-5, 8-11): fila 025a con los fotogramas de Gremio, colocada
       DESPUÉS de cualquier comando propio de Alquimia del hueco, que conserva la prioridad
       (en los huecos 4 y 9 eso deja el paso atrás sin efecto, porque Alquimia encadena ahí
       sus propios ataques con B en cualquier dirección). Con --tambien-4-y-9 se coloca como
       en Gremio y el paso atrás gana a esos ataques solo con el stick hacia atrás.
     - hueco 21 (durante el paso atrás): filas de carga de Gremio.
     La guardia (hueco 23) no se toca.

Uso:
  python -I construir.py <...\\data\\romfs\\nativeNX\\arc\\player\\quest> <carpeta_salida> [--tambien-4-y-9]
"""
import os, struct, sys, zlib, hashlib, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import xfs

BS = chr(92)
ARC_GREMIO, TABLA_GREMIO = 'w01_m0.arc', 'plcmd_w01_guild'
ARC_ALQ, TABLA_ALQ = 'w01_m4.arc', 'plcmd_w01_kizuna'
PASO = 'plcmd_w01_0x0010_025a'
CARGA = ['plcmd_w01_0x0010_024a', 'plcmd_w01_0x0010_026a', 'plcmd_w01_0x0010_027a', 'plcmd_w01_0x0010_028a']
HUECOS_ATAQUE = [1, 2, 3, 4, 5, 8, 9, 10, 11]
HUECO_CARGA = 21


def read_arc(p):
    d = open(p, 'rb').read()
    assert d[:4] == b'ARC\0'
    ver, n = struct.unpack('<HH', d[4:8])
    out = []
    for i in range(n):
        e = d[12 + i * 0x50:12 + (i + 1) * 0x50]
        name = e[:64].split(b'\0')[0].decode('latin1')
        th, cs, ds, o = struct.unpack('<IIII', e[64:80])
        out.append([name, th, ds, d[o:o + cs]])
    return ver, out, d


def write_arc(ver, entries):
    n = len(entries)
    hdr = bytearray(b'ARC\0' + struct.pack('<HH', ver, n) + b'\0' * 4)
    data = bytearray()
    base = 0x8000
    assert 12 + n * 0x50 <= base
    for name, th, ds, blob in entries:
        nb = name.encode('latin1')
        assert len(nb) < 64
        hdr += nb + b'\0' * (64 - len(nb)) + struct.pack('<IIII', th, len(blob), ds, base + len(data))
        data += blob
    hdr += b'\0' * (base - len(hdr))
    return bytes(hdr) + bytes(data)


def short(name):
    return name.split(BS)[-1]


def rname(row):
    r = row.get('CmdBase')[0]
    return short(r[2]) if r else None


def rows_of(slot):
    cmds = slot.get('Command')
    assert len(cmds) == 1
    return cmds[0].get('mpArray')


def frames(row):
    return tuple(struct.unpack('<f', row.get(k)[0])[0] for k in ('PreFrame', 'StartFrame', 'EndFrame'))


def sig(row):
    return (rname(row), frames(row), row.get('Active')[0])


def construir(quest, tambien_4_y_9=False):
    _, g, _ = read_arc(os.path.join(quest, ARC_GREMIO))
    ver, a, a_bytes = read_arc(os.path.join(quest, ARC_ALQ))
    assert write_arc(ver, a) == a_bytes, 'el empaquetador no reproduce el ARC original'
    gf = {short(e[0]): e for e in g}
    af = {short(e[0]): e for e in a}
    graw = zlib.decompress(gf[TABLA_GREMIO][3])
    araw = zlib.decompress(af[TABLA_ALQ][3])
    gx, ax = xfs.Xfs(graw), xfs.Xfs(araw)
    assert gx.dump() == graw and ax.dump() == araw, 'XFS no reproduce el original'
    assert gx.defs == ax.defs
    gs = gx.root.get('TblList')[0].get('mpArray')
    as_ = ax.root.get('TblList')[0].get('mpArray')
    assert len(gs) == len(as_) == 62
    original = [[sig(r) for r in rows_of(s)] for s in as_]
    log = []

    for h in HUECOS_ATAQUE:
        grows = rows_of(gs[h])
        gnames = [rname(r) for r in grows]
        k = gnames.index(PASO)
        nuevo = grows[k]
        sucesores = set(gnames[k + 1:])
        dst = rows_of(as_[h])
        dnames = [rname(r) for r in dst]
        assert PASO not in dnames
        propias = [i for i, n in enumerate(dnames) if n not in gnames]      # comandos solo de Alquimia
        if tambien_4_y_9:
            # como en Gremio: justo detrás de los comandos que en Gremio lo preceden
            previos = set(gnames[:k])
            ult = max([i for i, n in enumerate(dnames) if n in previos] or [-1])
            pos = ult + 1
        else:
            # detrás de todo lo propio de Alquimia y antes del primer sucesor de Gremio
            limite = max(propias) if propias else -1
            cand = [i for i, n in enumerate(dnames) if n in sucesores and i > limite]
            pos = cand[0] if cand else len(dst)
        dst.insert(pos, nuevo)
        detras = [n for n in dnames[pos:]]
        log.append('hueco %2d: 025a %-11s pos %2d/%2d  propias de Alquimia: %s' % (
            h, '%g-%g-%g' % frames(nuevo), pos, len(dst) - 1,
            ','.join(dnames[i].replace('plcmd_w01_0x0010_', '') for i in propias) or '-'))

    gr = rows_of(gs[HUECO_CARGA])
    ar = rows_of(as_[HUECO_CARGA])
    antes = [rname(r) for r in ar]
    ar[:] = list(gr)
    log.append('hueco 21: %s  ->  %s' % (
        ','.join(n.replace('plcmd_', '') for n in antes), ','.join(rname(r).replace('plcmd_', '') for r in ar)))

    new = ax.dump()
    assert xfs.Xfs(new).dump() == new

    tab = list(af[TABLA_ALQ])
    tab[2] = (tab[2] & 0xE0000000) | len(new)
    tab[3] = zlib.compress(new, 9)
    entries = [list(e) for e in a if short(e[0]) != TABLA_ALQ]
    nuevos = [n for n in [PASO] + CARGA if n not in af]
    for n in nuevos:
        assert n in gf, n
        entries.append(list(gf[n]))
    entries.append(tab)                      # la tabla al final, como en el original
    return write_arc(ver, entries), original, log, gx, nuevos, tambien_4_y_9


def verificar(out_bytes, original, gx, tambien_4_y_9):
    p = os.path.join(tempfile.gettempdir(), 'w01_m4_verif.arc')
    open(p, 'wb').write(out_bytes)
    ver, e2, _ = read_arc(p)
    os.remove(p)
    names = {short(e[0]) for e in e2}
    for name, th, ds, blob in e2:
        assert len(zlib.decompress(blob)) == ds & 0x1FFFFFFF, name
    x = xfs.Xfs(zlib.decompress([e for e in e2 if short(e[0]) == TABLA_ALQ][0][3]))
    s2 = x.root.get('TblList')[0].get('mpArray')
    gs = gx.root.get('TblList')[0].get('mpArray')
    for h in range(62):
        now = [sig(r) for r in rows_of(s2[h])]
        if h in HUECOS_ATAQUE:
            assert [t for t in now if t[0] != PASO] == original[h], h        # Alquimia intacta y en orden
            gpaso = [sig(r) for r in rows_of(gs[h]) if rname(r) == PASO]
            assert [t for t in now if t[0] == PASO] == gpaso, h              # fotogramas de Gremio
            if not tambien_4_y_9:                                           # Alquimia conserva la prioridad
                gn = [sig(r)[0] for r in rows_of(gs[h])]
                ip = [t[0] for t in now].index(PASO)
                assert all(t[0] in gn or i < ip for i, t in enumerate(now)), h   # nada propio detrás
        elif h == HUECO_CARGA:
            assert now == [sig(r) for r in rows_of(gs[h])]
        else:
            assert now == original[h], h                                     # resto sin cambios
        for t in now:
            assert t[0] is None or t[0] in names, (h, t[0])
    return len(e2)


if __name__ == '__main__':
    quest, salida = sys.argv[1], sys.argv[2]
    t49 = '--tambien-4-y-9' in sys.argv[3:]
    out, original, log, gx, nuevos, t49 = construir(quest, t49)
    n = verificar(out, original, gx, t49)
    dst = os.path.join(salida, 'romfs', 'nativeNX', 'arc', 'player', 'quest')
    os.makedirs(dst, exist_ok=True)
    open(os.path.join(dst, ARC_ALQ), 'wb').write(out)
    print('\n'.join(log))
    print('comandos añadidos:', ', '.join(nuevos))
    print('OK %s: %d archivos en el ARC, sha1 %s' % (ARC_ALQ, n, hashlib.sha1(out).hexdigest()[:12]))
