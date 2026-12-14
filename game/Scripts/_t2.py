import sys
sys.path.insert(0, r"c:\cursor\code0x01\game\Scripts")
import build_desktop_12 as d
import unreal
w = unreal.EditorAssetLibrary.load_asset("/Game/UI/WBP_DeskTabs")
print("TABGRAPHS", d.graph_names(w))
