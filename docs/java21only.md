# Configurable Java target

Crucible's `java21only` branch starts from `build/java21-cruciblegradle` at
`1a1256f1`. It selects Java 21 server output by default. The CrucibleGradle
branches have been merged into `crucible/java21-gradle9`; one plugin supports
both targets. Its default remains Java 8 for existing consumers.

Configure the output in Crucible's `build.gradle.kts`:

```kotlin
configure<io.github.cruciblemc.forgegradle.DevExtension> {
    javaRelease = 21 // or 8
    // other Minecraft settings...
}
```

The Groovy equivalent in `build.gradle` is:

```groovy
minecraft {
    javaRelease = 21 // or 8
}
```

Generated projects read the extension when configuring compilation, so target
changes do not require regenerating their build scripts. Both choices use JDK
21+ and Gradle 9.9.1 to build; target 8 produces Java 8-compatible server code,
while target 21 produces Java 21 server code. Existing bundled legacy classes
keep their original bytecode versions.

Java 21 runtime setup still uses the supplied mods, including lwjgl3ify, and
`java21args.txt`. The launcher also accepts Java 8 for a target-8 artifact.
The Bukkit test fixture remains Java 8-compatible so it can verify either target.

Initial setup and packaging remain separate invocations:

```sh
./gradlew setupServer
./gradlew buildPackages packageLibraries
```

Java 21 nestmate metadata is accepted by the remapping reader using ASM9;
regression tests cover Java 21 nestmates and Java 8 classes.

## Verification

CrucibleGradle merge commit: `4329d62`. Both Java target branches are merged
into `crucible/java21-gradle9`; the vendored plugin matches that fork.
Server source including modern runtime remapping: Crucible `66e4cd8f`.

* All 23 plugin tests pass, including Java 21 nestmate and Java 8 reader tests.
  `validatePlugins` reports zero errors and zero warnings.
* With `javaRelease = 8` in `build.gradle.kts`, packaging produces class version
  52 for Crucible code and the modded server passes on Java 8.
* With `javaRelease = 21`, packaging produces class version 65 for Crucible code
  and the modded server passes on Java 21.
* The generated build script hash stays unchanged when switching targets;
  only the consuming `build.gradle.kts` configuration is edited. No `-P` flag
  or workspace regeneration is needed.
* Each runtime test loads all four supplied mod jars (16 active Forge
  containers), enables the Bukkit smoke plugin, answers a status query,
  saves the world, and exits cleanly.

The Java 21 target also required replacing Forge's legacy runtime remapping
adapters with ASM9 `ClassRemapper`/`MethodRemapper`, preserving its static-field
descriptor fix while remapping nest hosts and members. The build-time reader
also uses ASM9. Without both updates, Java 21 output fails during remapping
or private nested-class access.

Machine-readable evidence is in `docs/validation/configurable-*`. Full build
and runtime logs are retained under `/root/tmp/workdir/configurable-*`.
The default selection in the committed build script remains 21.
