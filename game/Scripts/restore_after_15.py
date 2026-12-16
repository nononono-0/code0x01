import sys

import unreal

sys.path.insert(0, r"c:\cursor\code0x01\game\Scripts")
import build_stages_15 as job

bp = job.character()
job.LINES.clear()
job.fill_after(bp)
job.collapse_all(bp)
unreal.BlueprintEditorLibrary.compile_blueprint(bp)
unreal.EditorAssetLibrary.save_loaded_asset(bp)
job.log("restored")
job.flush()
