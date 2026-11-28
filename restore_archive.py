from pathlib import Path
import json,hashlib,sys,shutil
base=Path(__file__).resolve().parent
target=Path(sys.argv[1]).resolve()
assert target!=base and not target.exists(), 'Choose a new empty destination'
rows=json.loads((base/'ARCHIVE_MANIFEST.json').read_text(encoding='utf-8'))
for row in rows:
 source=(base/row['stored']).resolve();dest=(target/row['source']).resolve()
 assert source.is_relative_to(base) and dest.is_relative_to(target)
 assert hashlib.sha256(source.read_bytes()).hexdigest()==row['sha256'], row['stored']
for row in rows:
 dest=target/row['source'];dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(base/row['stored'],dest)
print('Restored',len(rows),'files into',target)
