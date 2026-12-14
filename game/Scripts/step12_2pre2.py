# Slice 12, step 12.2pre2: make windows togglable: wrap each WinX in a Button (Buttons are exposed as variables).
import sys
import traceback

sys.path.insert(0, r"c:\cursor\code0x01\game\Scripts")
import build_desktop_12 as d
import unreal


def main():
    with open(d.LOG_PATH, "a", encoding="utf-8") as handle:
        handle.write("\nstep 12.2pre2\n")
    widget = unreal.EditorAssetLibrary.load_asset(d.DESKTOP_PATH)
    tree = d.widget_tree_at(widget, d.DESKTOP_PATH)
    for name in ("ProbeBorder", "ProbeCanvas", "ProbeText"):
        probe = d.widget_named(tree, name)
        if probe is not None:
            probe.get_parent().remove_child(probe)
            probe.rename("Retired_" + name)
            d.log("removed " + name)
    for key, _t, _x, _y, _w, _h in d.WINDOWS:
        old = d.widget_named(tree, "Win" + key)
        if old is None or old.get_class().get_name() == "Button":
            d.log("skip Win" + key)
            continue
        parent = old.get_parent()
        layout = old.slot.get_editor_property("layout_data")
        z_order = old.slot.get_editor_property("z_order")
        parent.remove_child(old)
        old.rename("Body" + key)
        old.set_editor_property("visibility", unreal.SlateVisibility.VISIBLE)
        wrapper = d.make_button(tree, "Win" + key, "", 12, (0, 0, 0, 0))
        wrapper.clear_children()
        slot = parent.add_child(wrapper)
        slot.set_editor_property("layout_data", layout)
        d.set_prop(slot, ("bAutoSize", "auto_size"), False)
        d.set_prop(slot, ("z_order", "ZOrder"), z_order)
        wrapper.add_child(old)
        wrapper.set_editor_property("visibility", unreal.SlateVisibility.COLLAPSED)
        d.log("wrapped Win" + key)
    ok = d.LIB.compile_blueprint(widget)
    d.log("desktop compile " + str(ok))
    unreal.EditorAssetLibrary.save_loaded_asset(widget)
    d.log("12.2pre2 saved")


try:
    main()
except Exception:
    d.log(traceback.format_exc())
    print(traceback.format_exc())
