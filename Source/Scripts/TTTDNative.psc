Scriptname TTTDNative Hidden
Int Function GetVersion() Global Native
Function Attach(ObjectReference turretRef, Float lifetime) Global Native
Float Function Remaining(ObjectReference turretRef) Global Native
Function Detach(ObjectReference turretRef) Global Native
Function OpenPanel() Global Native
Function BuffAll() Global Native
Function SyncProgress() Global Native

Function AcceptCombatProxy(ObjectReference turretRef, Actor combatActor) Global Native

Bool Function CanExecuteTaunt(Actor enemyRef, Actor turretRef, Int requestID) Global Native
