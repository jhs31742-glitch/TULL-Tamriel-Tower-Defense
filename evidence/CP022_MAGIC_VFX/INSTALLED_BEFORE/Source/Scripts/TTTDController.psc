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
    If !playerRef || !DeployPower
        Return False
    EndIf
    If !playerRef.HasSpell(DeployPower)
        playerRef.AddSpell(DeployPower, False)
    EndIf
    Return playerRef.HasSpell(DeployPower)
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
    If deploying || !ownerRef || ownerRef != Game.GetPlayer() || !TurretBase
        Return
    EndIf
    If ownerRef.IsDead() || !ownerRef.Is3DLoaded()
        Return
    EndIf
    If TTTDNative.GetVersion() < 2
        Debug.Notification("TTTD: Native plugin unavailable. Check TTTDNative.log.")
        Return
    EndIf
    InitializeSlots()
    deploying = True
    Int token = generation
    Cell requestedCell = ownerRef.GetParentCell()
    Int slot = -1
    Int i = 0
    Float minimum = 999999.0
    While i < 3
        If !turrets[i]
            slot = i
            i = 3
        Else
            Float timeLeft = TTTDNative.Remaining(turrets[i])
            If timeLeft < minimum
                minimum = timeLeft
                slot = i
            ElseIf timeLeft == minimum && age[i] < age[slot]
                slot = i
            EndIf
            i += 1
        EndIf
    EndWhile

    Float facing = ownerRef.GetAngleZ()
    Float chosen = facing
    Bool positionFound = False
    Int attempt = 0
    While attempt < 5 && !positionFound
        Float offset = 0.0
        If attempt == 1
            offset = 45.0
        ElseIf attempt == 2
            offset = -45.0
        ElseIf attempt == 3
            offset = 90.0
        ElseIf attempt == 4
            offset = -90.0
        EndIf
        chosen = facing + offset
        Float x = ownerRef.GetPositionX() + Math.Sin(chosen) * ForwardDistance
        Float y = ownerRef.GetPositionY() + Math.Cos(chosen) * ForwardDistance
        positionFound = True
        i = 0
        While i < 3
            If i != slot && turrets[i]
                Float dx = turrets[i].GetPositionX() - x
                Float dy = turrets[i].GetPositionY() - y
                If dx * dx + dy * dy < 32400.0
                    positionFound = False
                EndIf
            EndIf
            i += 1
        EndWhile
        attempt += 1
    EndWhile
    If !positionFound || token != generation
        If token == generation
            deploying = False
        EndIf
        Debug.Notification("TTTD: Not enough space between turrets.")
        Return
    EndIf
    ObjectReference oldRef = turrets[slot]
    turrets[slot] = None
    attached[slot] = False
    waits[slot] = 0.0
    RetireReference(oldRef)
    If token != generation
        Return
    EndIf
    ObjectReference placedRef = ownerRef.PlaceAtMe(TurretBase, 1, True, True)
    If token != generation
        RetireReference(placedRef)
        Return
    EndIf
    If !placedRef
        deploying = False
        Return
    EndIf
    turrets[slot] = placedRef
    sequence += 1
    age[slot] = sequence
    deploymentCell = requestedCell
    placedRef.BlockActivation(True)
    If !CurrentRequest(token, slot, placedRef)
        Return
    EndIf
    placedRef.SetScale(TurretScale)
    If !CurrentRequest(token, slot, placedRef)
        Return
    EndIf
    placedRef.MoveTo(ownerRef, Math.Sin(chosen) * ForwardDistance, Math.Cos(chosen) * ForwardDistance, 0.0, False)
    If !CurrentRequest(token, slot, placedRef)
        Return
    EndIf
    If ownerRef.GetParentCell() != requestedCell
        Cleanup("CELL_CHANGED_DURING_DEPLOY")
        Return
    EndIf
    placedRef.SetAngle(0.0, 0.0, facing)
    If !CurrentRequest(token, slot, placedRef)
        Return
    EndIf
    placedRef.Enable(False)
    If !CurrentRequest(token, slot, placedRef)
        Return
    EndIf
    deploying = False
    Debug.Trace("[TTTD] DEPLOYED slot=" + slot + " ref=" + placedRef)
    RegisterForSingleUpdate(0.25)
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
