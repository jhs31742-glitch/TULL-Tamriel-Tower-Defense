Scriptname TTTDDeployEffect extends ActiveMagicEffect

TTTDController Property Controller Auto

Event OnEffectStart(Actor akTarget, Actor akCaster)
    If Controller
        Controller.Deploy(akTarget)
    Else
        Debug.Trace("[TTTD] DEPLOY_EFFECT MissingController", 2)
    EndIf
EndEvent
