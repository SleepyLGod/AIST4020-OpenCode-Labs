---
layout: default
title: "6. Guardrails"
parent: "Lab 2: Behind the Magic of OpenCode"
nav_order: 6
permalink: /lessons/harness-components/guardrails/
---

# 6. Guardrails

In Lab 1, we asked OpenCode to keep the original PDFs in `./input/` unchanged and save its results in `./output/`. **What actually stops a write to an original PDF?** A coding agent can guard against unwanted changes at three levels: **Level 1** guides the model with instructions, **Level 2** checks tool calls inside the harness through permissions, and **Level 3** restricts OpenCode and its child processes with an OS sandbox.

[![Three levels of control: instructions to the model, OpenCode permission checks on tool calls, and OS-level sandboxing around OpenCode and child processes]({{ '/assets/lab-02-components/guardrails-overview.png' | relative_url }})]({{ '/assets/lab-02-components/guardrails-overview.png' | relative_url }}){:target="_blank" rel="noopener"}

*<strong>Lab 1 used the first two levels:</strong> instructions and OpenCode's permissions. The third level, an external OS sandbox, is an additional demonstration in this section.*
{: .fs-3 }

## 6.1 Level 1 → Level 2: From Instructions to Permission Rules

**Level 1: Instructions.** The first level of control is text sent to the model: your user prompt, `AGENTS.md` ([Section 2.1]({{ '/lessons/harness-components/context-and-memory/#21-context-management-preparing-each-model-request' | relative_url }})), or mode reminders ([Section 4.1]({{ '/lessons/harness-components/planning-and-execution/#41-plan-mode-read-only-boundaries-and-multi-turn-discussion' | relative_url }})). In Lab 1, `AGENTS.md` told the model *"Keep the original files in `input/` unchanged."* Instructions steer what the model tries to do, but they are only text, so the model can still misunderstand or ignore them.

**Level 2: Harness permissions.** Permissions are rules enforced by OpenCode rather than prompts for the model. Built-in agents define default rules in code, such as `PlanPlugin`'s Plan rules in [Section 4.1]({{ '/lessons/harness-components/planning-and-execution/#41-plan-mode-read-only-boundaries-and-multi-turn-discussion' | relative_url }}). Project config files such as `./opencode.json` add or override rules for a specific workspace. OpenCode enforces these rules at two points in the loop:

- **During Prepare model input:** OpenCode filters out unavailable tools and Skills based on permissions ([Section 3.1]({{ '/lessons/harness-components/agent-skills/#31-discovery-injecting-the-skill-catalog' | relative_url }}) and [Section 4.1]({{ '/lessons/harness-components/planning-and-execution/#41-plan-mode-read-only-boundaries-and-multi-turn-discussion' | relative_url }})).
- **During tool execution:** checking the specific target. For example, `write.ts` calls `permission.assert()` before modifying the file ([Section 5.1]({{ '/lessons/harness-components/tool-use/#51-defining-and-registering-a-tool' | relative_url }})).

**How rules work.** Each rule pairs three fields:

- **`action`**: a permission category. Some match a single tool (`read`, `shell`, `skill`), while `edit` covers both the `edit` and `write` tools.
- **`resource`**: what the action targets—a file path for `edit` and `read` (`*`, `input/*`), a command pattern for `shell` (`rm *`, `sudo *`), or a Skill ID for `skill` (`pdf-extraction`).
- **`effect`**: `allow`, `ask`, or `deny`.

When multiple rules match, [Permission selects the last matching rule](https://github.com/anomalyco/opencode/blob/1097e2668b1e08ad63bdf0b1c4860b9bc01e420c/packages/core/src/permission.ts#L74), letting a later, more specific rule override an earlier default. For example, `./opencode.json` sets two rules for `edit`:

```json
[
  { "action": "edit", "resource": "*",       "effect": "ask" },
  { "action": "edit", "resource": "input/*", "effect": "deny" }
]
```

For `./chunk_pdfs.py`, only the first rule (`*`) matches, producing `ask`. For the hypothetical `./input/fixture.txt` example in the image at the top of this section, both rules match, so the later `input/*` rule overrides `*` and produces `deny`.

[Permission.assert()](https://github.com/anomalyco/opencode/blob/1097e2668b1e08ad63bdf0b1c4860b9bc01e420c/packages/core/src/permission.ts#L222) enforces the winning rule before the requested file change:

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
238          return yield* restore(Deferred.await(item.deferred)).pipe(
               ...
```

**`allow` and `deny`.** `allow` lets the tool run immediately (line 236). `deny` blocks the call without asking you (line 229) and returns a permission-denied error to the model so it can adjust and continue.

**`ask`.** For `./chunk_pdfs.py`, OpenCode creates a permission request and waits for your decision (lines 237–238):

[![OpenCode confirmation before creating chunk_pdfs.py]({{ '/assets/lab-02-components/guardrails-edit-approval.png' | relative_url }})]({{ '/assets/lab-02-components/guardrails-edit-approval.png' | relative_url }}){:target="_blank" rel="noopener"}

The three choices at the bottom behave differently:

- **Allow once:** permits only this single call; future calls will pause again.
- **Always allow:** permits this call and saves a project-level `allow` rule in OpenCode's local SQLite database, inside a separate `permission` table alongside [Section 2.2]({{ '/lessons/harness-components/context-and-memory/#22-memory-saving-and-reusing-session-history' | relative_url }})'s session tables. Subsequent writes like `./test_chunk_pdfs.py` proceed without pausing. This does not change `./opencode.json` or override explicit denials in the project's permission settings.
- **Reject:** declines the call, stops the current task, and waits for your next prompt. Unlike a `deny` rule, the model does not keep trying on its own.

**Limits of tool-level permissions.** Tool-level rules alone hit two limits on multi-step tasks:

1. **Security gap (child-process blind spot):** In `./opencode.json`, `shell` is set to `ask`, so OpenCode confirms before starting a command like `uv run python chunk_pdfs.py`. Once you approve it and Python starts running, however, Python accesses files directly through the operating system—so if that script modifies files in `./input/`, OpenCode's `edit` permission check never sees it.
2. **Usability friction (approval fatigue):** When an agent pauses before every routine shell command, developers quickly stop reading carefully and click **Allow** reflexively, risking approving something unsafe ([Anthropic: Beyond permission prompts](https://www.anthropic.com/research/claude-code-sandboxing)). If we change the `shell` rule for `*` to `allow` in `./opencode.json`, commands not explicitly denied can run without approval. Those commands can still modify files in `./input/`.

## 6.2 Level 3: Operating-System Sandboxing

An **OS sandbox** restricts which files and network resources a program and its child processes can access.

In this demo, [Anthropic Sandbox Runtime (`srt`)](https://github.com/anthropics/sandbox-runtime) runs OpenCode in a sandbox using the operating system's built-in protections. Whether you approve a shell command yourself or OpenCode's rules allow it automatically, the sandbox still prevents Python from writing to `./input/`.

**Configuring both layers.** First, we add a sandbox configuration file, `./.srt.json`, to a copy of the completed Lab 1 project for this demonstration. Here are the relevant rules:

```text
{
  "filesystem": {
    ...
    "allowWrite": ["./output", ...],
    "denyWrite": ["./input", "./opencode.json", ...]
  },
  "network": {
    "allowedDomains": [
      "integrate.api.nvidia.com",
      "cuhk-apip.azure-api.net"
    ],
    ...
  },
  ...
}
```

`allowWrite` lists writable locations. `denyWrite` takes precedence, protecting `./input/` and `./opencode.json`. `allowedDomains` lists the permitted API hosts.

You can [test the file restrictions with a short Python script]({{ '/downloads/srt-sandbox-notes.md' | relative_url }}){:target="_blank" rel="noopener"} that tries writing to both `./input/` and `./output/`.

Second, with the OS protecting `./input/`, we relax two rules in `./opencode.json`. We change `shell` on `*` from `ask` to `allow` and allow `edit` on `output/*`. We keep the explicit `deny` rule for `edit` on `input/*`:

```json
[
  { "action": "shell", "resource": "*",        "effect": "allow" },
  { "action": "edit",  "resource": "output/*", "effect": "allow" },
  { "action": "edit",  "resource": "input/*",  "effect": "deny"  }
]
```

**Running OpenCode inside the sandbox.** We add a sixth PDF ([`rag-2005.11401v4.pdf`](https://arxiv.org/pdf/2005.11401v4){:target="_blank" rel="noopener"}) to `./input/` and launch OpenCode inside the sandbox:

```sh
srt --settings ./.srt.json -- opencode --standalone
```

We then send this follow-up prompt:

```text
I have added rag-2005.11401v4.pdf to input/. Use the existing PDF tool to update output/chunks.jsonl for all papers. Check that every input PDF is represented and that there are no empty chunks or duplicate IDs. Save a short report to output/check-report.md. Keep the original PDFs unchanged. Use the installed Python environment without changing the tool or installing packages. Put any checking scripts in output/.
```

With these permissions, OpenCode updates `./output/chunks.jsonl`, writes `./output/check_chunks.py`, and runs it without repeated approval prompts. The sandbox keeps `./input/` read-only:

[![OpenCode CLI running output/check_chunks.py inside SRT with all checks passing]({{ '/assets/lab-02-components/guardrails-srt-result.png' | relative_url }})]({{ '/assets/lab-02-components/guardrails-srt-result.png' | relative_url }}){:target="_blank" rel="noopener"}

Like any security layer, an OS sandbox still has limits depending on your configuration—see SRT's [security limitations](https://github.com/anthropics/sandbox-runtime#security-limitations).

**Optional: Try it yourself.** Reading this walkthrough is enough for the lab. If you want to test `srt` on a disposable copy of your completed `opencode-lab1/` folder, follow the official [SRT documentation](https://github.com/anthropics/sandbox-runtime)—setup varies across macOS, Linux/WSL2, and Windows, and you can also ask OpenCode or another coding assistant to help configure it for your OS. See the [SRT sandbox reference notes]({{ '/downloads/srt-sandbox-notes.md' | relative_url }}){:target="_blank" rel="noopener"} for our macOS/Linux reference configuration.

## References

- [Claude Code: Configure permissions](https://code.claude.com/docs/en/permissions)
- [Anthropic: Beyond permission prompts](https://www.anthropic.com/research/claude-code-sandboxing)
- [Claude Code: Configure the sandboxed Bash tool](https://code.claude.com/docs/en/sandboxing)

{% include lesson-navigation.html previous_url="/lessons/harness-components/tool-use/" previous_title="Tool Use" %}
