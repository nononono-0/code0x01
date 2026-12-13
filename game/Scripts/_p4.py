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
    g = G('SetupNight')
    out = {}
    for t in ['GenerateCodes', 'UpdateStage']:
        ls = []
        for n in call('find_nodes', graph=g, title=t)['returnValue']:
            info = pins_of(n)
            ls.append(nm(n['refPath']))
            for d in ('input_pins', 'output_pins'):
                for p in info[d]:
                    c = [nm(q) for q in p['connected_pins']]
                    if p['value'] or c:
                        ls.append('  %s %s=%s %s' % (d[0], p['name'], p['value'][:30], ','.join(c)))
        out[t] = ls
    return out
