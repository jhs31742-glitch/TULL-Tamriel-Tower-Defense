Scriptname TTTDPanelEffect extends ActiveMagicEffect

Event OnEffectStart(Actor akTarget, Actor akCaster)
    If akTarget == Game.GetPlayer()
        TTTDNative.OpenPanel()
    EndIf
EndEvent
