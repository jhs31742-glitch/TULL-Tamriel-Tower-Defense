Scriptname TTTDController extends Quest

Spell Property DeployPower Auto
Activator Property TurretBase Auto
Float Property LifetimeSeconds = 30.0 Auto
Float Property ForwardDistance = 180.0 Auto
Float Property TurretScale = 0.75 Auto

ObjectReference[] turrets
Bool[] attached
Int[] age
Float[] waits
Int sequence = 0
Int generation = 0
Bool deploying = False
Cell deploymentCell
Int grantAttempts = 0

Event OnInit()
    InitializeSlots()
    RegisterForSingleUpdate(1.0)
EndEvent

Function InitializeSlots()
    If !turrets
        turrets = new ObjectReference[3]
        attached = new Bool[3]
        age = new Int[3]
        waits = new Float[3]
    EndIf
EndFunction

Bool Function EnsurePower()
    Actor playerRef = Game.GetPlayer()
    If !playerRef
        Return False
    EndIf
    ; Installation is now a hand-cast projectile spell, not a voice power.
    If DeployPower && playerRef.HasSpell(DeployPower)
        playerRef.RemoveSpell(DeployPower)
    EndIf
    Bool allReady = True
    Int i = 0
    While i < 4
        Spell towerSpell = Game.GetFormFromFile(2076 + i, "TULL Tamriel Tower Defense.esp") as Spell
        If towerSpell
            If !playerRef.HasSpell(towerSpell)
                playerRef.AddSpell(towerSpell, False)
            EndIf
        Else
            allReady = False
        EndIf
        i += 1
    EndWhile
    Return allReady
EndFunction

Function RetireReference(ObjectReference oldRef)
    If oldRef
        TTTDNative.Detach(oldRef)
        oldRef.Disable(False)
        oldRef.Delete()
    EndIf
EndFunction

Function Cleanup(String reason)
    generation += 1
    deploying = False
    InitializeSlots()
    ObjectReference[] retired = turrets
    turrets = new ObjectReference[3]
    attached = new Bool[3]
    age = new Int[3]
    waits = new Float[3]
    deploymentCell = None
    UnregisterForUpdate()
    Int i = 0
    While i < 3
        RetireReference(retired[i])
        i += 1
    EndWhile
    Debug.Trace("[TTTD] CLEANUP " + reason)
EndFunction

Bool Function CurrentRequest(Int token, Int slot, ObjectReference placedRef)
    Return token == generation && turrets[slot] == placedRef
EndFunction

Function Deploy(Actor ownerRef)
    Debug.Notification("TTTD: Equip a tower spell and fire at the ground.")
EndFunction

Event OnUpdate()
    Int token = generation
    Bool powerReady = EnsurePower()
    If token != generation
        Return
    EndIf
    InitializeSlots()
    Actor playerRef = Game.GetPlayer()
    If deploymentCell && (!playerRef || playerRef.IsDead() || !playerRef.Is3DLoaded() || playerRef.GetParentCell() != deploymentCell)
        Cleanup("OWNER_OR_CELL_CHANGED")
        Return
    EndIf
    Bool anyActive = False
    Int i = 0
    While i < 3
        ObjectReference tracked = turrets[i]
        If tracked
            anyActive = True
            Bool retire = False
            If !attached[i]
                If tracked.Is3DLoaded()
                    TTTDNative.Attach(tracked, LifetimeSeconds)
                    attached[i] = True
                    waits[i] = 0.0
                Else
                    waits[i] = waits[i] + 0.25
                    retire = waits[i] >= 5.0
                EndIf
            Else
                Float left = TTTDNative.Remaining(tracked)
                If left < 0.0
                    waits[i] = waits[i] + 0.25
                    retire = waits[i] >= 2.0
                Else
                    retire = left <= 0.0
                EndIf
            EndIf
            If token != generation
                Return
            EndIf
            If retire && turrets[i] == tracked
                turrets[i] = None
                attached[i] = False
                RetireReference(tracked)
                If token != generation
                    Return
                EndIf
            EndIf
        EndIf
        i += 1
    EndWhile
    If token != generation
        Return
    EndIf
    If anyActive || deploying
        RegisterForSingleUpdate(0.25)
    ElseIf !powerReady && grantAttempts < 10
        grantAttempts += 1
        RegisterForSingleUpdate(2.0)
    EndIf
EndEvent

Function ResetOnLoad()
    Cleanup("SAVE_LOAD")
    grantAttempts = 0
    RegisterForSingleUpdate(1.0)
EndFunction
