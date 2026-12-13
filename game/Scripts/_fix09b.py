def run():
    g = G('SetupNight')
    nodes = call('find_nodes', graph=g, title='')['returnValue']
    nxt = {}
    entry = None
    types = {}
    for n in nodes:
        name = nm(n['refPath'])
        info = pins_of(n)
        types[name] = str(info['type_id'])
        if 'FunctionEntry' in name:
            entry = name
        for p in info['output_pins']:
            if p['connected_pins'] and p['name'] in ('then', 'else'):
                nxt.setdefault(name, []).extend(nm(q) for q in p['connected_pins'])
    seen = set()
    stack = [entry]
    while stack:
        cur = stack.pop()
        if cur in seen:
            continue
        seen.add(cur)
        stack.extend(nxt.get(cur, []))
    want = [k for k, t in types.items() if 'SetupTerm' in t or 'ShowTerminal' in t or 'ApplyPrompt' in t or 'ApplyError' in t]
    out = {'wanted': [k + ' ' + types[k][-24:] + ' reached=' + str(k in seen) for k in want]}
    # reset clears
    clears = {}
    for node, label in (('K2Node_VariableSet_5', 'photo'), ('K2Node_VariableSet_6', 'id'), ('K2Node_VariableSet_7', 'buffer')):
        info = pins_of({'refPath': BPP + ':ResetNight.' + node})
        for p in info['input_pins']:
            if p['name'] != 'execute':
                clears[label] = p['name'] + ' links=' + str(len(p['connected_pins'])) + ' val=' + str(p['value'])[:20]
    out['clears'] = clears
    info = pins_of({'refPath': BPP + ':ApplyPrompt.K2Node_CallArrayFunction_0'})
    out['find'] = str(info['type_id'])[-16:]
    for p in info['input_pins']:
        out['find_' + p['name']] = [nm(q) for q in p['connected_pins']]
    # confirm timer objects now linked
    info = pins_of({'refPath': BPP + ':NightWin.K2Node_CallFunction_0'})
    for p in info['input_pins']:
        if p['name'] == 'Object':
            out['clear_obj'] = [nm(q) for q in p['connected_pins']]
    return out
