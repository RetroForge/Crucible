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
