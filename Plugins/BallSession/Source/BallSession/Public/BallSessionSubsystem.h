#pragma once

#include "CoreMinimal.h"
#include "Subsystems/GameInstanceSubsystem.h"
#include "BallSessionSubsystem.generated.h"

class FBallSteamLobby;

/**
 * Hosting and joining for Ball Mania. With Steam running, a game is a Steam lobby and its join code is the lobby's
 * ID in short form, so joining needs no lobby search and works at any distance. Without Steam (including Play In
 * Editor) the same calls fall back to joining by IP address.
 */
UCLASS()
class BALLSESSION_API UBallSessionSubsystem : public UGameInstanceSubsystem
{
	GENERATED_BODY()

public:
	virtual void Initialize(FSubsystemCollectionBase& Collection) override;
	virtual void Deinitialize() override;

	/** True when Steam is running and the game is signed in to it. */
	UFUNCTION(BlueprintPure, Category = "Ball Session")
	bool IsSteam() const;

	/** Opens the map as a listen server, creating a Steam lobby first when Steam is available. */
	UFUNCTION(BlueprintCallable, Category = "Ball Session")
	void HostLobby(const FString& MapPath, int32 MaxPlayers = 12);

	/** Takes a join code, or an IP address. */
	UFUNCTION(BlueprintCallable, Category = "Ball Session")
	void JoinLobby(const FString& CodeOrAddress);

	/** Opens the Steam overlay to invite friends. */
	UFUNCTION(BlueprintCallable, Category = "Ball Session")
	void InviteFriends();

	UFUNCTION(BlueprintCallable, Category = "Ball Session")
	void LeaveLobby();

	/** Empty unless hosting or in a Steam lobby. */
	UFUNCTION(BlueprintPure, Category = "Ball Session")
	FString GetJoinCode() const;

	/** The latest problem or progress message, for menus. */
	UFUNCTION(BlueprintPure, Category = "Ball Session")
	FString GetStatus() const { return Status; }

	static FString CodeFromId(uint32 Id);
	static bool IdFromCode(const FString& Code, uint32& OutId);

private:
	friend class FBallSteamLobby;

	void OpenHostMap();
	void Travel(const FString& Address);

	TSharedPtr<FBallSteamLobby> Lobby;
	FString HostMapPath;
	FString Status;
};
