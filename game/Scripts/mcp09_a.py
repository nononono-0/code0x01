TOSTR_INT = STR + 'ToString(Integer)'
TOSTR_NAME = STR + 'ToString(Name)'
GETCOPY = ARR + u'\u041f\u043e\u043b\u0443\u0447\u0438\u0442\u044c(\u043a\u043e\u043f\u0438\u044f)'


def append4(g, x, y):
    a = mk(g, STR + 'Append', x, y)
    call('add_node_pin', node=a)
    call('add_node_pin', node=a)
    return a


def wipe(g):
    ent = entry(g)
    for n in call('find_nodes', graph=g, title='')['returnValue']:
        if n['refPath'] != ent['refPath']:
            call('delete_node', node=n)
    return ent


def build_counters():
    g = G('LogCounters')
    ent = wipe(g)
    ap = append4(g, 200, 200)
    val(ap, 'A', 'CODE0X01 COUNTERS errors=')
    val(ap, 'C', ' false=')
    ts1 = mk(g, TOSTR_INT, 0, 300)
    ts2 = mk(g, TOSTR_INT, 0, 400)
    v1 = getvar(g, 'ErrorCount', -200, 300)
    v2 = getvar(g, 'FalsePhotoCount', -200, 400)
    link(v1, 'ErrorCount', ts1, 'InInt')
    link(v2, 'FalsePhotoCount', ts2, 'InInt')
    link(ts1, 'ReturnValue', ap, 'B')
    link(ts2, 'ReturnValue', ap, 'D')
    pr = mk(g, PRINT, 450, 0)
    link(ap, 'ReturnValue', pr, 'InString')
    link(ent, 'then', pr, 'execute')
    return 'counters ok'


def build_logdeck():
    g = G('LogDeck')
    ent = wipe(g)
    f1 = mk(g, 'Utilities|FlowControl|ForLoop', 200, 0)
    val(f1, 'FirstIndex', 0)
    val(f1, 'LastIndex', 4)
    link(ent, 'then', f1, 'execute')
    f2 = mk(g, 'Utilities|FlowControl|ForLoop', 200, 500)
    val(f2, 'FirstIndex', 0)
    val(f2, 'LastIndex', 8)
    link(f1, 'Completed', f2, 'execute')
    # loop 1: DECK i id
    a1 = append4(g, 700, 100)
    val(a1, 'A', 'CODE0X01 DECK ')
    val(a1, 'C', ' ')
    ti = mk(g, TOSTR_INT, 500, 150)
    link(f1, 'Index', ti, 'InInt')
    link(ti, 'ReturnValue', a1, 'B')
    d = getvar(g, 'DeckIds', 300, 250)
    gt = mk(g, GETCOPY, 500, 250)
    link(d, 'DeckIds', gt, 'Array')
    link(f1, 'Index', gt, 'Dimension 1')
    tn = mk(g, TOSTR_NAME, 650, 250)
    link(gt, 'Output', tn, 'InName')
    link(tn, 'ReturnValue', a1, 'D')
    p1 = mk(g, PRINT, 900, 0)
    link(a1, 'ReturnValue', p1, 'InString')
    link(f1, 'LoopBody', p1, 'execute')
    # loop 2: CODE id code
    a2 = append4(g, 700, 600)
    val(a2, 'A', 'CODE0X01 CODE ')
    val(a2, 'C', ' ')
    ci = getvar(g, 'ClueIds', 300, 700)
    cc = getvar(g, 'ClueCodes', 300, 800)
    g1 = mk(g, GETCOPY, 500, 700)
    g2 = mk(g, GETCOPY, 500, 800)
    link(ci, 'ClueIds', g1, 'Array')
    link(cc, 'ClueCodes', g2, 'Array')
    link(f2, 'Index', g1, 'Dimension 1')
    link(f2, 'Index', g2, 'Dimension 1')
    tn2 = mk(g, TOSTR_NAME, 650, 700)
    link(g1, 'Output', tn2, 'InName')
    link(tn2, 'ReturnValue', a2, 'B')
    link(g2, 'Output', a2, 'D')
    p2 = mk(g, PRINT, 900, 500)
    link(a2, 'ReturnValue', p2, 'InString')
    link(f2, 'LoopBody', p2, 'execute')
    return 'logdeck ok'


def build_deck():
    g = G('BuildDeck')
    ent = wipe(g)
    clr = mk(g, ARR + 'Clear', 200, 0)
    d0 = getvar(g, 'DeckIds', 0, 100)
    link(d0, 'DeckIds', clr, 'TargetArray')
    chain = [ent, clr]
    x = 450
    for nm in ['vhs', 'radio', 'frame', 'kettle']:
        ad = mk(g, ARR + 'Add', x, 0)
        dv = getvar(g, 'DeckIds', x - 200, 100)
        link(dv, 'DeckIds', ad, 'TargetArray')
        val(ad, 'NewItem', nm)
        chain.append(ad)
        x += 300
    sh = mk(g, ARR + 'Shuffle', x, 0)
    dv = getvar(g, 'DeckIds', x - 200, 100)
    link(dv, 'DeckIds', sh, 'TargetArray')
    chain.append(sh)
    x += 300
    ad = mk(g, ARR + 'Add', x, 0)
    dv = getvar(g, 'DeckIds', x - 200, 100)
    link(dv, 'DeckIds', ad, 'TargetArray')
    val(ad, 'NewItem', 'silhouette')
    chain.append(ad)
    x += 300
    gc = fn(g, 'GenerateCodes', x, 0)
    chain.append(gc)
    x += 300
    si = setvar(g, 'StageIndex', x, 0)
    val(si, 'StageIndex', 0)
    chain.append(si)
    x += 300
    us = fn(g, 'UpdateStage', x, 0)
    chain.append(us)
    x += 300
    ld = fn(g, 'LogDeck', x, 0)
    chain.append(ld)
    seq(chain)
    return 'deck ok'


def run():
    out = {}
    for f in (build_counters, build_logdeck, build_deck):
        try:
            out[f.__name__] = f()
        except Exception as e:
            out[f.__name__] = 'ERR ' + str(e)[:400]
    return out
