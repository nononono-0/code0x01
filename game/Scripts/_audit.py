def walk(gname, start_name):
    g = G(gname)
    nodes = call('find_nodes', graph=g, title='')['returnValue']
    by = {}
    for n in nodes:
        info = pins_of(n)
        by[nm(n['refPath'])] = info
    # find start
    start = None
    for k, info in by.items():
        if start_name in k:
            start = k
            break
    lines = []
    seen = set()
    cur = start
    guard = 0
    while cur and cur not in seen and guard < 40:
        seen.add(cur)
        guard += 1
        info = by[cur]
        bits = [cur + ' ' + str(info['type_id'])[:70]]
        for p in info['input_pins']:
            if p['name'] in ('execute', 'Exec'):
                continue
            if p['value']:
                bits.append(p['name'] + '=' + p['value'][:48])
        lines.append(' | '.join(bits))
        nxt = None
        for p in info['output_pins']:
            if p['name'] == 'then' and p['connected_pins']:
                nxt = nm(p['connected_pins'][0])
        cur = nxt
    return lines


def callers(fname):
    found = []
    graphs = call('list_graphs', blueprint=BP)['returnValue']
    for gr in graphs:
        gname = str(gr['refPath']).split(':')[-1]
        try:
            hits = call('find_nodes', graph=gr, title=fname)['returnValue']
        except Exception:
            continue
        for h in hits:
            if gname != fname:
                found.append(gname + ' ' + nm(h['refPath']))
    return found


def run():
    out = {}
    out['gen_chain'] = walk('GenerateCodes', 'FunctionEntry')
    out['deck_chain'] = walk('BuildDeck', 'FunctionEntry')
    out['reset_chain'] = walk('ResetNight', 'FunctionEntry')
    out['win_chain'] = walk('NightWin', 'FunctionEntry')
    out['apply_prompt'] = walk('ApplyPrompt', 'FunctionEntry')
    cdo = call('get_default_object', blueprint=BP)['returnValue']
    OT = 'editor_toolset.toolsets.object.ObjectTools.'
    props = execute_tool(OT + 'get_properties', json.dumps({'instance': cdo, 'properties': ['ClueIds', 'ClueCodes', 'NightLengthSeconds', 'StageIndex', 'ErrorCount', 'FalsePhotoCount']}))
    out['defaults'] = props['returnValue']
    out['prompt_callers'] = callers('ApplyPrompt')
    out['deck_callers'] = callers('BuildDeck')
    out['timers'] = callers('SetTimerbyFunctionName')
    return out
