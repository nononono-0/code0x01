FINDITEM = ARR + 'FindItem'
GETCOPY = ARR + u'\u041f\u043e\u043b\u0443\u0447\u0438\u0442\u044c(\u043a\u043e\u043f\u0438\u044f)'


def N(gname, node):
    return {'refPath': BPP + ':' + gname + '.' + node}


def edit_commit():
    g = G('CommitCode')
    # else branch (wrong code) -> ResetNight
    for nd in ('K2Node_VariableSet_5', 'K2Node_CallFunction_20', 'K2Node_CallFunction_21'):
        call('delete_node', node=N('CommitCode', nd))
    ife = N('CommitCode', 'K2Node_IfThenElse_7')
    rn = fn(g, 'ResetNight', 1800, 150)
    link(ife, 'else', rn, 'execute')
    # win check after StageIndex+1
    vs0 = N('CommitCode', 'K2Node_VariableSet_0')
    vs1 = N('CommitCode', 'K2Node_VariableSet_1')
    br = mk(g, BRANCH, 520, 820)
    gi = getvar(g, 'StageIndex', 300, 1000)
    eq = mk(g, INT_EQ, 420, 1000)
    link(gi, 'StageIndex', eq, 'A')
    val(eq, 'B', 5)
    link(eq, 'ReturnValue', br, 'Condition')
    nw = fn(g, 'NightWin', 700, 780)
    link(vs0, 'then', br, 'execute')
    link(br, 'then', nw, 'execute')
    link(br, 'else', vs1, 'execute')
    return 'commit ok'


def edit_apply_prompt():
    g = G('ApplyPrompt')
    gai = N('ApplyPrompt', 'K2Node_GetArrayItem_0')
    d = getvar(g, 'DeckIds', 0, 300)
    gt = mk(g, GETCOPY, 200, 300)
    link(d, 'DeckIds', gt, 'Array')
    si = getvar(g, 'StageIndex', 0, 420)
    link(si, 'StageIndex', gt, 'Dimension 1')
    c = getvar(g, 'ClueIds', 200, 450)
    fi = mk(g, FINDITEM, 450, 330)
    link(c, 'ClueIds', fi, 'TargetArray')
    link(gt, 'Output', fi, 'ItemToFind')
    link(fi, 'ReturnValue', gai, 'Dimension 1')
    return 'prompt ok'


def edit_term_extras():
    g = G('SetupTermExtras')
    cf16 = N('SetupTermExtras', 'K2Node_CallFunction_16')
    caf0 = N('SetupTermExtras', 'K2Node_CallArrayFunction_0')
    pc = N('SetupTermExtras', 'K2Node_CallFunction_0')
    cw = mk(g, CREATE_WIDGET, 3800, 0)
    val(cw, 'Class', '/Game/UI/WBP_TermAfter4.WBP_TermAfter4_C')
    link(pc, 'ReturnValue', cw, 'OwningPlayer')
    sv = setvar(g, 'TermAfter4', 4050, 0)
    link(cw, 'ReturnValue', sv, 'TermAfter4')
    av = mk(g, ADD_VIEWPORT, 4300, 0)
    link(cw, 'ReturnValue', av, 'self')
    val(av, 'ZOrder', 0)
    vis = mk(g, WIDGET_VIS, 4550, 0)
    link(cw, 'ReturnValue', vis, 'self')
    val(vis, 'InVisibility', 'Collapsed')
    link(cf16, 'then', cw, 'execute')
    seq([cw, sv, av, vis])
    link(vis, 'then', caf0, 'execute')
    # AfterWidgets: slot 4 -> TermAfter4, slot 5 -> TermBlank
    call('delete_node', node=N('SetupTermExtras', 'K2Node_VariableGet_21'))
    a4 = getvar(g, 'TermAfter4', 3000, 1500)
    caf11 = N('SetupTermExtras', 'K2Node_CallArrayFunction_11')
    link(a4, 'TermAfter4', caf11, 'NewItem')
    aw = getvar(g, 'AfterWidgets', 3200, 1500)
    bl = getvar(g, 'TermBlank', 3200, 1620)
    ad = mk(g, ARR + 'Add', 3450, 1500)
    link(aw, 'AfterWidgets', ad, 'TargetArray')
    link(bl, 'TermBlank', ad, 'NewItem')
    link(caf11, 'then', ad, 'execute')
    return 'extras ok'


def edit_collapse_after():
    g = G('CollapseAfters')
    cf4 = N('CollapseAfters', 'K2Node_CallFunction_4')
    t4 = getvar(g, 'TermAfter4', 900, 300)
    vis = mk(g, WIDGET_VIS, 1100, 300)
    link(t4, 'TermAfter4', vis, 'self')
    val(vis, 'InVisibility', 'Collapsed')
    link(cf4, 'then', vis, 'execute')
    return 'collapse ok'


def run():
    out = {}
    for f in (edit_commit, edit_apply_prompt, edit_term_extras, edit_collapse_after):
        try:
            out[f.__name__] = f()
        except Exception as e:
            out[f.__name__] = 'ERR ' + str(e)[:600]
    return out
