using UnrealBuildTool;

public class CyradilTarget : TargetRules
{
    public CyradilTarget(TargetInfo Target) : base(Target)
    {
        Type = TargetType.Game;
        DefaultBuildSettings = BuildSettingsVersion.Latest;
        IncludeOrderVersion = EngineIncludeOrderVersion.Latest;
        ExtraModuleNames.Add("Cyradil");
    }
}
