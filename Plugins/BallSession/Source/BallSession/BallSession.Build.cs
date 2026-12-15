using UnrealBuildTool;

public class BallSession : ModuleRules
{
	public BallSession(ReadOnlyTargetRules Target) : base(Target)
	{
		PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;

		PublicDependencyModuleNames.AddRange(new string[] { "Core", "CoreUObject", "Engine" });
		PrivateDependencyModuleNames.AddRange(new string[] { "OnlineSubsystem", "SteamShared" });
		AddEngineThirdPartyPrivateStaticDependencies(Target, "Steamworks");
	}
}
