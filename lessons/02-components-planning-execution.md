---
layout: default
title: "4. Planning and Execution"
parent: "Lab 2: Anatomy of OpenCode's Agent Harness"
nav_order: 4
permalink: /lessons/harness-components/planning-and-execution/
---

# 4. Planning and Execution

In Lab 1, before writing `chunk_pdfs.py`, we switched to **Plan** mode ([#13]({{ '/downloads/lab1-trace-demo.html' | relative_url }}#/session/ses_e3b26034dffevfCDf3plyBVSPC/record/13){:target="_blank" rel="noopener"}). OpenCode proposed a design without touching any project files, and reminded us at the end of its reply to switch to **Build** before implementing. Only after we switched to **Build** ([#14–#20]({{ '/downloads/lab1-trace-demo.html' | relative_url }}#/session/ses_e3b26034dffevfCDf3plyBVSPC/record/14){:target="_blank" rel="noopener"}) did it create files and run tests.

Separating **planning** from **execution** is a common **plan-and-execute** workflow across modern coding agents—including [**OpenCode**](https://opencode.ai/docs/agents/#built-ins) (`Plan` / `Build`), [**Claude Code**](https://code.claude.com/docs/en/common-workflows#plan-before-editing) (Plan Mode), and [**OpenAI Codex**](https://developers.openai.com/codex) (`/plan`).

OpenCode implements **Plan** and **Build** as two built-in agents in the `/agents` menu. Switching between them changes the **tool permissions** that control what the model can do. OpenCode also adds a **built-in reminder prompt** (`<system-reminder>`) to tell the model how to behave in the new mode.

## 4.1 Plan Mode: Read-Only Boundaries and Multi-Turn Discussion

**1. Tool permissions (what the model can call).** [PlanPlugin](https://github.com/anomalyco/opencode/blob/1097e2668b1e08ad63bdf0b1c4860b9bc01e420c/packages/core/src/plugin/plan.ts#L34) configures the built-in `Plan` agent to allow the [`question` tool](https://github.com/anomalyco/opencode/blob/1097e2668b1e08ad63bdf0b1c4860b9bc01e420c/packages/core/src/tool/plugin/question.ts#L12)—so the model can ask you clarifying questions—and to deny file edits everywhere except `~/.opencode/plan`:

```text
34  editor.update(plan, (item) => {
35    item.name = Agent.Name.make("Plan")
36    item.description = "Read-only agent for exploring the codebase and planning work before implementation."
      ...
38    item.permissions.push({ action: "question", resource: "*", effect: "allow" })
39    item.permissions.push({ action: "edit", resource: "*", effect: "deny" })
40    item.permissions.push({ action: "edit", resource: path.join(directory, "*"), effect: "allow" })
41  })
```

*Here, the `edit` permission covers both the `edit` and `write` tools, and `directory` points to `~/.opencode/plan`—the folder where OpenCode saves a plan document if you explicitly ask for one.*
{: .fs-3 }

You can also customize Plan mode's permissions per project. The [starter project from Lab 1]({{ '/lessons/getting-started/explore/' | relative_url }}) includes `./opencode.json`, which disables both file editing and shell commands in Plan mode, even preventing OpenCode from saving plan files. We will examine these permission rules in [Section 6]({{ '/lessons/harness-components/guardrails/#61-level-1--level-2-from-instructions-to-permission-rules' | relative_url }}).

**2. Mode `<system-reminder>` (how the model should behave).** Permissions control which tools are available to the model, while [PlanPlugin's `enter` reminder](https://github.com/anomalyco/opencode/blob/1097e2668b1e08ad63bdf0b1c4860b9bc01e420c/packages/core/src/plugin/plan.ts#L14) encourages the model to discuss the plan directly with you, avoid modifying files, and wait until you switch agents:

```text
14  const enter = (directory: string) => `<system-reminder>
15  You are in Plan mode. Discuss the plan with the user directly in the conversation. Do not create or update plan files unless the user explicitly asks you to; when they do, write them only in:
16  ${directory}
17
18  Do not modify any other files or ask a subagent to do so.
19
20  You remain in Plan mode until the user switches agents. If the user asks you to implement changes, do not do so. Tell them they need to switch agents.
21  </system-reminder>`
```

**How does OpenCode apply both when you switch to Plan?** Take [**#13 → Request → Raw request → REQUEST BODY**]({{ '/downloads/lab1-trace-demo.html' | relative_url }}#/session/ses_e3b26034dffevfCDf3plyBVSPC/record/13){:target="_blank" rel="noopener"}, built by the previously introduced **Prepare model input** step:

- **Blocked tools are stripped on every request:** As long as you stay in Plan mode, [Tool.snapshot()](https://github.com/anomalyco/opencode/blob/1097e2668b1e08ad63bdf0b1c4860b9bc01e420c/packages/core/src/tool.ts#L255) removes every wholly denied tool before each request is sent. In `#13`, the `tools` array contains only **6** read-only and clarifying tools (`glob`, `grep`, `read`, `skill`, `webfetch`, `question`)—`write`, `edit`, and `shell` are not even sent to the model.
- **The `enter` reminder is added to `messages`:** When you switch to Plan, [PlanPlugin](https://github.com/anomalyco/opencode/blob/1097e2668b1e08ad63bdf0b1c4860b9bc01e420c/packages/core/src/plugin/plan.ts#L75) inserts the `<system-reminder>` block above as a `user` message right before your new user prompt. This reminder is inserted once and remains in the saved session history for subsequent requests.

The `question` tool lets the model ask you questions. You can tell it when to ask in `AGENTS.md` or in your prompt. For example, our Lab 1 `AGENTS.md` says: *"Understand the goal first. Ask when an important requirement is unclear."*

## 4.2 Switching to Build Mode: Lifting Restrictions

Switching to **Build** before `#14` changed both the available tools and the model's instructions:

1. **Previously blocked tools were restored:** `write`, `edit`, `shell`, and `opencode_worktree_remove` returned to the `tools` array, bringing [**#14 → Request**]({{ '/downloads/lab1-trace-demo.html' | relative_url }}#/session/ses_e3b26034dffevfCDf3plyBVSPC/record/14){:target="_blank" rel="noopener"} from **6** tools back to **10** so the model could create files and run tests.
2. **A `leave` reminder told the model that Plan mode had ended.** [PlanPlugin](https://github.com/anomalyco/opencode/blob/1097e2668b1e08ad63bdf0b1c4860b9bc01e420c/packages/core/src/plugin/plan.ts#L23) inserted it as a `user` message just before our implementation prompt in #14:

```text
23  const leave = `<system-reminder>
24  You are NO LONGER in Plan mode. The previous Plan restrictions no longer apply. Any Plan mode instructions from earlier in this conversation are no longer active.
25  </system-reminder>`
```

You can see it directly in `#14 → Request → Raw request → REQUEST BODY`, right below `#13`'s plan:

[![#14 Raw request: the Plan/Build reminder outlined in red]({{ '/assets/lab-02/05-reminder-highlighted.png' | relative_url }})]({{ '/assets/lab-02/05-reminder-highlighted.png' | relative_url }}){:target="_blank" rel="noopener"}

## References

- [OpenCode: Built-in Build and Plan agents](https://opencode.ai/docs/agents/#built-ins)
- [Claude Code: Plan before editing](https://code.claude.com/docs/en/common-workflows#plan-before-editing)
- [OpenAI Codex](https://developers.openai.com/codex)
- [Anthropic: Building effective agents](https://www.anthropic.com/research/building-effective-agents)

{% include lesson-navigation.html previous_url="/lessons/harness-components/agent-skills/" previous_title="Agent Skills" next_url="/lessons/harness-components/tool-use/" next_title="Tool Use" %}
