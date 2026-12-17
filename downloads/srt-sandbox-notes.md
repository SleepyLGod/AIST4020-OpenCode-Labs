# SRT Sandbox Reference Notes

These examples accompany **Lab 2, Section 6.2 (Guardrails)**.

> Always test sandbox configurations in a **disposable copy** of `opencode-lab1/`, never on irreplaceable files. Because [Anthropic Sandbox Runtime (`srt`)](https://github.com/anthropics/sandbox-runtime) relies on native OS mechanisms across macOS, Linux/WSL2, and Windows, follow the official SRT documentation for installation prerequisites and platform-specific adjustments.

---

## 1. Minimal Standalone Python Boundary Test

This minimal `./.srt.json` blocks all network access and permits filesystem writes only under `./output`:

```json
{
  "filesystem": {
    "allowWrite": ["./output"],
    "denyWrite": ["./input", "./.srt.json"]
  },
  "network": { "allowedDomains": [], "deniedDomains": [] }
}
```

Create `./output/` if needed and run a short Python write check through `srt`:

```sh
mkdir -p output
srt --settings ./.srt.json -- python3 -c '
from pathlib import Path
try:
    Path("input/sandbox-check.txt").write_text("test\n")
except PermissionError as e:
    print("Input write: BLOCKED -", e)
else:
    raise RuntimeError("Input write unexpectedly succeeded")
Path("output/sandbox-check.txt").write_text("test\n")
print("Output write: SUCCEEDED")
'
```

*(On Windows without WSL2, adjust `python3` and shell quoting for PowerShell, or run inside WSL2.)*

---

## 2. Reference Configuration for Running OpenCode

To run OpenCode inside `srt`, the sandbox must also allow outbound requests to your model API host and writes to OpenCode's temporary and local state directories.

Here is an example `./.srt.json` for macOS or Linux. It assumes the Lab 1 Python dependencies are already installed. Paths and OS-specific options may vary.

```json
{
  "filesystem": {
    "denyRead": ["~/.ssh", "~/.aws"],
    "allowWrite": [
      "./output",
      "./.srt-tmp",
      "~/.local/share/opencode",
      "~/.cache/opencode",
      "~/.local/state/opencode"
    ],
    "denyWrite": [
      "./input",
      "./opencode.json",
      "./.srt.json",
      "~/.config/opencode"
    ]
  },
  "network": {
    "allowedDomains": [
      "integrate.api.nvidia.com",
      "cuhk-apip.azure-api.net"
    ],
    "deniedDomains": [],
    "allowLocalBinding": true
  },
  "allowPty": true,
  "allowAppleEvents": false
}
```

### Relaxing Routine Approvals in `./opencode.json`

In the project copy, make two changes to the top-level `permissions` list in `./opencode.json`:

1. Change the existing `shell` rule for `*` from `ask` to `allow` **in place**. Keep the specific `deny` rules after it. The last matching rule wins.
2. Add the following rule after the general `edit` rule for `*`. Keep the `deny` rule for `input/*`.

```json
{ "action": "edit", "resource": "output/*", "effect": "allow" }
```

These OpenCode settings reduce approval prompts. The sandbox still enforces its own file restrictions.

### Launching OpenCode with a Writable Temp Directory

On macOS/Linux setups where `srt` needs a writable temporary directory inside the project, create `./.srt-tmp` and pass it via `CLAUDE_CODE_TMPDIR`:

```sh
mkdir -p .srt-tmp
CLAUDE_CODE_TMPDIR="$PWD/.srt-tmp" srt --settings ./.srt.json -- opencode --standalone
```
