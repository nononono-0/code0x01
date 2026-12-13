def run():
    out = {}
    out['g2'] = str(pins_of({'refPath': BPP + ':ApplyPrompt.K2Node_VariableGet_2'})['type_id'])
    out['g3'] = str(pins_of({'refPath': BPP + ':ApplyPrompt.K2Node_VariableGet_3'})['type_id'])
    graphs = call('list_graphs', blueprint=BP)['returnValue']
    names = [str(g['refPath']).split(':')[-1] for g in graphs]
    out['graph_names'] = names
    hits = []
    for g, name in zip(graphs, names):
        if not any(s in name for s in ('Setup', 'Event', 'Begin', 'Enter', 'Show', 'Night')):
            continue
        try:
            found = call('find_nodes', graph=g, title='SetupTermExtras')['returnValue']
        except Exception as e:
            hits.append(name + ' ERR')
            continue
        for n in found:
            if name != 'SetupTermExtras':
                hits.append(name + ' ' + nm(n['refPath']))
    out['callers'] = hits
    return out
