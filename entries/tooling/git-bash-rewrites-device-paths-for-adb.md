---
{
  "id": "git-bash-rewrites-device-paths-for-adb",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "Git Bash on Windows rewrites an on-device path such as /sdcard/... passed to adb; turn the conversion off first",
  "when": {
    "errors": [
      "C:/Program Files/Git/sdcard",
      "C:/Program Files/Git/data"
    ],
    "tasks": [
      "push or pull a file with adb",
      "run adb shell from Git Bash",
      "drive a device from Windows"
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
**Never** pass an on-device path (`/sdcard/...`, `/data/local/tmp/...`) to `adb` from Git Bash (MSYS) as is, because MSYS turns every argument that starts with `/` into a Windows path, so the phone receives `C:/Program Files/Git/sdcard/...` and the push, pull or shell command fails or writes somewhere else; instead run `export MSYS_NO_PATHCONV=1` in the shell before the adb commands (or write the device path with a leading `//`).
