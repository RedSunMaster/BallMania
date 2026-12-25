"""The changes Tools/lobby_card.py makes in three Blueprints it doesn't own: (old text, new text) pairs, and whole new entries.
The @ shorthands are those of the .bp files. The pairs fit the graphs as they were before 26 December 2026 and are applied once
("mark" is the entry that shows it has been done); the whole entries under "extra" are written again on every run.
BP_Lobby_GM.PublishGame and BP_Lobby_PC.KeyIcon are in settings_edits.py (Tools/lobby_settings.py edits), which has to run after this one on a fresh project."""

BP_Lobby_GM = dict(
    mark="(event `PublishGame`",
    pairs=[
        # too few players for the chosen game: no start, and no countdown
        ("  (bind _playerarray (`GameStateBase.PlayerArray` _asbp_minigame_gs))\n  (if (and (not (`self.bLaunching`)) (>",
         "  (bind _playerarray (`GameStateBase.PlayerArray` _asbp_minigame_gs))\n  (bind _missing (`self.MissingPlayers`))\n  (if (and (== _missing 0) (not (`self.bLaunching`)) (>"),
        ("  (`self.CountReady`)\n  (bind _returnvalue (`KismetArrayLibrary.Array_Length` (`GameStateBase.PlayerArray` _asbp_minigame_gs)))\n  (if (and (> _returnvalue 0) (>=",
         "  (`self.CountReady`)\n  (`self.PublishHost`)\n  (bind _missing (`self.MissingPlayers`))\n  (bind _returnvalue (`KismetArrayLibrary.Array_Length` (`GameStateBase.PlayerArray` _asbp_minigame_gs)))\n  (if (and (== _missing 0) (> _returnvalue 0) (>="),
        # guests see the same game block as the host
        ("  (`@GI.LoadMinigames` _asbp_ball_mania_gi)\n  (`self.PublishSummary`))", "  (`@GI.LoadMinigames` _asbp_ball_mania_gi)\n  (`self.PublishSummary`)\n  (`self.PublishGame`))"),
        ("  (set `@GS.ReadyLeft` _asbp_minigame_gs -1)\n  (`self.PublishSummary`))", "  (set `@GS.ReadyLeft` _asbp_minigame_gs -1)\n  (`self.PublishSummary`)\n  (`self.PublishGame`))"),
        ("(`self.floatRadius`)) 200.0)) false true)))", "(`self.floatRadius`)) 200.0)) false true))\n  (`self.PublishHost`))"),
    ],
    functions=["MissingPlayers"],
    extra="""
(event `PublishHost`
  ; which seat is the host's, for the HOST tag
  (bind (_state _ok) (cast `@LGS` (`GameplayStatics.GetGameState`) :!pure true))
  (bind _pc (`GameplayStatics.GetPlayerController` 0))
  (if (and _ok (`KismetSystemLibrary.IsValid` _pc))
    (bind (_ps _isps) (cast `@PS` (`Controller.PlayerState` _pc) :!pure true))
    (if _isps
      (set `@LGS.HostSeat` _state (`@PS.BallIndex` _ps)))))

(fn `MissingPlayers`
  (returns (Missing :type Integer))
  (locals (Few :type Integer))
  ; how many more players the chosen game needs before it may start: 0 is go. Only for ONE GAME, where a game that doesn't fit used to be swapped
  ; for a random one without a word. One player alone may start anything, for testing. The party card shows the same (WBP_PartyCard.Count)
  (set `local.Few` 0)
  (bind _gi (cast `@GI` (`GameplayStatics.GetGameInstance`) :!pure true))
  (bind _num (`KismetArrayLibrary.Array_Length` (`GameStateBase.PlayerArray` (`GameplayStatics.GetGameState`))))
  (if (and (== (`@GI.LobbyMode` _gi) 0) (`KismetSystemLibrary.IsValid` (`@GI.Chosen` _gi)) (>= _num 2))
    (set `local.Few` (`KismetMathLibrary.Max` (- (`@DEF.MinPlayers` (`@GI.Chosen` _gi)) _num) 0)))
  (return (`local.Few`)))
""")

BP_Lobby_PC = dict(
    mark="(event `UpdateTags`",
    pairs=[
        ("        (`BallSessionSubsystem.InviteFriends` (subsystem `BallSessionSubsystem`)))\n",
         "        (`BallSessionSubsystem.InviteFriends` (subsystem `BallSessionSubsystem`)))\n"
         "      (if (and (or (`self.WasInputKeyJustPressed` self (struct :`KeyName` H)) (`self.WasInputKeyJustPressed` self (struct :`KeyName` Gamepad_DPad_Down))) (not (`self.PauseOpen`)) (not (`self.OtherMenuOpen`)))\n"
         "        (`self.ToggleCode`))\n"
         "      (`self.UpdateTags`)\n"),
    ],
    variables=[("FarWait", "Float (double-precision)"), ("Far1", "Float (double-precision)"), ("Far2", "Float (double-precision)"), ("bPickFar", "Boolean")],
    functions=["KeyIcon", "FromCamera"],
    extra="""
(event `self.ReadyKeys`
  ; not behind the settings menu or customise: R and Enter belong to the menu then
  (if (`self.OtherMenuOpen`)
    (set `self.ForceHeld` 0.0)
    (else
      (`parent.ReadyKeys`))))

(event `ToggleCode`
  (bind (_lobby _ok) (cast `@LOBBY` (`self.LobbyWidget`) :!pure true))
  (if _ok
    (`@LOBBY.ToggleCode` _lobby)))

(event `UpdateTags`
  ; the ready bar and its portraits run on unseen here: the party card shows the same. Minigames have their own ready bar
  (bind (_bar _ok) (cast `@READY` (`self.ReadyWidget`) :!pure true))
  (if _ok
    (`Widget.SetRenderOpacity` (`@READY.PromptCard` _bar) 0.0)
    (`Widget.SetRenderOpacity` (`@READY.Strip` _bar) 0.0))
  ; twice a second: how far the two farthest balls are. With 9 or more players those show only their mark
  (set `self.FarWait` (- (`self.FarWait`) (`GameplayStatics.GetWorldDeltaSeconds`)))
  (set `self.bPickFar` (<= (`self.FarWait`) 0.0))
  (bind _balls (`GameplayStatics.GetAllActorsOfClass` "/Game/BallMania/Core/Characters/BP_Character.BP_Character_C"))
  (if (`self.bPickFar`)
    (set `self.FarWait` 0.5)
    (set `self.Far1` 0.0)
    (set `self.Far2` 0.0)
    (for _one _balls
      (`self.NoteFar` (`self.FromCamera` _one))))
  (for _two _balls
    (bind (_ball _isball) (cast `@CHAR` _two :!pure true))
    (if _isball
      (bind (_ps _isps) (cast `@PS` (`Pawn.PlayerState` _ball) :!pure true))
      (if (and _isps (`KismetSystemLibrary.IsValid` _ps))
        (`self.TagBall` _ball _ps)))))

(event `NoteFar`
  (params (Dist :type "Float (double-precision)"))
  (if (> Dist (`self.Far1`))
    (set `self.Far2` (`self.Far1`))
    (set `self.Far1` Dist)
    (elif (> Dist (`self.Far2`))
      (set `self.Far2` Dist))))

(fn `FromCamera`
  (params (Ball :type "Actor Object Reference"))
  (returns (Dist :type "Float (double-precision)"))
  (return (`KismetMathLibrary.VSize` (- (`self.K2_GetActorLocation` Ball) (`PlayerCameraManager.GetCameraLocation` (`self.PlayerCameraManager`))))))

(event `TagBall`
  (params (Ball :type "@CHAR Object Reference") (Player :type "@PS Object Reference"))
  ; in the lobby a ball's name has a ready mark in front of it: WBP_LobbyTag takes the place of WBP_NameTag. BP_Character still hides your own
  (bind (_tag _istag) (cast `@LTAG` (`WidgetComponent.GetWidget` (`@CHAR.NameTag` Ball)) :!pure true))
  (if _istag
    (if (`self.bPickFar`)
      (set `@LTAG.bFar` _tag (and (>= (`KismetArrayLibrary.Array_Length` (`GameStateBase.PlayerArray` (`GameplayStatics.GetGameState`))) 9) (>= (`self.FromCamera` Ball) (`self.Far2`)))))
    (bind (_gs _isgs) (cast `@GS` (`GameplayStatics.GetGameState`) :!pure true))
    (if _isgs
      (`@LTAG.SetTag` _tag (`@GS.BallName` _gs (`@PS.BallIndex` Player)) (`@PS.bReady` Player)))
    (else
      (bind _new (`|CreateWidget` "/Game/BallMania/Lobby/UI/WBP_LobbyTag.WBP_LobbyTag_C" self))
      (`WidgetComponent.SetWidget` (`@CHAR.NameTag` Ball) _new))))
""")

WBP_StationPrompt = dict(
    mark="(event `SlideIn`",
    pairs=[
        ("  ; the station's sign: always shows its name; the key card pops up while your ball is on its pad\n",
         "  ; the station's sign: always shows its name. The key and what it does are a button in the lobby's strip (WBP_LobbyStrip); the old key card stays hidden\n"),
        ("    (if Focused\n      (`self.SetVisibility` (`self.PromptCard`) \"HitTestInvisible\")\n      (else\n        (`self.SetVisibility` (`self.PromptCard`) \"Hidden\")))))",
         "    (`self.SetVisibility` (`self.PromptCard`) \"Collapsed\")))"),
        ("(< _returnvalue (`self.FlashUntil`))))))", "(< _returnvalue (`self.FlashUntil`)))))\n  (`self.SlideIn` MyGeometry))"),
    ],
    variables=[(n, "Float (double-precision)") for n in ("ScreenWide", "SignLeft", "SignWide", "SignMiddle", "Slide", "Shown", "CardEdge")],
    extra="""
(event `self.Construct`
  (set `self.CardEdge` 610.0)
  (set `self.Shown` 1.0)
  (`self.SetVisibility` (`self.PromptCard`) "Collapsed"))

(event `SlideIn`
  (params (Geo :type "Geometry Structure"))
  ; a sign that would stand behind the party card (CardEdge from the right) or past the left edge slides along to it, and fades once its pad is off the picture
  (bind (_pixel _place) (`SlateBlueprintLibrary.LocalToViewport` Geo (`KismetMathLibrary.MakeVector2D` 0.0 0.0)))
  (bind (_left _top) (`KismetMathLibrary.BreakVector2D` _place))
  (bind (_wide _high) (`KismetMathLibrary.BreakVector2D` (`SlateBlueprintLibrary.GetLocalSize` Geo)))
  (bind (_screen _screenhigh) (`KismetMathLibrary.BreakVector2D` (`WidgetLayoutLibrary.GetViewportSize`)))
  (set `self.ScreenWide` (/ _screen (`KismetMathLibrary.FMax` (`WidgetLayoutLibrary.GetViewportScale`) 0.01)))
  (set `self.SignLeft` _left)
  (set `self.SignWide` _wide)
  (set `self.SignMiddle` (+ (`self.SignLeft`) (* 0.5 (`self.SignWide`))))
  (set `self.Slide` (- (`KismetMathLibrary.FClamp` (`self.SignLeft`) 30.0 (`KismetMathLibrary.FMax` 30.0 (- (`self.ScreenWide`) (+ (`self.CardEdge`) (`self.SignWide`))))) (`self.SignLeft`)))
  (`self.SetRenderTranslation` (`self.NameText`) (`KismetMathLibrary.MakeVector2D` (`self.Slide`) 0.0))
  (set `self.Shown` (`KismetMathLibrary.SelectFloat` 1.0 0.0 (and (> (`self.SignMiddle`) -60.0) (< (`self.SignMiddle`) (+ (`self.ScreenWide`) 60.0)))))
  (`self.SetRenderOpacity` (`self.NameText`) (`KismetMathLibrary.FInterpTo` (`self.GetRenderOpacity` (`self.NameText`)) (`self.Shown`) (`GameplayStatics.GetWorldDeltaSeconds`) 12.0)))
""")
