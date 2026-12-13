PLUS = u'\u0423\u0442\u0438\u043b\u0438\u0442\u044b|\u041e\u043f\u0435\u0440\u0430\u0442\u043e\u0440\u044b|\u041f\u0440\u0438\u0431\u0430\u0432\u0438\u0442\u044c'
DISABLE_INPUT = u'\u0412\u0432\u043e\u0434|DisableInput'
IGN_MOVE = u'\u0412\u0432\u043e\u0434|SetIgnoreMoveInput'
IGN_LOOK = u'\u0412\u0432\u043e\u0434|SetIgnoreLookInput'


def wipe(g):
    ent = entry(g)
    for n in call('find_nodes', graph=g, title='')['returnValue']:
        if n['refPath'] != ent['refPath']:
            call('delete_node', node=n)
    return ent


def build_reset():
    g = G('ResetNight')
    ent = wipe(g)
    ec = setvar(g, 'ErrorCount', 200, 0)
    gv = getvar(g, 'ErrorCount', 0, 150)
    pl = mk(g, PLUS, 100, 150)
    link(gv, 'ErrorCount', pl, 'A')
    val(pl, 'B', 1)
    link(pl, 'ReturnValue', ec, 'ErrorCount')
    lc = fn(g, 'LogCounters', 450, 0)
    lp = setvar(g, 'LastPhoto', 700, 0)
    li = setvar(g, 'LastPhotoId', 950, 0)
    bd = fn(g, 'BuildDeck', 1200, 0)
    cb = setvar(g, 'CodeBuffer', 1450, 0)
    eo = setvar(g, 'bErrorOn', 1700, 0)
    val(eo, 'bErrorOn', 'true')
    ap = fn(g, 'ApplyPrompt', 1950, 0)
    ae = fn(g, 'ApplyError', 2200, 0)
    ab = fn(g, 'ApplyCodeBuffer', 2450, 0)
    br = mk(g, BRANCH, 2700, 0)
    pw = getvar(g, 'PhotoPanelWidget', 2500, 150)
    iv = mk(g, WIDGET_ISVIS, 2600, 150)
    link(pw, 'PhotoPanelWidget', iv, 'self')
    link(iv, 'ReturnValue', br, 'Condition')
    sp = fn(g, 'ShowPhotoPanel', 2950, 0)
    seq([ent, ec, lc, lp, li, bd, cb, eo, ap, ae, ab, br])
    link(br, 'then', sp, 'execute')
    return 'reset ok'


def build_win():
    g = G('NightWin')
    ent = wipe(g)
    no = setvar(g, 'bNightOver', 200, 0)
    val(no, 'bNightOver', 'true')
    t1 = mk(g, CLEAR_TIMER, 450, 0)
    val(t1, 'FunctionName', 'TickNight')
    t2 = mk(g, CLEAR_TIMER, 700, 0)
    val(t2, 'FunctionName', 'NightDefeat')
    pc = mk(g, GETPC, 450, 300)
    ch = mk(g, GETPCH, 450, 450)
    cw = mk(g, CREATE_WIDGET, 950, 0)
    val(cw, 'Class', '/Game/UI/WBP_NightWin.WBP_NightWin_C')
    link(pc, 'ReturnValue', cw, 'OwningPlayer')
    av = mk(g, ADD_VIEWPORT, 1200, 0)
    link(cw, 'ReturnValue', av, 'self')
    val(av, 'ZOrder', 100)
    di = mk(g, DISABLE_INPUT, 1450, 0)
    link(ch, 'ReturnValue', di, 'self')
    link(pc, 'ReturnValue', di, 'PlayerController')
    im = mk(g, IGN_MOVE, 1700, 0)
    link(pc, 'ReturnValue', im, 'self')
    val(im, 'bNewMoveInput', 'true')
    il = mk(g, IGN_LOOK, 1950, 0)
    link(pc, 'ReturnValue', il, 'self')
    val(il, 'bNewLookInput', 'true')
    seq([ent, no, t1, t2, cw, av, di, im, il])
    return 'win ok'


def run():
    out = {}
    for f in (build_reset, build_win):
        try:
            out[f.__name__] = f()
        except Exception as e:
            out[f.__name__] = 'ERR ' + str(e)[:500]
    return out
