from pathlib import Path
import hashlib,json,shutil,struct
r=Path('G:/SkyrimDev/TTTD');e=r/'evidence/CP057_FLAME_SAFETY';n=r/'Source/Native';m=Path('H:/Modding 2/File Mod Skyrim SE/mods/TULL Tamriel Tower Defense - DEV')
assert not e.exists();e.mkdir();sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
(e/'INSTALLED_PRE_HASHES.json').write_text(json.dumps({p.relative_to(m).as_posix():sha(p) for p in m.rglob('*') if p.is_file()},indent=2))
profile=Path('H:/Modding 2/File Mod Skyrim SE/profiles/TuLED (SL)');(e/'PROFILE_PRE_HASHES.json').write_text(json.dumps({str(profile/f):sha(profile/f) for f in ['modlist.txt','plugins.txt','loadorder.txt']},indent=2))
shutil.copytree(n,e/'NATIVE_BEFORE');(e/'CRASH_BEFORE').mkdir()
for p in [Path('C:/Users/jhs31/Documents/My Games/Skyrim Special Edition/SKSE')/f for f in ['crash-2026-11-28-15-19-19.log','TTTDNative.log']]:shutil.copy2(p,e/'CRASH_BEFORE'/p.name)
shutil.copy2(Path('C:/Users/jhs31/.codex/attachments/dcc08207-a51e-4661-b0f7-8a85c63d22fa/붙여넣은 텍스트.txt'),e/'CRASH_BEFORE/SkyrimDiag_report.txt')
p=n/'turret_math.hpp';s=p.read_text();needle='struct Aim {float yaw,pitch; bool withinElevation;};'
addition='''// The muzzle's physical +Y bore cannot reverse when a target crosses behind it.
// Return a range-length vector, shared by flame presentation and its damage cone.
template<class M,class V>std::optional<V> flameBore(const M& rotation,float range,V) {
 V bore{rotation.entry[0][1],rotation.entry[1][1],rotation.entry[2][1]};
 const float norm=std::sqrt(bore.x*bore.x+bore.y*bore.y+bore.z*bore.z);
 if(!std::isfinite(norm)||norm<.0001f||!std::isfinite(range)||range<1)return {};
 return bore*(range/norm);
}
'''
assert needle in s;p.write_text(s.replace(needle,addition+needle),encoding='utf-8')
p=n/'plugin.cpp';s=p.read_text();needle='   if(s.kind==tttd::TurretKind::Heavy&&aligned)s.flamePhase='
assert needle in s;s=s.replace(needle,'   const auto flameDirection=muzzle?tttd::flameBore(muzzle->world.rotate,profile.range,RE::NiPoint3{}):std::optional<RE::NiPoint3>{};\n   if(s.kind==tttd::TurretKind::Heavy&&!flameDirection)aligned=false;\n'+needle)
s=s.replace('firePoint,predicted-firePoint,profile.range,firing,dt','firePoint,*flameDirection,profile.range,firing,dt')
needle='auto d=predictedTarget(s,a.get(),profile,origin,g)-origin;';assert needle in s;s=s.replace(needle,'auto d=s.kind==tttd::TurretKind::Heavy?*flameDirection:predictedTarget(s,a.get(),profile,origin,g)-origin;')
s=s.replace('0,6,22,0','0,6,23,0').replace('0.6.22-cp056','0.6.23-cp057');p.write_text(s,encoding='utf-8')
for f in ['CMakeLists.txt','progression_panel.inl']:
 p=n/f;s=p.read_text().replace('0.6.22','0.6.23').replace('cp056','cp057');p.write_text(s,encoding='utf-8')
p=n/'math_tests.cpp';s=p.read_text();needle='int main(){';assert needle in s
s=s.replace(needle,needle+'''
 {
  unsigned cases=0;
  for(float yaw:{0.f,.7f,2.4f,-1.9f})for(float pitch:{-.8f,0.f,.4f}){
   RE::NiMatrix3 rotation;rotation.EulerAnglesToAxesZXY(pitch,0,yaw);
   RE::NiPoint3 pivot{120,-90,60},unit{rotation.entry[0][1],rotation.entry[1][1],rotation.entry[2][1]};
   auto muzzle=pivot+unit*90;auto direction=tttd::flameBore(rotation,700.f,RE::NiPoint3{});if(!direction)return 151;
   for(float distance:{0.f,30.f,89.f,90.f,91.f,300.f,700.f}){
    auto target=pivot+unit*distance,old=target-muzzle;
    const float dot=direction->x*unit.x+direction->y*unit.y+direction->z*unit.z;
    if(std::abs(dot-700.f)>.003f)return 152;
    if(distance<89.5f&&old.x*unit.x+old.y*unit.y+old.z*unit.z>=0)return 153;
    ++cases;
   }
  }
  RE::NiMatrix3 invalid;for(auto& row:invalid.entry)for(auto& value:row)value=0;
  if(tttd::flameBore(invalid,700.f,RE::NiPoint3{}))return 154;
  invalid.entry[0][1]=NAN;if(tttd::flameBore(invalid,700.f,RE::NiPoint3{}))return 155;
  RE::NiMatrix3 identity;if(tttd::flameBore(identity,NAN,RE::NiPoint3{})||tttd::flameBore(identity,0.f,RE::NiPoint3{}))return 156;
  std::cout<<"PASS "<<cases<<" close/coincident/distant flame cases: physical bore never reverses; yaw/pitch and invalid guards\\n";
 }
''');p.write_text(s,encoding='utf-8')
# Preserve all geometry/shader/texture/controller blocks verbatim; detach only legacy root links.
scope={};exec((r/'Source/Tools/recover_cp022_vfx.py').read_text().split('reports=[]')[0],scope)
raw=(r/'assets/Data/meshes/TTTD/CP031/Flame.nif').read_bytes();(e/'FLAME_BEFORE.nif').write_bytes(raw)
h,off,b,tail,types,indices=scope['parse'](raw);original=list(b)
assert struct.unpack_from('<I',b[0],4)[0]==2
refs=struct.unpack_from('<2i',b[0],8);assert refs==(2,1),refs
assert struct.unpack_from('<i',b[0],16)[0]==3
b[0]=b[0][:4]+struct.pack('<Iii',1,1,-1)+b[0][20:]
assert types[indices[1]]=='BSXFlags' and struct.unpack_from('<I',b[1],4)[0]==17
b[1]=b[1][:4]+struct.pack('<I',0)+b[1][8:]
for i,block in enumerate(b):struct.pack_into('<I',h,off+i*4,len(block))
output=bytes(h)+b''.join(b)+tail;dest=e/'CANDIDATE/Data/meshes/TTTD/CP031/Flame.nif';dest.parent.mkdir(parents=True);dest.write_bytes(output)
assert [i for i in range(len(b)) if b[i]!=original[i]]==[0,1]
(e/'NIF_CHANGE.json').write_text(json.dumps(dict(changedBlocks=[0,1],rootController=-1,rootExtras=[1],BSX=0,allOtherBlocksUnchanged=True,sha256=sha(dest)),indent=2))
print('CP057 source backup, crash evidence, bore correction, regression cases and root-only NIF candidate prepared')
