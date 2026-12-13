# Helpers for slice 09. Run inside ProgrammaticToolset.execute_tool_script (sandbox: json only).
# Gameplay stays Blueprint; this only wires nodes through the editor MCP tools.
import json

BT = 'editor_toolset.toolsets.blueprint.BlueprintTools.'
BPP = '/Game/FirstPerson/Blueprints/BP_FirstPersonCharacter.BP_FirstPersonCharacter'
BP = {'refPath': BPP}

VAR_GET = u'\u041f\u0435\u0440\u0435\u043c\u0435\u043d\u043d\u044b\u0435|\u041f\u043e\u0443\u043c\u043e\u043b\u0447\u0430\u043d\u0438\u044e|\u041f\u043e\u043b\u0443\u0447\u0438\u0442\u044c'
VAR_SET = u'\u041f\u0435\u0440\u0435\u043c\u0435\u043d\u043d\u044b\u0435|\u041f\u043e\u0443\u043c\u043e\u043b\u0447\u0430\u043d\u0438\u044e|\u0417\u0430\u0434\u0430\u0442\u044c'
FN_CALL = u'\u0412\u044b\u0437\u0432\u0430\u0442\u044c\u0444\u0443\u043d\u043a\u0446\u0438\u044e|'
ARR = u'\u0423\u0442\u0438\u043b\u0438\u0442\u044b|\u041c\u0430\u0441\u0441\u0438\u0432|'
BRANCH = u'\u0423\u0442\u0438\u043b\u0438\u0442\u044b|\u041a\u043e\u043d\u0442\u0440\u043e\u043b\u044c\u0438\u0441\u043f\u043e\u043b\u043d\u0435\u043d\u0438\u044f|\u041e\u0442\u0432\u0435\u0442\u0432\u043b\u0435\u043d\u0438\u0435'
STR = u'\u0423\u0442\u0438\u043b\u0438\u0442\u044b|\u0421\u0442\u0440\u043e\u043a\u0430|'
PRINT = u'\u0420\u0430\u0437\u0440\u0430\u0431\u043e\u0442\u043a\u0430|PrintString'
INT_PLUS = u'\u041c\u0430\u0442\u0435\u043c\u0430\u0442\u0438\u043a\u0430|\u0426\u0435\u043b\u043e\u0435\u0447\u0438\u0441\u043b\u043e|int+int'
INT_EQ = u'\u0423\u0442\u0438\u043b\u0438\u0442\u044b|\u041e\u043f\u0435\u0440\u0430\u0442\u043e\u0440\u044b|\u0420\u0430\u0432\u043d\u043e(==)'
OP_GE = u'\u0423\u0442\u0438\u043b\u0438\u0442\u044b|\u041e\u043f\u0435\u0440\u0430\u0442\u043e\u0440\u044b|\u0411\u043e\u043b\u044c\u0448\u0435\u0438\u043b\u0438\u0440\u0430\u0432\u043d\u043e(>=)'
GETPC = u'\u0418\u0433\u0440\u0430|GetPlayerController'
GETPCH = u'\u0418\u0433\u0440\u0430|GetPlayerCharacter'
WIDGET_VIS = u'\u0412\u0438\u0434\u0436\u0435\u0442|SetVisibility'
WIDGET_ISVIS = u'\u0412\u0438\u0434\u0436\u0435\u0442|IsVisible'
ADD_VIEWPORT = u'\u0418\u043d\u0442\u0435\u0440\u0444\u0435\u0439\u0441|\u041e\u043a\u043d\u043e\u043f\u0440\u043e\u0441\u043c\u043e\u0442\u0440\u0430|AddtoViewport'
CREATE_WIDGET = u'\u041f\u043e\u043b\u044c\u0437\u043e\u0432\u0430\u0442\u0435\u043b\u044c\u0441\u043a\u0438\u0439\u0438\u043d\u0442\u0435\u0440\u0444\u0435\u0439\u0441|\u0421\u043e\u0437\u0434\u0430\u0442\u044c\u0432\u0438\u0434\u0436\u0435\u0442'
CLEAR_TIMER = u'\u0423\u0442\u0438\u043b\u0438\u0442\u044b|\u0412\u0440\u0435\u043c\u044f|ClearTimerbyFunctionName'
SELF_REF = u'\u041f\u0435\u0440\u0435\u043c\u0435\u043d\u043d\u044b\u0435|\u0421\u0441\u044b\u043b\u043a\u0430\u043d\u0430\u0441\u0435\u0431\u044f'


def call(name, **kw):
    return execute_tool(BT + name, json.dumps(kw))


def G(name):
    return {'refPath': BPP + ':' + name}


def mk(g, tid, x=0, y=0):
    return call('create_node', graph=g, type_id=tid, pos={'x': x, 'y': y})['returnValue']


def pins_of(n):
    return call('get_node_infos', nodes=[n])['returnValue'][0]


def pin(n, name, out, nth=0):
    info = pins_of(n)
    found = [p for p in info['output_pins' if out else 'input_pins'] if p['name'] == name]
    if len(found) <= nth:
        names = [p['name'] for p in info['output_pins' if out else 'input_pins']]
        raise Exception('pin %s missing on %s: %s' % (name, n['refPath'], names))
    return found[nth]['pin_id']


def link(a, aname, b, bname, bnth=0):
    call('connect_pins', output_pin=pin(a, aname, True), input_pin=pin(b, bname, False, bnth))


def val(n, name, value, nth=0):
    call('set_pin_value', pin=pin(n, name, False, nth), value=str(value))


def entry(g):
    return call('find_nodes', graph=g, title='', entry_points_only=True)['returnValue'][0]


def seq(nodes):
    # exec chain: node[i].then -> node[i+1].execute
    for i in range(len(nodes) - 1):
        link(nodes[i], 'then', nodes[i + 1], 'execute')


def _vn(name):
    # bool variables: type_id drops the leading 'b'
    if len(name) > 2 and name[0] == 'b' and name[1].isupper():
        return name[1:]
    return name


def getvar(g, name, x=0, y=0):
    return mk(g, VAR_GET + _vn(name), x, y)


def setvar(g, name, x=0, y=0):
    return mk(g, VAR_SET + _vn(name), x, y)


def fn(g, name, x=0, y=0):
    return mk(g, FN_CALL + name, x, y)


def clear_graph(g):
    ent = entry(g)
    for n in call('find_nodes', graph=g, title='')['returnValue']:
        if n['refPath'] != ent['refPath']:
            call('delete_node', node=n)
    # break the entry link too
    return ent

def nm(q):
    s = str(q)
    i = s.rfind('.K2Node')
    if i < 0:
        return s[-50:]
    t = s[i + 1:]
    for ch in ("'", '"', '}', ' '):
        t = t.split(ch)[0]
    return t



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
