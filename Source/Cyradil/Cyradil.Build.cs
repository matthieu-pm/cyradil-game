using UnrealBuildTool;

public class Cyradil : ModuleRules
{
    public Cyradil(ReadOnlyTargetRules Target) : base(Target)
    {
        PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
        PublicDependencyModuleNames.AddRange(new[] {
            "Core", "CoreUObject", "Engine", "InputCore", "ProceduralMeshComponent"
        });
        PrivateDependencyModuleNames.AddRange(new[] { "Slate", "SlateCore", "MeshDescription", "StaticMeshDescription", "MeshConversion" });
    }
}
