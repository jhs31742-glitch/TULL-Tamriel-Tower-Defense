import bpy,json
from pathlib import Path
out=Path(r'G:\SkyrimDev\TTTD\evidence\CP010_MID_AUDIT\VIDEO')
s=bpy.context.scene;s.render.resolution_x=800;s.render.resolution_y=450;s.render.resolution_percentage=100;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=86
ed=s.sequence_editor_create();clip=ed.strips.new_movie('User combat test',r'E:\새 폴더\Captures\Skyrim Special Edition 2026-11-20 12-24-12.mp4',channel=1,frame_start=1)
s.render.fps=int(round(clip.fps));s.render.fps_base=1;s.render.use_sequencer=True
meta={'frames':clip.frame_final_duration,'fps':clip.fps,'seconds':clip.frame_final_duration/clip.fps};(out/'METADATA.json').write_text(json.dumps(meta));print(meta,flush=True)
for t in range(0,int(meta['seconds']),3):
 s.frame_set(1+int(t*clip.fps));s.render.filepath=str(out/f'frame_{t:02d}.jpg');bpy.ops.render.render(write_still=True)
