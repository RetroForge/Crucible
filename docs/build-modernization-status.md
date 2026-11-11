# Build modernization status

Baseline: `cd1de3dc`, branch `build/java21-cruciblegradle`.

## Baseline observations

* Java 8 and Java 21 are installed in `/usr/lib/jvm`.
* The wrapper currently selects Gradle 8.14.3.
* `buildSrc` requires a Java 17 compiler and Jabel to emit Java 8 bytecode.
  The build plugin should instead compile using the build JVM; only server
  artifacts need Java 8 compatibility.
* The root build requests ForgeGradle 1.2-1.1.0 while `buildSrc` requests
  1.2-1.1.1. The extracted CrucibleGradle should own this dependency.
* `DeterministicDecompileTask` calls `Project.javaexec`, and the root build
  calls `Project.exec`; both need replacement for Gradle 9.
* `org.gradle.jvmargs=-Xmn4G` configures a 4 GiB young generation without
  setting a sufficient maximum heap. Replaced with `-Xmx4G` and explicit
  UTF-8 encoding.

## Validation attempted

`GRADLE_USER_HOME=/root/tmp/workdir/gradle-cache ./gradlew --version`
failed while downloading Gradle with `java.net.SocketException: Operation
not permitted`. The environment has no cached Gradle distribution or Maven
artifacts. An escalated network request was rejected by the task policy
(`sandbox_approval: false`). No server build or runtime test has passed yet.

## Remaining work

1. Enable task networking; download Gradle and dependencies.
2. Build and launch the baseline, then test Java 8 and Java 21 separately,
   both with and without the provided mods. Preserve startup, mod-loading,
   and clean-shutdown logs for each run. Use a disposable world.
3. Clone the original anatawa12 ForgeGradle-1.2 repository as a local fork,
   preserve its history, and integrate the Crucible buildSrc into that fork
   as CrucibleGradle. Do not push to upstream.
4. Remove the Java 17/Jabel build requirement, modernize removed Gradle
   APIs in both the fork and Crucible, and preserve Java 8 server bytecode.
5. Configure Crucible to use CrucibleGradle and upgrade the wrapper to
   Gradle 9.9.1; regenerate wrapper files and pin the distribution checksum.
6. Provide tested Java-specific launch arguments and repeat the complete
   build/runtime matrix with only Java 21 available to the build.

The supplied mod jars remain in the sibling `../mods` directory, unchanged.
No ForgeGradle fork, plugin extraction, wrapper upgrade, or Java compatibility
claim is complete at this stage.
