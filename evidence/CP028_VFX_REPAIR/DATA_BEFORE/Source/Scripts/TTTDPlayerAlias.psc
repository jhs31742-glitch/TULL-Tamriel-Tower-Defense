Scriptname TTTDPlayerAlias extends ReferenceAlias

Event OnPlayerLoadGame()
    TTTDController manager = GetOwningQuest() as TTTDController
    If manager
        manager.ResetOnLoad()
    EndIf
EndEvent
