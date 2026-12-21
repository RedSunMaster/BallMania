(event `self.Tick`
  (params (MyGeometry :type "Geometry Structure") (InDeltaTime :type "Float (single-precision)"))
  (if (`KismetSystemLibrary.IsValid` (`GameplayStatics.GetGameState`))
    (bind (_gs _gsok) (cast `/Game/BallMania/Minigames/Core/BP_Minigame_GS` (`GameplayStatics.GetGameState`) :!pure true))
    (bind (_pc _pcok) (cast `/Game/BallMania/Core/Engine/BP_PlayerController_Base` (`self.GetOwningPlayer` self) :!pure true))
    (if (and _gsok _pcok)
      (`self.Draw` _gs _pc)
      (else
        (`self.ShowAll` false)))
    (else
      (`self.ShowAll` false))))

(event `ShowAll`
  (params (bOn :type Boolean))
  ; the screen covers the old intro card, title and ready strip, so they fade out under it and come back for 3, 2, 1
  (`self.ShowPart` (`self.Whole`) bOn)
  (`self.Fade` (`self.U0`) bOn)
  (`self.Fade` (`self.U1`) bOn)
  (`self.Fade` (`self.U2`) bOn))

(event `Fade`
  (params (Under :type "UserWidget Object Reference") (bOn :type Boolean))
  (if (`KismetSystemLibrary.IsValid` Under)
    (`self.SetRenderOpacity` Under (`KismetMathLibrary.SelectFloat` 0.0 1.0 bOn))))

(event `ShowPart`
  (params (Part :type "Widget Object Reference") (bShow :type Boolean))
  (if bShow
    (`self.SetVisibility` Part "HitTestInvisible")
    (else
      (`self.SetVisibility` Part "Collapsed"))))

(event `Draw`
  (params (GS :type "/Game/BallMania/Minigames/Core/BP_Minigame_GS Object Reference") (PC :type "/Game/BallMania/Core/Engine/BP_PlayerController_Base Object Reference"))
  ; shown from arriving in the game until the match starts (everyone ready, or the host's start). The intro sweep and countdown then have the screen
  ; bOff: the owner has no briefing (BP_Board_PC sets it: the board would flash it up on arrival). The board game
  ; state is checked too, for any controller still carried over from the last map (seamless travel) on arrival
  (if (and (not (`self.bOff`)) (not (`KismetMathLibrary.ClassIsChildOf` (`GameplayStatics.GetObjectClass` GS) "/Game/BallMania/Board/Core/BP_Board_GS.BP_Board_GS_C")) (`KismetSystemLibrary.IsValid` (`/Game/BallMania/Minigames/Core/BP_Minigame_GS.Definition` GS)) (== (`/Game/BallMania/Minigames/Core/BP_Minigame_GS.Phase` GS) 0) (`/Game/BallMania/Minigames/Core/BP_Minigame_GS.LobbyOpen` GS))
    (`self.ShowAll` true)
    (`self.DrawInfo` GS PC)
    (`self.DrawFoot` GS PC)
    (else
      (`self.ShowAll` false))))

(event `DrawInfo`
  (params (GS :type "/Game/BallMania/Minigames/Core/BP_Minigame_GS Object Reference") (PC :type "/Game/BallMania/Core/Engine/BP_PlayerController_Base Object Reference"))
  (bind _def (`/Game/BallMania/Minigames/Core/BP_Minigame_GS.Definition` GS))
  (bind _timeleft (`/Game/BallMania/Minigames/Core/BP_Minigame_GS.TimeLeft` GS))
  (`TextBlock.SetText` (`self.Title`) (`KismetTextLibrary.Conv_StringToText` (`KismetStringLibrary.ToUpper` (`/Game/BallMania/Minigames/Core/BP_MinigameDefinition.DisplayName` _def))))
  (`TextBlock.SetText` (`self.HowText`) (`KismetTextLibrary.Conv_StringToText` (`/Game/BallMania/Minigames/Core/BP_MinigameDefinition.HowToPlay` _def)))
  (`TextBlock.SetText` (`self.TagText`) (`KismetTextLibrary.Conv_StringToText` (`/Game/BallMania/Minigames/Core/BP_MinigameDefinition.Tagline` _def)))
  (`TextBlock.SetText` (`self.ModeText`) (`KismetTextLibrary.Conv_StringToText` (`|GetArrayItem` (`|MakeArray` "ONE GAME" "SHOWDOWN" "FIRST TO COOKIES" "BOARD" "BOARD MINIGAME") (`KismetMathLibrary.Clamp` (`/Game/BallMania/Minigames/Core/BP_Minigame_GS.MatchType` GS) 0 4))))
  (`self.ShowPart` (`self.TimePill`) (> _timeleft 0))
  (`TextBlock.SetText` (`self.TimeText`) (`KismetTextLibrary.Conv_StringToText` (`KismetStringLibrary.Concat_StrStr` (`KismetStringLibrary.Conv_IntToString` _timeleft) " SEC")))
  (if (`/Game/BallMania/Core/Engine/BP_PlayerController_Base.bCanBoost` PC)
    (set `self.bHasBoost` true))
  (`self.ShowPart` (`self.CtlJump`) (`/Game/BallMania/Core/Engine/BP_PlayerController_Base.bCanJump` PC))
  (`self.ShowPart` (`self.CtlBoost`) (`self.bHasBoost`))
  (if (!= _def (`self.ShownDef`))
    (set `self.ShownDef` _def)
    (if (`KismetSystemLibrary.IsValid` (`/Game/BallMania/Minigames/Core/BP_MinigameDefinition.CatalogueArt` _def))
      (`Image.SetBrushFromTexture` (`self.ClipImage`) (`/Game/BallMania/Minigames/Core/BP_MinigameDefinition.CatalogueArt` _def) true))))

(event `DrawFoot`
  (params (GS :type "/Game/BallMania/Minigames/Core/BP_Minigame_GS Object Reference") (PC :type "/Game/BallMania/Core/Engine/BP_PlayerController_Base Object Reference"))
  (bind _players (`GameStateBase.PlayerArray` GS))
  (bind _n (`KismetArrayLibrary.Array_Length` _players))
  (bind _check (`/Game/BallMania/Minigames/Core/BP_Minigame_GS.bReadyCheck` GS))
  (bind _host (`Actor.HasAuthority` PC))
  (if (not (`KismetSystemLibrary.IsValid` (`self.StudioRef`)))
    (set `self.StudioRef` (cast `/Game/BallMania/Lobby/BP_BallStudio` (`GameplayStatics.GetActorOfClass` "/Game/BallMania/Lobby/BP_BallStudio.BP_BallStudio_C") :!pure true)))
  (if (!= (`PanelWidget.GetChildrenCount` (`self.Strip`)) _n)
    (`PanelWidget.ClearChildren` (`self.Strip`))
    (for _i (range _n)
      (bind _card (`|CreateWidget` "/Game/BallMania/Lobby/WBP_ReadyCard.WBP_ReadyCard_C" (`self.GetOwningPlayer` self)))
      (`UniformGridPanel.AddChildToUniformGrid` (`self.Strip`) _card (/ _i 6) (mod _i 6))))
  (set `self.ReadyCount` 0)
  (for _ps _players
    (bind (_mps _mpsok) (cast `/Game/BallMania/Minigames/Core/BP_Minigame_PS` _ps :!pure true))
    (if _mpsok
      (if (`/Game/BallMania/Minigames/Core/BP_Minigame_PS.bReady` _mps)
        (set `self.ReadyCount` (+ (`self.ReadyCount`) 1)))))
  (for _j (range _n)
    (bind _rc (cast `/Game/BallMania/Lobby/WBP_ReadyCard` (`PanelWidget.GetChildAt` (`self.Strip`) _j) :!pure true))
    (set `/Game/BallMania/Lobby/WBP_ReadyCard.Player` _rc (cast `/Game/BallMania/Minigames/Core/BP_Minigame_PS` (`|GetArrayItem` _players _j) :!pure true))
    (set `/Game/BallMania/Lobby/WBP_ReadyCard.StudioRef` _rc (`self.StudioRef`)))
  ; ready check on: a count of ticks, your ready prompt, and the host can still start early.
  ; ready check off: the host starts the game when everyone has read the card; guests are told to wait
  (`TextBlock.SetText` (`self.ReadyCountText`) (`KismetTextLibrary.Conv_StringToText` (`KismetMathLibrary.SelectString` (`KismetStringLibrary.Concat_StrStr` (`KismetStringLibrary.Conv_IntToString` (`self.ReadyCount`)) (`KismetStringLibrary.Concat_StrStr` " / " (`KismetStringLibrary.Concat_StrStr` (`KismetStringLibrary.Conv_IntToString` _n) " READY"))) (`KismetStringLibrary.Concat_StrStr` (`KismetStringLibrary.Conv_IntToString` _n) (`KismetMathLibrary.SelectString` " PLAYER" " PLAYERS" (== _n 1))) _check)))
  (`self.ShowPart` (`self.ReadyPill`) (or _check _host))
  (`self.ShowPart` (`self.HostLine`) (and _check _host))
  (`self.ShowPart` (`self.WaitText`) (and (not _check) (not _host)))
  ; a client's own player state arrives a moment after its controller
  (bind (_mine _mineok) (cast `/Game/BallMania/Minigames/Core/BP_Minigame_PS` (`Controller.PlayerState` PC) :!pure true))
  (if _check
    (if _mineok
      (`/Game/BallMania/UI/WBP_PromptLine.SetLine` (`self.ReadyLine`) (`KismetMathLibrary.SelectString` "Ready!   {ready} to cancel" "{ready}   Ready" (`/Game/BallMania/Minigames/Core/BP_Minigame_PS.bReady` _mine))))
    (else
      (`/Game/BallMania/UI/WBP_PromptLine.SetLine` (`self.ReadyLine`) "{start}   Hold to start"))))

(event `DrawReady` :!delete)
