![](https://img.shields.io/github/v/release/CrucibleMC/Crucible?color=sucess&style=flat-square)
![](https://img.shields.io/github/actions/workflow/status/CrucibleMC/Crucible/staging-build.yml?style=flat-square)
![](https://img.shields.io/discord/682358465175355393?color=blue&label=Discord&logo=Discord&style=flat-square)
![Crucible](logo.png)
### What's Crucible?

Crucible, a fork of [Thermos](https://github.com/CyberdyneCC/Thermos),
is a CraftBukkit and Forge server implementation for 1.7.10,
providing the ability to load both Forge mods and Bukkit plugins alongside each other.

We aim to close the gaps left by Thermos and extend the support for those still using 1.7.10 by adding support for long
broken mods and plugins and fix serious bugs as they appear.

Advantages over Thermos:
+ Working/stable build across systems
+ Several bugfixes
+ Performance improvements
+ Updated libraries for newer plugin support
* Implemented TimingsV2
* Java 21 is the default target on this branch; Java 8 is selectable. Java 21 runs with [lwjgl3ify](https://github.com/GTNewHorizons/lwjgl3ify) in `mods/` and the Java 21 launch arguments
+ Backported Bukkit APIs (With some APIs requiring the companion mod [NecroTempus](https://github.com/CrucibleMC/NecroTempus))
+ You can see more changes in the [releases](https://github.com/CrucibleMC/Crucible/releases) changelog.

## Build Requirements
* Java 21 or newer JDK (the wrapper uses Gradle 9.9.1)
* `JAVA_HOME` points to that JDK. Java 8 and Java 17 are not required to build.
* Build tooling targets Java 21. Set `javaRelease = 8` or `21` in the
  `configure<io.github.cruciblemc.forgegradle.DevExtension>` block of
  `build.gradle.kts` to choose the server bytecode target. This branch selects 21.
  Target 8 can run on Java 8; target 21 requires Java 21. Changing the setting
  does not require workspace regeneration. No `-P` option is needed.

## Setup the Workspace
* Checkout project
  * You can use IDE or clone from console:
  `git clone https://github.com/CrucibleMC/Crucible.git`
* Creating the workspace
  * To create the workspace just run the command: `./gradlew setupCrucible`
  * To create the patches with the changes made just run: `./gradlew genPatches`
* Building
  * For a server build, prepare sources with `./gradlew setupServer` (no client assets or natives).
  * Run setup and packaging as separate Gradle invocations; setup generates the subproject build scripts.
  * To build the distribution packages run the command: `./gradlew buildPackages packageLibraries`
  * The distribution package will be in `build/distributions`
* Updating sources
  * Update sources: `git pull origin master`
  * Recreate the workspace: `./gradlew clean setupCrucible`

## Running the server

Extract `build/distributions/libraries.zip` into the server directory and copy
`build/distributions/*-server.jar` there. Place your mod jars in that directory's
`mods/` folder. Java 21 requires lwjgl3ify; the supplied lwjgl3ify 3.1.0, UniMixins
0.3.2, GTNHLib 0.12.1, and Hodgepodge 2.8.1 are the supported test configuration. Accept the Minecraft EULA in `eula.txt` before starting.

From the server directory, use the launcher from this checkout:

```sh
JAVA_HOME=/path/to/jdk21 /path/to/Crucible/scripts/start-server ./Crucible-server.jar
```

The launcher chooses `java8args.txt` or `java21args.txt` for the runtime.
Use Java 21 for target 21. On Java 21 you can also
run `java @/path/to/Crucible/java21args.txt -jar Crucible-server.jar nogui`.
The JVM flags are one argument per line; adjust heap sizes in those files as needed.

The build tooling lives in `CrucibleGradle/`, a vendored local fork of
[anatawa12/ForgeGradle-1.2](https://github.com/anatawa12/ForgeGradle-1.2), containing
the former `buildSrc` sources. Gradle loads it through `pluginManagement.includeBuild`;
no separately published plugin, local Maven installation, or older JDK is needed.

For a disposable server check with a real protocol status query and clean shutdown:

```sh
python3 scripts/smoke-server.py --jar build/distributions/Crucible-server.jar \
  --java /path/to/jdk21/bin/java --directory /tmp/crucible-smoke \
  --libraries /path/to/extracted/libraries --mods /path/to/mods --accept-eula
```

To also validate Bukkit and active mod IDs, first run
`scripts/build-smoke-plugin /path/to/server.jar build/smoke-plugin` with your build
JDK, then pass `--plugin build/smoke-plugin/CrucibleSmoke.jar` and one
`--expect-mod <id>` argument for each required mod to the smoke check.

The check keeps console logs, its generated world, and `result.json` in the new
directory. Omit `--mods` for a server without external mods.

## Useful links
+ [Crucible Documentation](https://cruciblemc.github.io/docs/) - Place for everything about crucible.
+ [Discord](https://discord.gg/jWSTJ4d) - Join our support discord if you need help with server setup, or if you just want to hang out.

## Credits
* [Thermos](https://github.com/CyberdyneCC/Thermos) - Original project
* [Spigot](https://hub.spigotmc.org/stash/projects/SPIGOT/repos/spigot/browse) - Several improvements over Bukkit
* [Paper](https://github.com/PaperMC/Paper) - Several improvements over Spigot
* [lwjgl3ify](https://github.com/GTNewHorizons/lwjgl3ify) - Java 9+ support

## Special Thanks To

### JetBrains
[<img src="https://resources.jetbrains.com/storage/products/company/brand/logos/jb_beam.png" alt="JetBrains Logo (Main) logo." width="100">](https://www.jetbrains.com)

For supporting Crucible development with access to their [Open Source License](https://jb.gg/OpenSourceSupport).