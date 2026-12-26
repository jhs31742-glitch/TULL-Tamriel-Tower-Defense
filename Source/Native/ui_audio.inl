// CP165 native audio: main SKSE queue only; no web audio or runtime-specific addresses.
namespace uiAudio {
struct Cue {std::string_view key;float seconds,gain;bool spoken;};
constexpr std::array<Cue,29> cues{{
{"switch_f",0.150000f,0.700f,false},
{"boot_industrial",6.800000f,0.680f,false},
{"initializing",1.882250f,0.741f,true},
{"authenticated",1.956604f,0.741f,true},
{"online",1.792208f,0.741f,true},
{"welcome",2.125625f,0.741f,true},
{"connecting",2.420750f,0.741f,true},
{"upgrade",1.625729f,0.741f,true},
{"unlock",1.529583f,0.741f,true},
{"reissue",1.642792f,0.741f,true},
{"claim",1.618667f,0.741f,true},
{"resources",2.015083f,0.741f,true},
{"maximum",2.407646f,0.741f,true},
{"requirements",2.308250f,0.741f,true},
{"power_on",0.850000f,0.650f,false},
{"recognition_link",1.800000f,0.700f,false},
{"authenticated_fx",0.360000f,0.750f,false},
{"online_fx",0.400000f,0.650f,false},
{"ui_open",0.430000f,0.700f,false},
{"select_d",0.130000f,0.700f,false},
{"navigate",0.200000f,0.700f,false},
{"hover",0.045000f,0.500f,false},
{"upgrade_fx",0.570000f,0.900f,false},
{"unlock_fx",0.650000f,0.900f,false},
{"reissue_fx",0.530000f,0.900f,false},
{"denied",0.390000f,0.900f,false},
{"close_fx",0.280000f,0.850f,false},
{"slider_link",1.000000f,0.680f,false},
{"transition_link",3.300000f,0.720f,false},
}};

struct Playing {RE::BSSoundHandle handle;float gain{};Clock::time_point until{};};
std::array<Playing,12> effects;Playing voice,drag,exitSound;
std::vector<unsigned> queue;std::uint64_t session{};int speaking{-1};bool dragging{};float dragProgress{};Clock::time_point dragMoved{},lastClick{};
float master(){return panelSettings.interfaceVolume/100.f;}
void release(Playing& p){if(p.handle.soundID!=RE::BSSoundHandle::kInvalidID)p.handle.Stop();p={};}
void stop(){release(exitSound);release(voice);release(drag);for(auto& p:effects)release(p);queue.clear();speaking=-1;dragging=false;}
std::optional<unsigned> index(std::string_view key){for(unsigned i=0;i<cues.size();++i)if(cues[i].key==key)return i;return {};}
void event(unsigned id,bool started){const auto e=epoch.load(),s=panelSession.load();const auto view=panelView;auto payload=std::format("{{\"session\":\"{}:{}\",\"key\":\"{}\",\"started\":{}}}",e,s,cues[id].key,started);SKSE::GetTaskInterface()->AddUITask([e,s,view,payload=std::move(payload)]{if(ready&&panelVisible&&e==epoch&&s==panelSession&&prisma&&view&&view==panelView&&prisma->IsValid(view))prisma->InteropCall(view,"TTTDAudioEvent",payload.c_str());});}
bool play(unsigned id,Playing& p){if(id>=cues.size()||cues[id].key=="close_fx")return false;auto* data=RE::TESDataHandler::GetSingleton();auto* manager=RE::BSAudioManager::GetSingleton();auto* form=data?data->LookupForm<RE::BGSSoundDescriptorForm>(0x890+id,plugin):nullptr;release(p);p.gain=cues[id].gain;p.until=Clock::now()+std::chrono::duration_cast<Clock::duration>(std::chrono::duration<float>(cues[id].seconds));bool accepted=false;if(manager&&form&&form->soundDescriptor&&manager->GetSoundHandle(p.handle,form->soundDescriptor)){p.handle.SetVolume(p.gain*master());accepted=p.handle.Play();}SKSE::log::info("UI_AUDIO_PLAY cue={} accepted={} volume={} audible=UNVERIFIED",cues[id].key,accepted,p.gain*master());return accepted;}
// CP176: closing and lifecycle cleanup are silent; keep cue indices/FormIDs stable.
void close(){stop();}
void effect(std::string_view key){auto id=index(key);if(!id)return;auto now=Clock::now();for(auto& p:effects)if(p.until<=now){play(*id,p);return;}SKSE::log::info("UI_AUDIO_FX_DROP pool_full cue={}",key);}
void enqueue(std::string_view key){if(!panelVisible)return;if(session!=panelSession){stop();session=panelSession.load();}auto id=index(key);if(!id)return;if(!cues[*id].spoken){if(*id==0){auto now=Clock::now();if(now-lastClick<std::chrono::milliseconds(45))return;lastClick=now;}effect(key);return;}if(speaking==int(*id)||std::find(queue.begin(),queue.end(),*id)!=queue.end())return;if(queue.size()<4)queue.push_back(*id);
 if(key=="online")for(auto& p:effects)if(p.gain==cues[1].gain)release(p);
 if(key=="upgrade")effect("upgrade_fx");else if(key=="unlock")effect("unlock_fx");else if(key=="reissue"||key=="claim")effect("reissue_fx");else if(key=="requirements"||key=="resources")effect("denied");else if(key=="maximum")effect("upgrade_fx");
}
void volume(unsigned value){panelSettings.interfaceVolume=std::min(100u,value);voice.handle.SetVolume(voice.gain*master());drag.handle.SetVolume(drag.gain*master());for(auto& p:effects)if(p.until>Clock::now())p.handle.SetVolume(p.gain*master());}
void tick(){auto now=Clock::now();if(!panelVisible||!ready){if(ready&&now<exitSound.until)return;stop();return;}if(exitSound.until!=Clock::time_point{}&&exitSound.until<=now)release(exitSound);for(auto& p:effects)if(p.until!=Clock::time_point{}&&p.until<=now)release(p);
 if(dragging){if(drag.until<=now)play(*index("slider_link"),drag);drag.gain=(now-dragMoved>std::chrono::milliseconds(170)?.18f:.3f+.38f*dragProgress);drag.handle.SetVolume(drag.gain*master());drag.handle.SetFrequency(.9f+.25f*dragProgress);}
 if(speaking>=0&&now>=voice.until){event(unsigned(speaking),false);release(voice);speaking=-1;}
 if(speaking<0&&!queue.empty()){auto id=queue.front();queue.erase(queue.begin());play(id,voice);speaking=int(id);event(id,true);}
}
void command(std::string_view key){if(key=="drag_start"){dragging=true;dragMoved=Clock::now();dragProgress=0;return;}if(key=="drag_end"){dragging=false;release(drag);return;}if(key.starts_with("drag:")||key.starts_with("volume:")){auto at=key.find(':');unsigned n{};auto v=key.substr(at+1);auto r=std::from_chars(v.data(),v.data()+v.size(),n);if(r.ec!=std::errc{}||r.ptr!=v.data()+v.size()||n>100)return;if(key.starts_with("volume:"))volume(n);else{dragProgress=n/100.f;dragMoved=Clock::now();}return;}enqueue(key);}
void listener(const char* text){if(!text)return;std::string token(text,strnlen_s(text,96));if(token.size()>95)return;const auto a=token.find(':'),b=token.find(':',a==std::string::npos?0:a+1);if(a==std::string::npos||b==std::string::npos)return;std::uint64_t e{},s{};auto p=std::from_chars(token.data(),token.data()+a,e);auto q=std::from_chars(token.data()+a+1,token.data()+b,s);if(p.ec!=std::errc{}||p.ptr!=token.data()+a||q.ec!=std::errc{}||q.ptr!=token.data()+b)return;auto key=token.substr(b+1);if(!index(key)&&key!="drag_start"&&key!="drag_end"&&!key.starts_with("drag:")&&!key.starts_with("volume:"))return;SKSE::GetTaskInterface()->AddTask([e,s,key]{if(ready&&panelVisible&&e==epoch&&s==panelSession)command(key);});}
void console(PrismaView view,PRISMA_UI_API::ConsoleMessageLevel level,const char* message){if(message)SKSE::log::info("PANEL_JS view={} level={} message={}",view,unsigned(level),std::string_view(message,strnlen_s(message,1024)));}
}
