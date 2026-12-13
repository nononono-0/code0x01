def nm(q):
    s = str(q)
    i = s.rfind('.K2Node')
    if i < 0:
        return s[-50:]
    t = s[i + 1:]
    for ch in ("'", '"', '}', ' '):
        t = t.split(ch)[0]
    return t


def run():
    out = {}
    for gn in GRAPHS:
        g = G(gn)
        lines = []
        for n in call('find_nodes', graph=g, title='')['returnValue']:
            info = pins_of(n)
            title = str(info['title']) if 'title' in info else ''
            lines.append(nm(n['refPath'] if 'refPath' in n else n) + ' ' + title[:60])
            for d in ('input_pins', 'output_pins'):
                for p in info[d]:
                    c = [nm(q) for q in p['connected_pins']]
                    if p['value'] or c:
                        lines.append('  %s %s=%s %s' % ('i' if d == 'input_pins' else 'o', p['name'], p['value'][:50], ','.join(c)))
        out[gn] = '\n'.join(lines)
    return out
