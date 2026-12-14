import unreal
path = "/Game/UI/WBP_KindProbe"
if unreal.EditorAssetLibrary.does_asset_exist(path):
    unreal.EditorAssetLibrary.delete_asset(path)
factory = unreal.WidgetBlueprintFactory()
tools = unreal.AssetToolsHelpers.get_asset_tools()
widget = tools.create_asset("WBP_KindProbe", "/Game/UI", unreal.WidgetBlueprint, factory)
tree = unreal.load_object(None, path + ".WBP_KindProbe:WidgetTree")
root = None
for obj in unreal.ObjectIterator(unreal.Widget):
    if obj.get_outer() == tree and obj.get_parent() is None:
        root = obj
        break
kinds = (
    ("T", unreal.TextBlock),
    ("B", unreal.Border),
    ("I", unreal.Image),
    ("N", unreal.Button),
    ("E", unreal.EditableText),
    ("O", unreal.Overlay),
    ("S", unreal.SizeBox),
    ("W", unreal.WidgetSwitcher),
    ("C", unreal.CanvasPanel),
    ("R", unreal.RichTextBlock),
)
for name, cls in kinds:
    child = unreal.new_object(cls, tree, "K" + name)
    root.add_child(child)
unreal.BlueprintEditorLibrary.compile_blueprint(widget)
unreal.EditorAssetLibrary.save_loaded_asset(widget)
cdo = unreal.get_default_object(widget.generated_class())
for name, _cls in kinds:
    key = "k" + name
    try:
        value = cdo.get_editor_property(key)
        print("YES", key, value)
    except Exception as error:
        print("NO", key, str(error).splitlines()[0][:120])
