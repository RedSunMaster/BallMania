#include "BallSessionSubsystem.h"

#include "Async/Async.h"
#include "BallJoinCode.h"
#include "Engine/Engine.h"
#include "Engine/GameInstance.h"
#include "GameFramework/PlayerController.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "Modules/ModuleManager.h"
#include "OnlineSubsystem.h"

THIRD_PARTY_INCLUDES_START
#include "steam/steam_api.h"
THIRD_PARTY_INCLUDES_END

IMPLEMENT_MODULE(FDefaultModuleImpl, BallSession)

namespace
{
	// The upper half of every Steam lobby ID is the same, so the lower half identifies it
	CSteamID LobbyFromAccount(uint32 Account)
	{
		return CSteamID(Account, k_EChatInstanceFlagLobby | k_EChatInstanceFlagMMSLobby, k_EUniversePublic, k_EAccountTypeChat);
	}
}

/** Steam's callbacks arrive on the online thread, so each one hops to the game thread before doing anything. */
class FBallSteamLobby : public TSharedFromThis<FBallSteamLobby>
{
public:
	explicit FBallSteamLobby(UBallSessionSubsystem* InOwner)
		: Owner(InOwner)
		, JoinRequested(this, &FBallSteamLobby::OnJoinRequested)
	{
	}

	TWeakObjectPtr<UBallSessionSubsystem> Owner;
	CSteamID Current;

	void Create(int32 MaxPlayers)
	{
		Created.Set(SteamMatchmaking()->CreateLobby(k_ELobbyTypePublic, MaxPlayers), this, &FBallSteamLobby::OnCreated);
	}

	void Join(CSteamID Id)
	{
		Entered.Set(SteamMatchmaking()->JoinLobby(Id), this, &FBallSteamLobby::OnEntered);
	}

	void Leave()
	{
		if (Current.IsValid())
		{
			SteamMatchmaking()->LeaveLobby(Current);
			SteamFriends()->ClearRichPresence();
			Current.Clear();
		}
	}

private:
	void OnGameThread(TFunction<void(FBallSteamLobby&, UBallSessionSubsystem&)> Work)
	{
		AsyncTask(ENamedThreads::GameThread, [Weak = AsWeak(), Work = MoveTemp(Work)]()
		{
			if (TSharedPtr<FBallSteamLobby> Self = Weak.Pin())
			{
				if (UBallSessionSubsystem* Subsystem = Self->Owner.Get())
				{
					Work(*Self, *Subsystem);
				}
			}
		});
	}

	void OnCreated(LobbyCreated_t* Result, bool bFailed)
	{
		const bool bOk = !bFailed && Result->m_eResult == k_EResultOK;
		const uint64 Id = bOk ? Result->m_ulSteamIDLobby : 0;
		OnGameThread([bOk, Id](FBallSteamLobby& Self, UBallSessionSubsystem& Subsystem)
		{
			if (bOk)
			{
				Self.Current = CSteamID(static_cast<uint64>(Id));
				// lets friends join from their friends list
				const FString Connect = FString::Printf(TEXT("+connect_lobby %llu"), Id);
				SteamFriends()->SetRichPresence("connect", TCHAR_TO_UTF8(*Connect));
				Subsystem.Status.Reset();
			}
			else
			{
				Subsystem.Status = TEXT("Steam couldn't make a lobby, so there is no join code.");
			}
			Subsystem.OpenHostMap();
		});
	}

	void OnEntered(LobbyEnter_t* Result, bool bFailed)
	{
		const bool bOk = !bFailed && Result->m_EChatRoomEnterResponse == k_EChatRoomEnterResponseSuccess;
		const uint64 Id = bOk ? Result->m_ulSteamIDLobby : 0;
		OnGameThread([bOk, Id](FBallSteamLobby& Self, UBallSessionSubsystem& Subsystem)
		{
			if (!bOk)
			{
				Subsystem.Status = TEXT("No game found with that code.");
				return;
			}
			Self.Current = CSteamID(static_cast<uint64>(Id));
			const CSteamID Host = SteamMatchmaking()->GetLobbyOwner(Self.Current);
			Subsystem.Status = TEXT("Joining...");
			Subsystem.Travel(FString::Printf(TEXT("steam.%llu:7777"), Host.ConvertToUint64()));
		});
	}

	// accepted an invite, or pressed Join on a friend, while the game is running
	CCallback<FBallSteamLobby, GameLobbyJoinRequested_t> JoinRequested;
	void OnJoinRequested(GameLobbyJoinRequested_t* Request)
	{
		const uint64 Id = Request->m_steamIDLobby.ConvertToUint64();
		OnGameThread([Id](FBallSteamLobby& Self, UBallSessionSubsystem&)
		{
			Self.Leave();
			Self.Join(CSteamID(static_cast<uint64>(Id)));
		});
	}

	CCallResult<FBallSteamLobby, LobbyCreated_t> Created;
	CCallResult<FBallSteamLobby, LobbyEnter_t> Entered;
};

void UBallSessionSubsystem::Initialize(FSubsystemCollectionBase& Collection)
{
	Super::Initialize(Collection);

	// Creating the Steam online subsystem is what starts the Steam API
	if (IOnlineSubsystem::Get(FName(TEXT("STEAM"))) && SteamMatchmaking() && SteamUser())
	{
		Lobby = MakeShared<FBallSteamLobby>(this);

		// Steam starts the game with this when an invite is accepted while it is closed
		uint64 Invited = 0;
		FString Value;
		if (FParse::Value(FCommandLine::Get(), TEXT("+connect_lobby "), Value))
		{
			LexFromString(Invited, *Value);
		}
		if (Invited != 0)
		{
			Lobby->Join(CSteamID(static_cast<uint64>(Invited)));
		}
	}
}

void UBallSessionSubsystem::Deinitialize()
{
	LeaveLobby();
	Lobby.Reset();
	Super::Deinitialize();
}

bool UBallSessionSubsystem::IsSteam() const
{
	return Lobby.IsValid();
}

void UBallSessionSubsystem::HostLobby(const FString& MapPath, int32 MaxPlayers)
{
	HostMapPath = MapPath;
	Status.Reset();
	if (Lobby)
	{
		Lobby->Leave();
		Status = TEXT("Creating lobby...");
		Lobby->Create(FMath::Clamp(MaxPlayers, 2, 250));
	}
	else
	{
		OpenHostMap();
	}
}

void UBallSessionSubsystem::JoinLobby(const FString& CodeOrAddress)
{
	const FString Text = CodeOrAddress.TrimStartAndEnd();
	uint32 Account = 0;
	// Dots also separate words. Try the code first, even when Steam is offline.
	const bool bIsCode = IdFromCode(Text, Account);
	if (!bIsCode && (Text.Contains(TEXT(".")) || Text.Contains(TEXT(":")) || Text.Equals(TEXT("localhost"), ESearchCase::IgnoreCase)))
	{
		Status = TEXT("Joining...");
		Travel(Text);
	}
	else if (!Lobby)
	{
		Status = TEXT("Join codes need Steam. Type the host's IP address instead.");
	}
	else if (bIsCode)
	{
		Status = TEXT("Looking for the game...");
		Lobby->Leave();
		Lobby->Join(LobbyFromAccount(Account));
	}
	else
	{
		Status = TEXT("That doesn't look like a join code.");
	}
}

void UBallSessionSubsystem::InviteFriends()
{
	if (Lobby && Lobby->Current.IsValid())
	{
		SteamFriends()->ActivateGameOverlayInviteDialog(Lobby->Current);
	}
}

void UBallSessionSubsystem::LeaveLobby()
{
	if (Lobby)
	{
		Lobby->Leave();
	}
}

FString UBallSessionSubsystem::GetJoinCode() const
{
	return Lobby && Lobby->Current.IsValid() ? CodeFromId(Lobby->Current.GetAccountID()) : FString();
}

FString UBallSessionSubsystem::CodeFromId(uint32 Id)
{
	const std::string Code = BallJoinCode::Encode(Id);
	return FString(UTF8_TO_TCHAR(Code.c_str()));
}

bool UBallSessionSubsystem::IdFromCode(const FString& Code, uint32& OutId)
{
	const FTCHARToUTF8 Utf8(*Code, Code.Len());
	return BallJoinCode::Decode(std::string_view(Utf8.Get(), Utf8.Length()), OutId);
}

void UBallSessionSubsystem::OpenHostMap()
{
	UGameplayStatics::OpenLevel(GetGameInstance(), FName(*HostMapPath), true, TEXT("listen"));
}

void UBallSessionSubsystem::Travel(const FString& Address)
{
	if (APlayerController* Player = GetGameInstance()->GetFirstLocalPlayerController())
	{
		Player->ClientTravel(Address, TRAVEL_Absolute);
	}
}
