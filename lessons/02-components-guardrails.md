---
layout: default
title: "6. Guardrails"
parent: "Lab 2: Behind the Magic of OpenCode"
nav_order: 6
permalink: /lessons/harness-components/guardrails/
---

# 6. Guardrails

In Lab 1, we asked OpenCode to keep the original PDFs in `input/` unchanged and save its results in `output/`. **What actually stops a write to an original PDF?**

[![Three levels of control: instructions to the model, OpenCode permission checks on tool calls, and OS-level sandboxing around OpenCode and child processes]({{ '/assets/lab-02-components/guardrails-overview.png' | relative_url }})]({{ '/assets/lab-02-components/guardrails-overview.png' | relative_url }}){:target="_blank" rel="noopener"}

*Lab 1 used the first two levels: instructions and OpenCode's permissions. The third level, an external OS sandbox, is an additional demonstration in this section.*
{: .fs-3 }

## 6.1 Level 1 → Level 2: From Instructions to Permission Rules

**Why Level 1 is not enough.** In [Section 2.1]({{ '/lessons/harness-components/context-and-memory/#21-context-management-preparing-each-model-request' | relative_url }}), `AGENTS.md` told the model *"Keep the original files in `input/` unchanged"*. This guides the model, but does not block file writes.

**Level 2: Harness permission checks.** In [Section 5.1]({{ '/lessons/harness-components/tool-use/#51-defining-and-registering-a-tool' | relative_url }}), `write.ts` called `permission.assert({ action: "edit", ... })` before touching disk, showing this approval prompt in Lab 1:

[![OpenCode approval prompt before creating chunk_pdfs.py]({{ '/assets/lab-02-components/guardrails-edit-approval.png' | relative_url }})]({{ '/assets/lab-02-components/guardrails-edit-approval.png' | relative_url }}){:target="_blank" rel="noopener"}

The model requested `write`; the prompt says **Edit chunk_pdfs.py** because creating a file counts as an `edit` action, and the green lines show proposed contents that have not been written yet.

In Lab 1's `opencode.json`, `permissions` is configuration checked by OpenCode in code—not a prompt for the model. Two rules govern file edits:

```json
[
  { "action": "edit", "resource": "*",       "effect": "ask" },
  { "action": "edit", "resource": "input/*", "effect": "deny" }
]
```

Each rule pairs an **`action`** (`edit`, `read`, `shell`, `skill`, ...), a **`resource`** pattern (such as `*` or `input/*`), and an **`effect`** (`allow`, `ask`, or `deny`). [Permission selects the last matching rule](https://github.com/anomalyco/opencode/blob/1097e2668b1e08ad63bdf0b1c4860b9bc01e420c/packages/core/src/permission.ts#L74), and [assert()](https://github.com/anomalyco/opencode/blob/1097e2668b1e08ad63bdf0b1c4860b9bc01e420c/packages/core/src/permission.ts#L222) enforces it:

```text
222  const assert = Effect.fn("Permission.assert")((input: AssertInput) =>
       ...
225      const result = yield* evaluateInput(input)
         ...
228          if (result.effect === "deny") {
229            return yield* new BlockedError({
                 ...
234            })
235          }
236          if (result.effect === "allow") return
237          const item = yield* create(request(input, result.message), input.agent)
```

- **Writing `chunk_pdfs.py`:** only the first rule matches (`effect: "ask"`), so line 237 opens the approval prompt and waits. **Approval is not a separate layer**—it is how OpenCode resolves an `ask` rule. Choosing **Always allow** [saves a project approval](https://github.com/anomalyco/opencode/blob/1097e2668b1e08ad63bdf0b1c4860b9bc01e420c/packages/core/src/permission.ts#L290) so `test_chunk_pdfs.py` can be created without asking again. This approval does not bypass a denial from your permission settings.
- **Writing under `input/` (such as `input/fixture.txt` or an original PDF):** both rules match, so the second rule's `effect: "deny"` applies. Line 229 blocks the call immediately without asking. (Lab 1's Plan-mode settings in [Section 4.1]({{ '/lessons/harness-components/planning-and-execution/#41-plan-mode-read-only-boundaries-and-multi-turn-discussion' | relative_url }}) use the same permission checks to deny `edit` and `shell`.)

**Where Level 2 stops.** Lab 1's `opencode.json` also sets `shell / * / ask`, pausing before commands run:

[![OpenCode approval prompt before running a shell command]({{ '/assets/lab-02-components/guardrails-shell-approval.png' | relative_url }})]({{ '/assets/lab-02-components/guardrails-shell-approval.png' | relative_url }}){:target="_blank" rel="noopener"}

On multi-step tasks, tool-level rules alone hit two limits:

1. **Child-process blind spot:** Approving a `shell` call only lets OpenCode *start* the command. Once Python is running, it opens files through the operating system directly—never passing through OpenCode's `edit` permission check.
2. **Approval fatigue:** Prompting on every command interrupts multi-step work and encourages clicking without checking, while changing `shell` to `allow` removes the pause without restricting which files those commands can modify ([Anthropic: Beyond permission prompts](https://www.anthropic.com/research/claude-code-sandboxing)).

## 6.2 Level 3: Operating-System Sandboxing

An **OS sandbox** restricts what a running program and its child processes can access. [Anthropic Sandbox Runtime (`srt`)](https://github.com/anthropics/sandbox-runtime) runs a command inside that sandbox using filesystem and network rules from a JSON configuration.

For our PDF project, the rules keep `input/` read-only and `output/` writable. Here is an **excerpt** from the demonstration's `.lab3-srt.json`; the full configuration is in the optional section below:

```text
{
  "filesystem": {
    ...
    "allowWrite": ["./output", ...],
    "denyWrite": ["./input", "./opencode.json", ...]
  },
  "network": {
    "allowedDomains": ["integrate.api.nvidia.com"],
    ...
  },
  ...
}
```

`allowWrite` lists writable locations, and `denyWrite` takes precedence over them. The full configuration also permits writes to temporary and OpenCode state directories; the network rule limits outbound hosts to the model API.

**Testing the file boundary.** With OpenCode closed, we ran Python through `srt` to create a new test file in each folder without modifying any PDF. This tested the OS restriction, not OpenCode's permission checks:

```text
Input write: BLOCKED - [Errno 1] Operation not permitted: 'input/sandbox-check.txt'
Output write: SUCCEEDED
```

A subprocess started by Python was also blocked from writing to `input/`. These checks demonstrate the filesystem boundary; they do not test network isolation.

**Running OpenCode inside the sandbox.** SRT wraps the OpenCode command: `srt --settings .lab3-srt.json -- opencode --standalone`. After setting `shell / *` and `edit / output/*` to `allow` in `opencode.json` while retaining explicit deny rules, OpenCode updated the PDF chunks and ran the checks below without further tool approval prompts.

[![OpenCode running output/check_chunks.py inside SRT with all checks passing]({{ '/assets/lab-02-components/guardrails-srt-result.png' | relative_url }})]({{ '/assets/lab-02-components/guardrails-srt-result.png' | relative_url }}){:target="_blank" rel="noopener"}

The sandbox does not turn off approvals; the permission rules above did that. It keeps enforcing its configured boundaries, but it does not make every command safe. This configuration leaves other files readable and does not isolate every local service; see SRT's [security limitations](https://github.com/anthropics/sandbox-runtime#security-limitations).

| Level | What it governs | Where it stops on its own |
|---|---|---|
| **1. Instructions & reminders** (`AGENTS.md`, prompts) | Steers what actions the model chooses to request | Cannot block a tool call or make `input/` read-only |
| **2. Harness permissions** (`Permission`, `opencode.json`) | Allows, asks, or denies OpenCode's tool calls before they start | Cannot restrict direct file or network access inside an approved `shell` process |
| **3. OS sandbox** (such as `srt`) | Enforces filesystem and network limits on OpenCode and all child processes | Cannot prevent harmful actions that its filesystem and network rules still permit |

<details markdown="1">
<summary>Optional: Try OS Sandboxing on Your Machine (macOS, Linux / WSL2, Windows)</summary>

Because OS sandboxes rely on platform-specific primitives—Seatbelt (`sandbox-exec`) on macOS, `bubblewrap` on Linux and WSL2, and `windows-install` (experimental) or WSL2 on Windows—installation steps differ by operating system.

**Standalone Python test.** This minimal configuration tests file writes without starting OpenCode or allowing model API access.

To reproduce the standalone boundary check in a **disposable copy** of `opencode-lab1/` (never on irreplaceable files):

1. Install `srt` (`@anthropic-ai/sandbox-runtime`) and any OS prerequisites following the official [SRT documentation](https://github.com/anthropics/sandbox-runtime) (you can also ask OpenCode or another coding assistant to help set it up for your OS).
2. Save a minimal `.lab3-srt.json` in that project copy:

```json
{
  "filesystem": {
    "allowWrite": ["./output"],
    "denyWrite": ["./input", "./.lab3-srt.json"]
  },
  "network": { "allowedDomains": [], "deniedDomains": [] }
}
```

3. Run Python *through `srt`* to test both folders (creating `output/` first if needed, and moving any leftover `sandbox-check.txt` test files to Trash before repeating):

```sh
mkdir -p output
srt --settings .lab3-srt.json -- python3 -c '
from pathlib import Path
try:
    Path("input/sandbox-check.txt").open("x").write("test\n")
except PermissionError as e:
    print("Input write: BLOCKED -", e)
else:
    raise RuntimeError("Input write unexpectedly succeeded")
Path("output/sandbox-check.txt").open("x").write("test\n")
print("Output write: SUCCEEDED")
'
```

*(On Windows without WSL2, replace `python3` and quotes as needed for PowerShell or run inside WSL2.)*

**Configuration used for the OpenCode demonstration.** Unlike the minimal test above, this configuration allows the model API connection and writes to OpenCode's state directories. It is included for reference, not as a general-purpose security policy. The demonstration used a completed Lab 1 project, with its dependencies already installed.

```json
{
  "filesystem": {
    "denyRead": ["~/.ssh", "~/.aws"],
    "allowWrite": [
      "./output",
      "./.lab3-tmp",
      "~/.local/share/opencode",
      "~/.cache/opencode",
      "~/.local/state/opencode"
    ],
    "denyWrite": [
      "./input",
      "./opencode.json",
      "./.lab3-srt.json",
      "~/.config/opencode"
    ]
  },
  "network": {
    "allowedDomains": ["integrate.api.nvidia.com"],
    "deniedDomains": [],
    "allowLocalBinding": true
  },
  "allowPty": true,
  "allowAppleEvents": false
}
```

With the configuration saved as `.lab3-srt.json`, the command structure is:

```sh
srt --settings .lab3-srt.json -- opencode --standalone
```

Environment setup may also be needed. For SRT 0.0.83, create a writable temporary directory such as `$PWD/.lab3-tmp`, then set `CLAUDE_CODE_TMPDIR` to that path.

</details>

{% include lesson-navigation.html previous_url="/lessons/harness-components/tool-use/" previous_title="Tool Use" %}
