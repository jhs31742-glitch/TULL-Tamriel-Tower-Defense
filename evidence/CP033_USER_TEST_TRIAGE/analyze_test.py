from pathlib import Path
import sys, subprocess, json, re, hashlib, shutil
from collections import Counter
sys.path.insert(0, r'G:\SkyrimDev\TTTD\.work\video_deps')
from PIL import Image, ImageDraw
import imageio_ffmpeg

out = Path(__file__).parent
log = Path(r'C:\Users\jhs31\Documents\My Games\Skyrim Special Edition\SKSE\TTTDNative.log')
shutil.copy2(log, out/'USER_20261127_123745_125526.log')
lines = log.read_text(encoding='utf-8').splitlines()
shots = {}
for number, line in enumerate(lines, 1):
    match = re.search(r'SHOT_BEGIN id=(\d+).*kind=(\d+) target=(\w+)', line)
    if match:
        ident, kind, target = match.groups()
        shots[ident] = dict(id=int(ident), kind=int(kind), target=target, begin_line=number, begin_time=line[1:24], moves=[])
    match = re.search(r'SHOT_(MOVE|GONE|CONTACT|END) id=(\d+)\b(.*)', line)
    if not match or match[2] not in shots:
        continue
    shot = shots[match[2]]
    event = match[1]
    shot[event.lower()+'_line'] = number
    if event == 'MOVE':
        shot['moves'].append(line)
    elif event == 'END':
        values = re.search(r'contact=(true|false) hpBefore=([^ ]+) hpAfter=([^ ]+)', line)
        if values:
            shot.update(contact=values[1]=='true', hp_before=float(values[2]), hp_after=float(values[3]))
    elif event == 'GONE':
        shot['gone'] = line

def summarize(selected):
  selected = list(selected)
  summary = {}
  for kind in (0,2,3):
    group = [s for s in selected if s['kind']==kind]
    ended = [s for s in group if 'contact' in s]
    summary[kind] = dict(begun=len(group), ended=len(ended), contact=sum(s['contact'] for s in ended),
        no_contact=sum(not s['contact'] for s in ended),
        no_contact_unchanged_hp=sum(not s['contact'] and abs(s['hp_before']-s['hp_after'])<.001 for s in ended),
        contact_unchanged_hp=sum(s['contact'] and abs(s['hp_before']-s['hp_after'])<.001 for s in ended),
        hp_decrease_observed=sum(s['hp_after']<s['hp_before']-.001 for s in ended))
  return summary
summary = summarize(shots.values())
video_stats = summarize(s for s in shots.values() if '2026-11-27 12:51:07'<=s['begin_time']<='2026-11-27 12:55:17')
events = Counter()
for line in lines:
    for event in ('ART_TIMEOUT','ART_POSE_TIMEOUT','SHOT_STALLED','SHOT_TRACE_DROPPED','FLAME_PULSE','SHOT_DAMAGE_CHAIN'):
        if event in line: events[event]+=1
report = dict(log=str(log), log_sha256=hashlib.sha256(log.read_bytes()).hexdigest(), stats=summary, video_window_stats=video_stats, events=events,
              caveat='HP observations overlap other attacks; no per-shot damage attribution or hit-rate claim.', shots=list(shots.values()))
(out/'LOG_ANALYSIS.json').write_text(json.dumps(report, ensure_ascii=False, indent=2),encoding='utf-8')

video = Path(r'E:\새 폴더\Captures\Skyrim Special Edition 2026-11-27 12-51-07.mp4')
frames=out/'FRAMES';frames.mkdir(exist_ok=True)
ffmpeg=imageio_ffmpeg.get_ffmpeg_exe()
subprocess.run([ffmpeg,'-y','-v','error','-i',str(video),'-vf','fps=1/8,scale=480:-1','-q:v','3',str(frames/'overview_%03d.jpg')],check=True)
files=sorted(frames.glob('overview_*.jpg'))
sheet=Image.new('RGB',(480*4,294*((len(files)+3)//4)),(20,20,20))
draw=ImageDraw.Draw(sheet)
for i,p in enumerate(files):
    x=(i%4)*480;y=(i//4)*294
    sheet.paste(Image.open(p),(x,y+24));draw.text((x+8,y+5),f'{i*8+4:03d}s approx',(255,255,255))
sheet.save(out/'VIDEO_OVERVIEW.jpg')
subprocess.run([ffmpeg,'-y','-v','error','-ss','33','-i',str(video),'-t','8','-vf','fps=4,scale=640:-1','-q:v','3',str(frames/'mortar_%03d.jpg')],check=True)
files=sorted(frames.glob('mortar_*.jpg'))
sheet=Image.new('RGB',(640*4,384*((len(files)+3)//4)),(20,20,20));draw=ImageDraw.Draw(sheet)
for i,p in enumerate(files):
    x=(i%4)*640;y=(i//4)*384;sheet.paste(Image.open(p),(x,y+24));draw.text((x+8,y+5),f'{33+i*.25:.2f}s approx',(255,255,255))
sheet.save(out/'MORTAR_SEQUENCE.jpg')
print(json.dumps(dict(stats=summary,video_stats=video_stats,events=events),indent=2))
