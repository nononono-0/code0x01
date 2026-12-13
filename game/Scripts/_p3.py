def run():
    g = G('NightWin')
    r = {}
    for f in ['ErrorOn', 'NightOver']:
        r[f] = call('find_node_types', graph=g, type_id_filter=f, context_pins=[])['returnValue'][:8]
    return r
