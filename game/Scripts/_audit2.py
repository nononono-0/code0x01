def nm(q):
    s = str(q)
    i = s.rfind('.K2Node')
    if i < 0:
        return s[-40:]
    t = s[i + 1:]
    for ch in ("'", '"', '}', ' '):
        t = t.split(ch)[0]
    return t


def links(gname, node, pinname):
    info = pins_of(N(gname, node))
    acc = []
    for d in ('input_pins', 'output_pins'):
        for p in info[d]:
            if p['name'] == pinname:
                acc.append(d[0] + ':' + ','.join(nm(q) for q in p['connected_pins']) + ' val=' + p['value'][:30])
    return acc


def N(gname, node):
    return {'refPath': BPP + ':' + gname + '.' + node}


def run():
    out = {}
    out['err_in'] = links('ResetNight', 'K2Node_VariableSet_4', 'ErrorCount')
    out['photo_branch'] = links('ResetNight', 'K2Node_IfThenElse_0', 'Condition')
    out['prompt_idx'] = links('ApplyPrompt', 'K2Node_GetArrayItem_0', 'Dimension 1')
    out['after4'] = links('SetupTermExtras', 'K2Node_CallArrayFunction_11', 'NewItem')
    out['collapse_tail'] = links('CollapseAfters', 'K2Node_CallFunction_4', 'then')
    g = G('TryCapture')
    out['self_type'] = ''
    for n in call('find_nodes', graph=g, title='')['returnValue']:
        if 'K2Node_Self' in n['refPath']:
            out['self_type'] = pins_of(n)['type_id']
            break
    # where timers are armed
    out['functions'] = [str(x)[-40:] for x in call('list_functions', blueprint=BP)['returnValue']]
    hits = []
    for gname in ('SetupNight', 'EventGraph', 'TickNight'):
        gr = G(gname)
        try:
            nodes = call('find_nodes', graph=gr, title='')['returnValue']
        except Exception as e:
            hits.append(gname + ' ERR ' + str(e)[:80])
            continue
        for n in nodes:
            info = pins_of(n)
            tid = str(info['type_id'])
            if 'Timer' in tid or 'Таймер' in tid or 'таймер' in tid:
                vals = [p['name'] + '=' + p['value'][:40] for p in info['input_pins'] if p['value']]
                hits.append(gname + ' ' + tid[:70] + ' ' + ' '.join(vals))
    out['timer_nodes'] = hits
    return out
