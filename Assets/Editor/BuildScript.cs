using System;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.Build.Reporting;
using UnityEngine;

namespace BuildOpsSandbox.Editor
{
    /// <summary>
    /// Sample Unity build entry points for CI.
    ///
    /// In a production project, these methods are usually called from Jenkins or GitHub Actions
    /// with Unity batch mode:
    ///
    /// Unity -batchmode -nographics -quit -projectPath . -executeMethod BuildOpsSandbox.Editor.BuildScript.BuildAndroid
    ///
    /// This file intentionally avoids project-specific signing values, certificates, keystore
    /// passwords, provisioning profile IDs, store credentials, and internal paths.
    /// </summary>
    public static class BuildScript
    {
        private const string ProductName = "BuildOpsSandbox";

        [MenuItem("BuildOpsSandbox/Build/Android")]
        public static void BuildAndroid()
        {
            // Production notes:
            // - Read keystore path, alias, and passwords from CI secrets or Jenkins credentials.
            // - Keep signing material outside the repository.
            // - Set bundle version code from CI build number or release metadata.
            // - Use Scripting Define Symbols for Development/Staging/Production behavior.
            // - Decide APK vs AAB based on store submission requirements.
            EditorUserBuildSettings.SwitchActiveBuildTarget(BuildTargetGroup.Android, BuildTarget.Android);

            var outputPath = Path.Combine("Builds", "Android", ProductName + ".apk");
            BuildOrThrow(BuildTarget.Android, outputPath, BuildOptions.None);
        }

        [MenuItem("BuildOpsSandbox/Build/iOS")]
        public static void BuildIOS()
        {
            // Production notes:
            // - Keep Apple certificates and provisioning profiles in CI credentials.
            // - Let CI inject signing team ID and export options at archive/export time.
            // - Separate Unity Xcode project generation from xcodebuild archive/export.
            // - Archive Xcode logs because signing failures often require full context.
            EditorUserBuildSettings.SwitchActiveBuildTarget(BuildTargetGroup.iOS, BuildTarget.iOS);

            var outputPath = Path.Combine("Builds", "iOS", ProductName);
            BuildOrThrow(BuildTarget.iOS, outputPath, BuildOptions.None);
        }

        [MenuItem("BuildOpsSandbox/Build/Windows")]
        public static void BuildWindows()
        {
            // Production notes:
            // - Keep Windows output deterministic so QA and release tooling can locate it.
            // - Add platform-specific defines only through a tracked CI profile.
            // - Archive symbols and player logs when they are useful for crash analysis.
            EditorUserBuildSettings.SwitchActiveBuildTarget(BuildTargetGroup.Standalone, BuildTarget.StandaloneWindows64);

            var outputPath = Path.Combine("Builds", "Windows", ProductName + ".exe");
            BuildOrThrow(BuildTarget.StandaloneWindows64, outputPath, BuildOptions.None);
        }

        private static void BuildOrThrow(BuildTarget target, string outputPath, BuildOptions options)
        {
            Directory.CreateDirectory(Path.GetDirectoryName(outputPath) ?? "Builds");

            var scenes = EditorBuildSettings.scenes
                .Where(scene => scene.enabled)
                .Select(scene => scene.path)
                .ToArray();

            if (scenes.Length == 0)
            {
                throw new InvalidOperationException("No enabled scenes were found in EditorBuildSettings.");
            }

            var buildOptions = new BuildPlayerOptions
            {
                scenes = scenes,
                locationPathName = outputPath,
                target = target,
                options = options
            };

            var report = BuildPipeline.BuildPlayer(buildOptions);
            var summary = report.summary;

            Debug.Log($"Build target: {target}");
            Debug.Log($"Build output: {summary.outputPath}");
            Debug.Log($"Build size: {summary.totalSize} bytes");
            Debug.Log($"Build result: {summary.result}");

            if (summary.result != BuildResult.Succeeded)
            {
                throw new InvalidOperationException($"Unity build failed: {summary.result}");
            }
        }
    }
}
