import sys
sys.path.insert(0, r"c:\cursor\code0x01\game\Scripts")
import build_desktop_12 as d
import unreal
c = unreal.EditorAssetLibrary.load_asset(d.CHARACTER_PATH)
print("compile", d.LIB.compile_blueprint(c))
print("saved", unreal.EditorLoadingAndSavingUtils.save_packages([c.get_outermost()], False))
