import sys

import unreal

sys.path.insert(0, r"c:\cursor\code0x01\game\Scripts")
import build_stages_15 as job

job.LINES.clear()
job.import_cards()
job.place_targets()
job.log("touch done")
job.flush()
unreal.EditorAssetLibrary.save_directory("/Game/UI")
