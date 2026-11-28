Scriptname TTTDOverdriveEffect extends ActiveMagicEffect

Event OnEffectStart(Actor akTarget, Actor akCaster)
    If akTarget == Game.GetPlayer()
        TTTDNative.BuffAll()
    EndIf
EndEvent
