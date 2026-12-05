"""CPU timing for exactly three 715x572 renders of the same static shelf."""
import bpy
import json
import os
import time
from pathlib import Path

scene=bpy.context.scene
out=Path(os.environ.get("BENCHMARK_OUT","out")).resolve()
out.mkdir(parents=True,exist_ok=True)
def light(prefix):
    group=[o for o in scene.objects if o.type=='LIGHT' and o.name.startswith(prefix)]
    assert len(group)==1, prefix
    return group[0]
day=light('Diffuse room window')
fill=light('Bedroom pale wall')
moon=light('Diffuse low moonlight')
rear=light('Rear phone LED at carried hand')
bounce=light('Local indirect warm bounce proxy')
assert scene.camera and scene.render.engine=='CYCLES'
assert all(i.source!='FILE' or i.packed_file for i in bpy.data.images)
scene.cycles.device='CPU'
scene.cycles.samples=32
scene.cycles.use_denoising=False
scene.render.threads_mode='FIXED'
scene.render.threads=max(1,min(4,int(os.environ.get("BENCHMARK_THREADS","4"))))
scene.render.resolution_x,scene.render.resolution_y,scene.render.resolution_percentage=1100,880,65
scene.render.image_settings.file_format='PNG'
report={"blender":bpy.app.version_string,"threads":scene.render.threads,"frames":[]}
for name in ('day','night-off','night-on'):
    daytime=name=='day'
    day.hide_render=fill.hide_render=not daytime
    moon.hide_render=daytime
    rear.hide_render=bounce.hide_render=name!='night-on'
    bg=scene.world.node_tree.nodes['Background']
    bg.inputs[0].default_value=(.72,.76,.84,1)
    bg.inputs[1].default_value=.15 if daytime else .006
    for mat,y,n in [('Cloudy morning glazing',.52,.008),('Distant chalky gray exterior',.22,.002),('Muted roof edge through window',.09,.001)]:
        bpy.data.materials[mat].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=y if daytime else n
    target=out/(name+'.png')
    scene.render.filepath=str(target)
    start=time.monotonic()
    bpy.ops.render.render(write_still=True)
    assert target.stat().st_size>4096, target.name
    report['frames'].append({"mode":name,"seconds":round(time.monotonic()-start,2),"bytes":target.stat().st_size})
    (out/'timing.json').write_text(json.dumps(report,indent=2)+'\n')
