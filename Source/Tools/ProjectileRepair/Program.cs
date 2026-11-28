using System.Runtime.Loader;
using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Skyrim;
AssemblyLoadContext.Default.Resolving += (_, name) => {
 var path=Path.Combine(@"H:/Modding 2/Tool/Parallax Gen",name.Name+".dll");
 return File.Exists(path)?AssemblyLoadContext.Default.LoadFromAssemblyPath(path):null;
};
var key=ModKey.FromNameAndExtension("TULL Tamriel Tower Defense.esp");
var mod=SkyrimMod.CreateFromBinary(new ModPath(key,args[0]),SkyrimRelease.SkyrimSE);
var ids=new HashSet<uint>{0x805,0x80b,0x80c,0x80d};
foreach(var p in mod.Projectiles.Where(p=>ids.Contains(p.FormKey.ID))){
 Console.WriteLine($"BEFORE {p.FormKey} flags={p.Flags} light={p.MuzzleFlash} model={p.MuzzleFlashModel}");
 p.Flags&=~Projectile.Flag.MuzzleFlash;p.MuzzleFlash.Clear();p.MuzzleFlashModel=new("");p.MuzzleFlashDuration=0;
}
if(mod.Projectiles.Count(p=>ids.Contains(p.FormKey.ID))!=4)throw new Exception("Expected four owned attack projectiles");
mod.WriteToBinary(args[1]);
using var check=SkyrimMod.CreateFromBinaryOverlay(new ModPath(key,args[1]),SkyrimRelease.SkyrimSE);
foreach(var p in check.Projectiles.Where(p=>ids.Contains(p.FormKey.ID))){
 if(p.Flags.HasFlag(Projectile.Flag.MuzzleFlash)||!p.MuzzleFlash.IsNull||!string.IsNullOrEmpty(p.MuzzleFlashModel.ToString())||p.MuzzleFlashDuration!=0)throw new Exception("Legacy muzzle not cleared");
 Console.WriteLine($"VERIFIED {p.FormKey} flags={p.Flags} light={p.MuzzleFlash} model={p.MuzzleFlashModel}");
}
using var baseline=SkyrimMod.CreateFromBinaryOverlay(new ModPath(key,args[0]),SkyrimRelease.SkyrimSE);
var prior=baseline.EnumerateMajorRecords().ToDictionary(r=>r.FormKey);
var final=check.EnumerateMajorRecords().ToDictionary(r=>r.FormKey);
if(prior.Count!=39||final.Count!=39)throw new Exception("Record set changed");
foreach(var (id,record)in prior){
 if(ids.Contains(id.ID))continue;
 if(!record.Equals(final[id]))throw new Exception("Unexpected non-target change: "+id);
}
Console.WriteLine("PASS 35 unaffected records compare equal through Mutagen getters; four projectile edits isolated");
