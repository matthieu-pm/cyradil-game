using UnrealBuildTool;

public class Cyradil : ModuleRules
{
    public Cyradil(ReadOnlyTargetRules Target) : base(Target)
    {
        // Several files share helper names, which clash when they are compiled as one.
        bUseUnity = false;
        PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
        bUseUnity = false;
        PublicDependencyModuleNames.AddRange(new[] {
            "Core", "CoreUObject", "Engine", "InputCore", "ProceduralMeshComponent"
        });
        PrivateDependencyModuleNames.AddRange(new[] { "Slate", "SlateCore", "MeshDescription", "StaticMeshDescription", "MeshConversion", "RHI" });
    }
}
