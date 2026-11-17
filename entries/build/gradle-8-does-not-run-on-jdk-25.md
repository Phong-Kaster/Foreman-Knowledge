---
{
  "id": "gradle-8-does-not-run-on-jdk-25",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "Gradle 8.x fails on JDK 25 with only the Java version (e.g. \"25.0.4\") as its error; build with JDK 17 or 21",
  "when": {
    "errors": [
      "25.0.4",
      "What went wrong:\n25.0"
    ],
    "paths": [
      "**/gradle.properties",
      "**/gradle-wrapper.properties"
    ],
    "tasks": [
      "build an Android app",
      "run a Gradle build"
    ]
  },
  "author": "dreaming",
  "sources": [
    {
      "note": "Photo-Edit-Toolbox-knowledge, report 2026-11-17, organisation candidate"
    }
  ],
  "evidence": {
    "repos": 1,
    "first": "2026-11-17",
    "last": "2026-11-17"
  }
}
---
**Never** run a Gradle 8.x build on JDK 25, because Gradle 8 cannot run on that Java and the build stops at once with a bare `What went wrong: 25.0.4` (just the version string) that names neither Gradle nor the JDK; instead point `JAVA_HOME` (or `org.gradle.java.home`) at a JDK 17 or 21 before the build, and read a bare Java version as the error text as this cause.
