def nid(gname, node):
    return {'refPath': BPP + ':' + gname + '.' + node}


def run():
    out = {}
    g = G('SetupNight')
    nodes = call('find_nodes', graph=g, title='')['returnValue']
    nxt = {}
    entry = None
    for n in nodes:
        name = nm(n['refPath'])
        info = pins_of(n)
        if 'FunctionEntry' in name:
            entry = name
        for p in info['output_pins']:
            if p['name'] in ('then', 'else', 'Completed', 'LoopBody') and p['connected_pins']:
                nxt.setdefault(name, []).extend(nm(q) for q in p['connected_pins'])
    seen = set()
    stack = [entry]
    while stack:
        cur = stack.pop()
        if cur in seen:
            continue
        seen.add(cur)
        stack.extend(nxt.get(cur, []))
    out['timer_reached'] = 'K2Node_CallFunction_155' in seen and 'K2Node_CallFunction_156' in seen
    out['entry_reaches'] = len(seen)
    # false photo continuation
    out['set_then'] = []
    info = pins_of(nid('TryCapture', 'K2Node_VariableSet_0'))
    for p in info['output_pins']:
        if p['name'] == 'then':
            out['set_then'] = [nm(q) for q in p['connected_pins']]
    info = pins_of(nid('TryCapture', 'K2Node_CallFunction_0'))
    out['log_type'] = str(info['type_id'])[-20:]
    for p in info['output_pins']:
        if p['name'] == 'then':
            out['log_then'] = [nm(q) for q in p['connected_pins']]
    # win: owning player and viewport target
    info = pins_of(nid('NightWin', 'K2Node_CreateWidget_0'))
    out['cw'] = [(p['name'], [nm(q) for q in p['connected_pins']]) for p in info['input_pins'] if p['name'] in ('OwningPlayer', 'Class')]
    # wire timer object
    pc = None
    for n in call('find_nodes', graph=G('NightWin'), title='')['returnValue']:
        info = pins_of(n)
        if str(info['type_id']).endswith('GetPlayerCharacter'):
            pc = n
            break
    c0 = nid('NightWin', 'K2Node_CallFunction_0')
    c1 = nid('NightWin', 'K2Node_CallFunction_1')
    link(pc, 'ReturnValue', c0, 'Object')
    link(pc, 'ReturnValue', c1, 'Object')
    out['wired'] = nm(pc['refPath'])
    return out
