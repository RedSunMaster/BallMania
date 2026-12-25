"""The changes Tools/lobby_settings.py makes in two Blueprints of the party card's work: (old text, new text) pairs, applied once each.
The @ shorthands are those of the .bp files. A pair whose new text is already there is skipped."""

BP_Lobby_GM = dict(
    variables=[("PoolList", "[]@DEF Object Reference"), ("PoolCount", "Integer")],
    pairs=[],
    extra="""
(event `PublishGame`
  ; the host's choices for the party card and the GAME SETTINGS screen, on every machine (BP_Lobby_GS)
  (bind _gi (cast `@GI` (`GameplayStatics.GetGameInstance`) :!pure true))
  (bind (_state _ok) (cast `@LGS` (`GameplayStatics.GetGameState`) :!pure true))
  (if _ok
    (set `@LGS.Mode` _state (`@GI.LobbyMode` _gi))
    (set `@LGS.Length` _state (`|GetArrayItem` (`|MakeArray` 1 (`@GI.ShowdownGames` _gi) (`@GI.PointTarget` _gi) (`@GI.BoardRounds` _gi) (`@GI.BoardRounds` _gi)) (`KismetMathLibrary.Clamp` (`@GI.LobbyMode` _gi) 0 4)))
    (set `@LGS.Cookies` _state (`@GI.BoardJarTarget` _gi))
    (set `@LGS.Chosen` _state (`@GI.Chosen` _gi))
    (set `@LGS.ReadyCheck` _state (`@GI.ReadySeconds` _gi))
    ; how many minigames are in, and the first ten for their pictures
    (set `self.PoolCount` 0)
    (`KismetArrayLibrary.Array_Clear` (`self.PoolList`))
    (for _one (`@GI.All` _gi)
      (if (not (`KismetArrayLibrary.Array_Contains` (`@GI.Excluded` _gi) _one))
        (set `self.PoolCount` (+ (`self.PoolCount`) 1))
        (if (<= (`self.PoolCount`) 10)
          (`KismetArrayLibrary.Array_Add` (`self.PoolList`) _one))))
    (set `@LGS.PoolOn` _state (`self.PoolCount`))
    (set `@LGS.PoolAll` _state (`KismetArrayLibrary.Array_Length` (`@GI.All` _gi)))
    (set `@LGS.Pool` _state (`self.PoolList`))))
""")

BP_Lobby_PC = dict(
    variables=[],
    pairs=[
        # everybody may open the settings; only the host can change them (WBP_HostMenu.bView)
        ("(if (and (`self.HasAuthority`) (or (`self.WasInputKeyJustPressed` self (struct :`KeyName` Tab)) (`self.WasInputKeyJustPressed` self (struct :`KeyName` Gamepad_Special_Left))))\n",
         "(if (or (`self.WasInputKeyJustPressed` self (struct :`KeyName` Tab)) (`self.WasInputKeyJustPressed` self (struct :`KeyName` Gamepad_Special_Left)))\n"),
        ("    (if (`self.HasAuthority`)\n      (`self.ToggleHostMenu`)\n      (else\n        (`@STATION.Flash` (`self.FocusStation`) \"ONLY THE HOST CAN\")))\n",
         "    (`self.ToggleHostMenu`)\n"),
        ("(`KismetMathLibrary.SelectString` (`KismetMathLibrary.SelectString` (`KismetMathLibrary.SelectString` \"CLOSE\" \"CHANGE SETTINGS\" (`KismetSystemLibrary.IsValid` (`self.HostMenu`))) \"HOST ONLY\" (`self.HasAuthority`)) \"CUSTOMISE\"",
         "(`KismetMathLibrary.SelectString` \"GAME SETTINGS\" \"CUSTOMISE\""),
        # the menu tells everybody each pick itself now
        ("      (`self.NoteFar` _dist))\n    ; and the host tells everybody the game: one picked on the settings menu's shelf is not announced when the whole menu is closed from there\n    (if _bsuccess_2\n      (`@LGM.PublishGame` _asbp_lobby_gm)))\n",
         "      (`self.NoteFar` _dist)))\n"),
        ("  (bind (_asbp_lobby_gm _bsuccess_2) (cast `@LGM` (`GameplayStatics.GetGameMode`) :!pure true))\n  ; the ready bar and", "  ; the ready bar and"),
    ],
    extra="""
(fn `KeyIcon`
  (params (Action :type String))
  (returns (Icon :type "Texture2D Object Reference"))
  ; three only the lobby has: {code}, show and hide the join code; {arrows}, move in a menu; {click}, the left mouse button (nothing on a pad)
  (if (`KismetStringLibrary.EqualEqual_StrStr` Action "code")
    (return (cast `Texture2D` (`KismetMathLibrary.SelectObject` (`KismetMathLibrary.SelectObject` "/Game/BallMania/UI/Prompts/PlayStation/T_PS_Dpad_Down.T_PS_Dpad_Down" "/Game/BallMania/UI/Prompts/Xbox/T_Xbox_Dpad_Down.T_Xbox_Dpad_Down" (== (`self.PadGlyphs`) 1)) "/Game/BallMania/UI/Prompts/Keyboard/T_Key_H.T_Key_H" (`self.bUsingGamepad`)) :!pure true))
    (elif (`KismetStringLibrary.EqualEqual_StrStr` Action "arrows")
      (return (cast `Texture2D` (`KismetMathLibrary.SelectObject` (`KismetMathLibrary.SelectObject` "/Game/BallMania/UI/Prompts/PlayStation/T_PS_L_Move.T_PS_L_Move" "/Game/BallMania/UI/Prompts/Xbox/T_Xbox_L_Move.T_Xbox_L_Move" (== (`self.PadGlyphs`) 1)) "/Game/BallMania/UI/Prompts/Keyboard/T_Key_Arrows.T_Key_Arrows" (`self.bUsingGamepad`)) :!pure true))
      (elif (`KismetStringLibrary.EqualEqual_StrStr` Action "click")
        (return (cast `Texture2D` (`KismetMathLibrary.SelectObject` null "/Game/BallMania/UI/Prompts/Keyboard/T_Key_Mouse_Left.T_Key_Mouse_Left" (`self.bUsingGamepad`)) :!pure true))
        (else
          (bind _icon (`parent.KeyIcon` Action))
          (return _icon))))))
""")
