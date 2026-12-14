# Slice 12, step 12.2a: open/close functions and double-click icons (no tick yet).
import sys
import traceback

sys.path.insert(0, r"c:\cursor\code0x01\game\Scripts")
import importlib
import build_desktop_12 as d
import build_desktop_12_logic as L

importlib.reload(d)
import unreal

log = d.log
KEYS = [key for key, _t, _x, _y, _w, _h in d.WINDOWS]


def show(editor, name, shown):
    found = d.call(editor, "/Script/UMG.UserWidget.GetWidgetFromName")
    d.set_value(found, "Name", name)
    node = d.call(editor, "/Script/UMG.Widget.SetVisibility")
    d.connect(d.result_pin(found), d.pin_named(node, "self"))
    d.set_value(node, "InVisibility", "Visible" if shown else "Collapsed")
    return node


def simple_open(widget, key):
    editor = L.clear_function(widget, "Open" + key)
    chain = L.Chain(editor.find_graph_entry_pin())
    chain.to(L.show_widget(editor, "Win" + key, True))
    chain.to(L.set_member_bool(editor, "bOpen" + key, True))
    chain.to(L.show_widget(editor, "Task" + key, True))
    if False:
        called = L.character_call(editor, chain, "SetTermOpen")
        L.set_value(called, "Open", "true")
    log("Open" + key)


def simple_close(widget, key):
    editor = L.clear_function(widget, "Close" + key)
    chain = L.Chain(editor.find_graph_entry_pin())
    chain.to(L.show_widget(editor, "Win" + key, False))
    chain.to(L.show_widget(editor, "Task" + key, False))
    chain.to(L.set_member_bool(editor, "bOpen" + key, False))
    if False:
        called = L.character_call(editor, chain, "SetTermOpen")
        L.set_value(called, "Open", "false")
    log("Close" + key)


def main():
    with open(d.LOG_PATH, "a", encoding="utf-8") as handle:
        handle.write("\nstep 12.2a\n")
    widget = unreal.EditorAssetLibrary.load_asset(d.DESKTOP_PATH)
    L.ensure_widget_members(widget)
    for key in KEYS:
        simple_open(widget, key)
        simple_close(widget, key)
    log('phase1 compile ' + str(d.LIB.compile_blueprint(widget)))
    unreal.EditorAssetLibrary.save_loaded_asset(widget)
    log('phase1 saved')
    for key in KEYS:
        L.build_icon(widget, key)
    ok = d.LIB.compile_blueprint(widget)
    log("desktop compile " + str(ok))
    unreal.EditorAssetLibrary.save_loaded_asset(widget)
    log("step 12.2a saved")


try:
    main()
except Exception:
    d.log(traceback.format_exc())
    print(traceback.format_exc())







