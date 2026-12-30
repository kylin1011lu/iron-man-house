"""Save the single-bay study separately, with all exterior and walking cameras intact."""
from pathlib import Path
import bpy,sys
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from coast11 import save
from bay12 import build

assert bpy.app.background and Path(bpy.data.filepath).stem=='Malibu_11'
s=bpy.context.scene
s.frame_set(1)
build()
s.name='Malibu • bronze bay 12'
s['Stage']='12 / One working sample of curved laminated glazing, returns, and floor inlay.'
save('12','BAY_OUT')
