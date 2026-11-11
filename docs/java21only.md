# Java 21 target branch

`java21only` branches from Crucible `build/java21-cruciblegradle` at `1a1256f1`
and the standalone CrucibleGradle `crucible/java21-gradle9` branch at `be87a685`.
Neither parent branch is changed.

The generated Crucible projects now compile with `options.release = 21`
instead of `8`. The build plugin already targets Java 21. Existing bundled
legacy classes retain their original bytecode versions; newly compiled server
classes target Java 21. Java 8 cannot run the resulting server artifact.

The vendored generator matches standalone CrucibleGradle commit `c3d981d`.
Gradle remains 9.9.1. Java 21 runtime setup still uses lwjgl3ify and the supplied
mod set, plus `java21args.txt`; the launcher rejects Java 8 on this branch.

Build as before, in two invocations:

```sh
./gradlew setupServer
./gradlew buildPackages packageLibraries
```
