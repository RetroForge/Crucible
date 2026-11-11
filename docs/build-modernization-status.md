# Build modernization and verification

This report describes the parent `build/java21-cruciblegradle` branch.
For the Java 21 target branch, see [java21only.md](java21only.md).

Validation date: 2026-11-11. Server source commit: `9357af00`.

## Implemented

* Gradle 9.9.1 wrapper, regenerated wrapper scripts and jar, and pinned
  distribution SHA-256. Wrapper jar SHA-256:
  `621008afc4f5d59357fcf06ffa644dd5aade5e091bdc363742710445f73cdaf8`.
* `CrucibleGradle/` contains a vendored fork of anatawa12/ForgeGradle-1.2
  (`3f5f0d6`) with the former Crucible `buildSrc` merged into its original
  sources. The `crucible` plugin and separated tool now build together.
* The standalone local fork is `/root/tmp/CrucibleGradle`, branch
  `crucible/java21-gradle9`, commit `be87a6850a886b1e58615f775c69e04116c4d123`.
  It retains ForgeGradle history and matches the vendored plugin sources.
  Its upstream push URL is disabled. No repositories were pushed.
* `pluginManagement.includeBuild` loads the plugin and substitutes the local
  separated project. There is no published ForgeGradle dependency or `buildSrc`.
* JDK 21 or newer builds the plugin; Jabel, Lombok, and the JDK 17 toolchain
  requirement were removed. Generated server projects use `--release 8`.
* Removed Gradle process APIs use public process services/provider APIs.
  Custom jar tasks support Gradle 9 managed properties. Legacy task caching
  choices and file-input normalization are explicit; plugin validation passes.
* Build-time and runtime Pack200 use `org.glavo:pack200:0.3.0`, avoiding the
  removed JDK implementation. Argo's invalid Central POM is bypassed with an
  artifact-only repository restricted to that module.
* `setupServer` prepares sources without client assets, native libraries,
  or IDE tasks. Fresh checkout project directories work with Gradle 9.
* `libraries.zip` now includes all 74 libraries and their MD5 sidecars, so
  bootstrap verification succeeds on the first launch without redownloading
  the packaged libraries.
* `java8args.txt`, `java21args.txt`, and `scripts/start-server` select the
  runtime arguments. Java 8 arguments are read by the launcher because Java 8
  does not support `@argument` files.
* CI builds use JDK 21; distribution builds include the libraries archive.
  The pull-request workflow also runs the CrucibleGradle tests and validator.

## Build verification

These commands passed with only the JDK 21 installation enabled for Gradle
compiler discovery (Ubuntu OpenJDK 21.0.13.0.3):

```sh
export JAVA_HOME=/usr/lib/jvm/java-21-openjdk-amd64
./gradlew -Porg.gradle.java.installations.auto-detect=false \
  -Porg.gradle.java.installations.paths="$JAVA_HOME" clean setupServer
./gradlew -Porg.gradle.java.installations.auto-detect=false \
  -Porg.gradle.java.installations.paths="$JAVA_HOME" buildPackages packageLibraries
./gradlew -p CrucibleGradle --no-daemon test validatePlugins
```

Setup and packaging are separate invocations because setup generates the
subproject scripts. Clean setup passed in 1m36s; packaging passed in 56s.
The 21 plugin tests passed with no failures or skips; the validator reported
zero errors and zero warnings.

The final server jar contains 5,025 classes: 2,175 at class version 52, 1,164 at
49, and 1,686 at 50. All are compatible with Java 8 or earlier. Runtime support
was also tested; bytecode inspection alone does not prove it.

Build logs are retained in `/root/tmp/workdir/clean-java21-setup.log`,
`/root/tmp/workdir/clean-java21-package.log`, and
`/root/tmp/workdir/modern-plugin-tests-final.log`.

## Runtime verification

The supplied mods were copied unchanged into each disposable server's `mods/`:

* UniMixins all 0.3.2
* GTNHLib 0.12.1
* Hodgepodge 2.8.1
* lwjgl3ify 3.1.0

A Bukkit fixture plugin reports its successful enablement and the active Forge
mod IDs. The smoke harness waits for server readiness, queries Minecraft's
status protocol, checks requested mod IDs in both Bukkit/Forge inspection and
the status response, runs console commands, saves the world, and checks clean
shutdown. It retains the jar/mod SHA-256 values with each result.

Java 21 is supported with lwjgl3ify in `mods/`, as requested. Java 21 with an
empty mods folder remains outside scope: the existing Forge ObjectHolder code
uses removed `sun.reflect.ReflectionFactory` methods. Java 8 supports both
empty and supplied mod folders. Hodgepodge logs its own Bukkit compatibility
warning even on successful runs; these smoke checks do not establish exhaustive
mod compatibility, client login, or long-running gameplay stability.

| Runtime | External mod jars | Active Forge containers | Result |
| --- | --- | --- | --- |
| Java 8 | none | 4 | passed |
| Java 8 | supplied four jars | 16 | passed |
| Java 21 | supplied four jars | 16 | passed |

Each final run used the clean-build artifact and passed on the first launch
with the packaged library checksums.

Final machine-readable results and artifact hashes are in `docs/validation/`.
Full console logs, generated configuration, and disposable worlds are retained
under `/root/tmp/workdir/final-runs/`. The smoke test sources and fixture are
available in `scripts/` and `tests/server-plugin/`; see the README to rerun them.
