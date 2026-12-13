def detail(gname, node):
    info = pins_of({'refPath': BPP + ':' + gname + '.' + node})
    lines = [str(info['type_id'])]
    for d in ('input_pins', 'output_pins'):
        for p in info[d]:
            c = ','.join(nm(q) for q in p['connected_pins'])
            if c or p['value']:
                lines.append(d[0] + ' ' + p['name'] + '=' + str(p['value'])[:50] + ' ' + c)
    return lines


def run():
    out = {}
    out['obj'] = detail('SetupNight', 'K2Node_CallFunction_107')
    out['branch'] = detail('TryCapture', 'K2Node_IfThenElse_1')
    out['cget'] = detail('CollapseAfters', 'K2Node_VariableGet_5')
    # what does the false-photo true path call
    out['sv'] = detail('TryCapture', 'K2Node_VariableSet_15') if False else ''
    g = G('TryCapture')
    sets = []
    for n in call('find_nodes', graph=g, title='')['returnValue']:
        info = pins_of(n)
        tid = str(info['type_id'])
        if 'FalsePhoto' in tid or tid.endswith('LogCounters'):
            sets.append(nm(n['refPath']) + ' ' + tid[-30:])
    out['false_nodes'] = sets
    return out
