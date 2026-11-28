Scriptname TTTDController extends Quest

Spell Property DeployPower Auto
Activator Property TurretBase Auto

; Prototype values, not final balance.
Float Property LifetimeSeconds = 30.0 Auto
Float Property ForwardDistance = 180.0 Auto
Float Property TurretScale = 0.75 Auto

ObjectReference activeTurret
Actor activeOwner
Cell deploymentCell
Int generation = 0
Float remaining = 0.0
Float modelWait = 0.0
Bool modelReady = False
Int grantAttempts = 0

Event OnInit()
    RegisterForSingleUpdate(1.0)
EndEvent

Bool Function EnsurePower()
    Actor playerRef = Game.GetPlayer()
    If !playerRef || !DeployPower
        Return False
    EndIf
    If !playerRef.HasSpell(DeployPower)
        Bool added = playerRef.AddSpell(DeployPower, False)
        Debug.Trace("[TTTD] POWER_GRANT Added=" + added)
        If added
            Debug.Notification("TTTD: Deploy Turret power added.")
        EndIf
    EndIf
    Return playerRef.HasSpell(DeployPower)
EndFunction

Function RetireReference(ObjectReference oldRef)
    If oldRef
        oldRef.Disable(False)
        oldRef.Delete()
    EndIf
EndFunction

Function Cleanup(String reason)
    ; Release shared ownership before any latent call.
    generation += 1
    ObjectReference oldRef = activeTurret
    activeTurret = None
    activeOwner = None
    deploymentCell = None
    remaining = 0.0
    modelWait = 0.0
    modelReady = False
    UnregisterForUpdate()
    If oldRef
        Debug.Trace("[TTTD] RETIRE Reason=" + reason)
        RetireReference(oldRef)
    EndIf
EndFunction

Bool Function CurrentRequest(Int requestID, ObjectReference placedRef)
    Return requestID == generation && placedRef && activeTurret == placedRef
EndFunction

Function Deploy(Actor ownerRef)
    If !ownerRef || ownerRef != Game.GetPlayer() || !TurretBase
        Debug.Trace("[TTTD] DEPLOY_REJECT MissingOwnerOrBase", 1)
        Return
    EndIf
    If ownerRef.IsDead() || !ownerRef.Is3DLoaded()
        Return
    EndIf

    ; Each request owns its token. Old latent calls cannot publish a new turret.
    generation += 1
    Int requestID = generation
    ObjectReference prior = activeTurret
    activeTurret = None
    activeOwner = None
    deploymentCell = None
    remaining = 0.0
    modelReady = False
    modelWait = 0.0
    UnregisterForUpdate()
    RetireReference(prior)
    If requestID != generation
        Return
    EndIf

    Cell requestedCell = ownerRef.GetParentCell()
    Float facing = ownerRef.GetAngleZ()
    ObjectReference placedRef = ownerRef.PlaceAtMe(TurretBase, 1, True, True)
    If !placedRef
        Debug.Trace("[TTTD] DEPLOY_FAIL PlaceAtMe", 2)
        Debug.Notification("TTTD: Turret creation failed.")
        Return
    EndIf
    If requestID != generation
        RetireReference(placedRef)
        Return
    EndIf
    If ownerRef.GetParentCell() != requestedCell
        RetireReference(placedRef)
        Return
    EndIf

    ; Publish immediately so replacement/load cleanup also owns an in-flight spawn.
    activeTurret = placedRef
    activeOwner = ownerRef
    deploymentCell = requestedCell
    placedRef.BlockActivation(True)
    If !CurrentRequest(requestID, placedRef)
        Return
    EndIf
    placedRef.SetScale(TurretScale)
    If !CurrentRequest(requestID, placedRef)
        Return
    EndIf

    ; CP001: same elevation as the player's feet. Test on a flat, open surface.
    ; Native terrain/wall placement admission is intentionally not implemented yet.
    placedRef.MoveTo(ownerRef, Math.Sin(facing) * ForwardDistance, Math.Cos(facing) * ForwardDistance, 0.0, False)
    If !CurrentRequest(requestID, placedRef)
        Return
    EndIf
    If ownerRef.GetParentCell() != requestedCell
        Cleanup("CELL_CHANGED_DURING_DEPLOY")
        Return
    EndIf
    placedRef.SetAngle(0.0, 0.0, facing)
    If !CurrentRequest(requestID, placedRef)
        Return
    EndIf
    placedRef.Enable(False)
    If !CurrentRequest(requestID, placedRef)
        Return
    EndIf
    remaining = LifetimeSeconds
    Debug.Trace("[TTTD] DEPLOYED Generation=" + requestID + " Ref=" + placedRef + " Seconds=" + remaining + " Scale=" + TurretScale)
    Debug.Notification("TTTD: Turret deployed (summon prototype).")
    RegisterForSingleUpdate(0.5)
EndFunction

Function CleanupIfCurrent(Int requestID, ObjectReference trackedRef, String reason)
    If CurrentRequest(requestID, trackedRef)
        Cleanup(reason)
    EndIf
EndFunction

Event OnUpdate()
    Int tickGeneration = generation
    ObjectReference tracked = activeTurret
    Actor trackedOwner = activeOwner
    Cell trackedCell = deploymentCell
    Bool powerReady = EnsurePower()
    If tickGeneration != generation
        Return
    EndIf
    If !tracked
        If !powerReady && grantAttempts < 10
            grantAttempts += 1
            RegisterForSingleUpdate(2.0)
        EndIf
        Return
    EndIf
    If !trackedOwner || trackedOwner.IsDead()
        CleanupIfCurrent(tickGeneration, tracked, "OWNER_UNAVAILABLE")
        Return
    EndIf
    If trackedOwner.GetParentCell() != trackedCell
        CleanupIfCurrent(tickGeneration, tracked, "CELL_CHANGED")
        Return
    EndIf
    If !trackedOwner.Is3DLoaded()
        CleanupIfCurrent(tickGeneration, tracked, "OWNER_UNLOADED")
        Return
    EndIf
    If !CurrentRequest(tickGeneration, tracked)
        Return
    EndIf
    remaining -= 0.5
    If remaining <= 0.0
        CleanupIfCurrent(tickGeneration, tracked, "LIFETIME")
        Return
    EndIf
    If !modelReady
        Bool loaded = tracked.Is3DLoaded()
        If !CurrentRequest(tickGeneration, tracked)
            Return
        EndIf
        If loaded
            modelReady = True
            Debug.Trace("[TTTD] MODEL_READY Ref=" + tracked)
        Else
            modelWait += 0.5
            If modelWait >= 5.0
                Debug.Trace("[TTTD] MODEL_TIMEOUT Ref=" + tracked, 2)
                CleanupIfCurrent(tickGeneration, tracked, "MODEL_TIMEOUT")
                Return
            EndIf
        EndIf
    EndIf
    If CurrentRequest(tickGeneration, tracked)
        RegisterForSingleUpdate(0.5)
    EndIf
EndEvent

Function ResetOnLoad()
    Cleanup("SAVE_LOAD")
    grantAttempts = 0
    RegisterForSingleUpdate(1.0)
EndFunction
