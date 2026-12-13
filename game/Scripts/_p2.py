def names(n, out=False):
    return [x['name'] + ':' + str(x)[:90] for x in pins_of(n)['output_pins' if out else 'input_pins']]


def run():
    g = G('LogCounters')
    out = {}
    try:
        out['plusids'] = [t for t in call('find_node_types', graph=g, type_id_filter=u'\u041e\u043f\u0435\u0440\u0430\u0442\u043e\u0440\u044b|', context_pins=[])['returnValue']][:40]
    except Exception as e:
        out['plusids'] = str(e)[:200]
    steps = [
        ('append', lambda: names(mk(g, STR + 'Append'))),
        ('print', lambda: names(mk(g, PRINT))),
        ('for', lambda: (lambda f: names(f) + ['--'] + names(f, True))(mk(g, 'Utilities|FlowControl|ForLoop'))),
        ('tsn', lambda: names(mk(g, STR + 'ToString(Name)'))),
        ('get', lambda: (lambda f: names(f) + ['--'] + names(f, True))(mk(g, ARR + u'\u041f\u043e\u043b\u0443\u0447\u0438\u0442\u044c(\u043a\u043e\u043f\u0438\u044f)'))),
        ('eq', lambda: names(mk(g, INT_EQ))),
        ('ge', lambda: names(mk(g, OP_GE))),
        ('cw', lambda: (lambda f: names(f) + ['--'] + names(f, True))(mk(g, CREATE_WIDGET))),
        ('ct', lambda: names(mk(g, CLEAR_TIMER))),
    ]
    for k, f in steps:
        try:
            out[k] = f()
        except Exception as e:
            out[k] = 'ERR ' + str(e)[:150]
    return out

