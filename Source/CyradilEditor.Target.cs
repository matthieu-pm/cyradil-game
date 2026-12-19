using UnrealBuildTool;

public class CyradilEditorTarget : TargetRules
{
    public CyradilEditorTarget(TargetInfo Target) : base(Target)
    {
        Type = TargetType.Editor;
        DefaultBuildSettings = BuildSettingsVersion.Latest;
        IncludeOrderVersion = EngineIncludeOrderVersion.Latest;
        ExtraModuleNames.Add("Cyradil");
    }
}
