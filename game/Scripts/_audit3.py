def pins(gname, node):
    info = pins_of({'refPath': BPP + ':' + gname + '.' + node})
    lines = [str(info['type_id'])[:80]]
    for d in ('input_pins', 'output_pins'):
        for p in info[d]:
            c = ','.join(nm(q) for q in p['connected_pins'])
            if c or p['value']:
                lines.append(d[0] + ' ' + p['name'] + '=' + p['value'][:40] + ' <- ' + c)
    return lines


def run():
    out = {}
    # both timers in SetupNight: find by type
    g = G('SetupNight')
    timers = []
    for n in call('find_nodes', graph=g, title='')['returnValue']:
        info = pins_of(n)
        if 'SetTimer' in str(info['type_id']):
            timers.append(nm(n['refPath']))
    out['timer_ids'] = timers
    out['t0'] = pins('SetupNight', timers[0])
    out['t1'] = pins('SetupNight', timers[1])
    out['clear0'] = pins('NightWin', 'K2Node_CallFunction_0')
    out['clear1'] = pins('NightWin', 'K2Node_CallFunction_1')
    out['plus'] = pins('ResetNight', 'K2Node_PromotableOperator_1')
    out['get22'] = pins('SetupTermExtras', 'K2Node_VariableGet_22')
    out['collapse5'] = pins('CollapseAfters', 'K2Node_CallFunction_5')
    # false-photo branch: last set of LastPhotoId then
    g = G('TryCapture')
    for n in call('find_nodes', graph=g, title='')['returnValue']:
        info = pins_of(n)
        tid = str(info['type_id'])
        if tid.endswith('SetLastPhotoId'):
            out['photo_set_then'] = [nm(q) for p in info['output_pins'] if p['name'] == 'then' for q in p['connected_pins']]
        if '>=' in tid or tid.endswith(u'\u0411\u043e\u043b\u044c\u0448\u0435\u0438\u043b\u0438\u0440\u0430\u0432\u043d\u043e(>=)'):
            out['ge'] = [p['name'] + '=' + p['value'][:20] + ' ' + ','.join(nm(q) for q in p['connected_pins']) for p in info['input_pins']]
    return out
