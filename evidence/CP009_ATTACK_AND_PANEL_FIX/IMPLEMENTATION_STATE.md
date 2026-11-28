# CP009 implementation state

0.4.2 deployed to existing MO2 DEV folder. 12 tracked files match source SHA256. meta.ini now 0.4.2-cp009. Profile enablement unchanged (disabled).

BUILD: DEV/public both succeeded. CTest: 1/1 each. Public debug command tokens absent. Source still dual SE/AE with exact 1.5.97 and 1.6.1170 loader policy.
STATIC: houseCARL before/after 39 records, only allowed fields on four attack PROJs changed. Mutagen getter equality on 35 unaffected records. Wrench geometry/UV/normals unchanged; WeaponMace attachment metadata added. Material IDs rechecked: all seven are MiscItem; concrete MISC lookup fixes the generic FORMTYPE=None failure.
VISUAL: browser sample preview shows genuine orthographic engineering sheets and unlock transition to actual model / upgrade cards. This does not prove native inventory transactions or in-game rendering.
RUNTIME: user observed summon success and first attack CTD in 0.4.1; 0.4.2 game retest pending. Light 01CBB3 and FireballImpact01 match our legacy muzzle path, which is removed. CommunityShaders is not independently established as the root cause and no global graphics settings were changed.

Tool fallback: houseCARL refused in-place editing because TTTD is disabled. No profile activation was performed. The local Mutagen ProjectileRepair tool read the existing file, applied the schema-checked four-record edit, wrote a candidate, compared unaffected record getters, and the candidate replaced the same authorized existing mod file. houseCARL reread the installed file afterward.

Unresolved observation: turret/target IDs were identical in the old log. Redundant SetTemporary was removed from already registered PlaceObjectAtMe references; new TARGET logs add pointers. Cause and runtime effect remain unverified.
