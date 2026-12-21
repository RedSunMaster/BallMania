#include "BallSplitGameModeBase.h"
#include "GameFramework/PlayerController.h"

void ABallSplitGameModeBase::SwapPlayerControllers(APlayerController* OldPC, APlayerController* NewPC)
{
    // UE 5.9 copies NetPlayerIndex but omits the split join identifier used by
    // UChildConnection::HandleClientPlayer. Set it before SetPlayer can send RPCs.
    if (IsValid(OldPC) && IsValid(NewPC) && OldPC->NetPlayerIndex != 0)
    {
        NewPC->SetLocalPlayerConnectionIdentifier(OldPC->GetLocalPlayerConnectionIdentifier());
    }
    Super::SwapPlayerControllers(OldPC, NewPC);
}
