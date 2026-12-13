def run():
    out = {}
    info = pins_of({'refPath': BPP + ':ApplyPrompt.K2Node_VariableGet_4'})
    out['get4'] = str(info['type_id'])
    info = pins_of({'refPath': BPP + ':ApplyPrompt.K2Node_GetArrayItem_1'})
    bits = []
    for p in info['input_pins']:
        bits.append(p['name'] + '=' + ','.join(nm(q) for q in p['connected_pins']))
    out['deckget'] = bits
    names = []
    for n in call('find_nodes', graph=G('SetupNight'), title='')['returnValue']:
        tid = str(pins_of(n)['type_id'])
        if any(s in tid for s in ('Setup', 'Term', 'Hint', 'Prompt', 'Begin', 'Desk')):
            names.append(nm(n['refPath']) + ' ' + tid[-40:])
    out['setup_hits'] = names
    return out
