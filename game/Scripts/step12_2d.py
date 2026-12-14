# Slice 12, step 12.2d: DeskPoll branches fire on IsPressed directly (edge detect was always false).
import sys
import traceback

sys.path.insert(0, r"c:\cursor\code0x01\game\Scripts")
import build_desktop_12 as d
import unreal

BP = d.DESKTOP_PATH + ".WBP_Desktop"


def node(name):
    found = unreal.load_object(None, "{0}:DeskPoll.{1}".format(BP, name))
    if found is None:
        raise RuntimeError("missing " + name)
    return found


def main():
    with open(d.LOG_PATH, "a", encoding="utf-8") as handle:
        handle.write("\nstep 12.2d\n")
    widget = unreal.EditorAssetLibrary.load_asset(d.DESKTOP_PATH)
    for index in range(8):
        pressed = node("K2Node_CallFunction_{0}".format(3 * index))
        branch = node("K2Node_IfThenElse_{0}".format(index))
        d.connect(d.result_pin(pressed), branch.find_condition_pin())
        d.log("poll {0}: IsPressed -> branch".format(index))
    d.log("compile " + str(d.LIB.compile_blueprint(widget)))
    d.log("saved " + str(unreal.EditorLoadingAndSavingUtils.save_packages([widget.get_outermost()], False)))


try:
    main()
except Exception:
    d.log(traceback.format_exc())
    print(traceback.format_exc())
