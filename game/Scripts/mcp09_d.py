PLUS = u'\u0423\u0442\u0438\u043b\u0438\u0442\u044b|\u041e\u043f\u0435\u0440\u0430\u0442\u043e\u0440\u044b|\u041f\u0440\u0438\u0431\u0430\u0432\u0438\u0442\u044c'


def N(gname, node):
    return {'refPath': BPP + ':' + gname + '.' + node}


def edit_setup_night():
    g = G('SetupNight')
    call('delete_node', node=N('SetupNight', 'K2Node_CallFunction_0'))
    call('delete_node', node=N('SetupNight', 'K2Node_CallFunction_1'))
    bd = fn(g, 'BuildDeck', 300, 0)
    link(N('SetupNight', 'K2Node_FunctionEntry_0'), 'then', bd, 'execute')
    link(bd, 'then', N('SetupNight', 'K2Node_CreateWidget_54'), 'execute')
    return 'setup ok'


def edit_capture():
    g = G('TryCapture')
    vs14 = N('TryCapture', 'K2Node_VariableSet_14')
    cf45 = N('TryCapture', 'K2Node_CallFunction_45')
    find = N('TryCapture', 'K2Node_CallArrayFunction_0')
    ge = mk(g, OP_GE, 6000, 900)
    link(find, 'ReturnValue', ge, 'A')
    val(ge, 'B', 5)
    br = mk(g, BRANCH, 6200, 900)
    link(ge, 'ReturnValue', br, 'Condition')
    gv = getvar(g, 'FalsePhotoCount', 6200, 1050)
    pl = mk(g, PLUS, 6350, 1050)
    link(gv, 'FalsePhotoCount', pl, 'A')
    val(pl, 'B', 1)
    sv = setvar(g, 'FalsePhotoCount', 6500, 900)
    link(pl, 'ReturnValue', sv, 'FalsePhotoCount')
    lc = fn(g, 'LogCounters', 6750, 900)
    link(vs14, 'then', br, 'execute')
    link(br, 'then', sv, 'execute')
    link(sv, 'then', lc, 'execute')
    link(lc, 'then', cf45, 'execute')
    link(br, 'else', cf45, 'execute')
    return 'capture ok'


def run():
    out = {}
    for f in (edit_setup_night, edit_capture):
        try:
            out[f.__name__] = f()
        except Exception as e:
            out[f.__name__] = 'ERR ' + str(e)[:600]
    return out
