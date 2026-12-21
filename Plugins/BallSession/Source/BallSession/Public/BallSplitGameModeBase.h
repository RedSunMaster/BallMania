#pragma once

#include "CoreMinimal.h"
#include "GameFramework/GameModeBase.h"
#include "BallSplitGameModeBase.generated.h"

/** Native parent for BP_Base_GM. Keep all game rules in the Blueprint. */
UCLASS(Abstract, Blueprintable)
class BALLSESSION_API ABallSplitGameModeBase : public AGameModeBase
{
    GENERATED_BODY()

public:
    virtual void SwapPlayerControllers(APlayerController* OldPC, APlayerController* NewPC) override;
};
