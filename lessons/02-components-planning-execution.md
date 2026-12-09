---
layout: default
title: "4. Planning and Execution"
parent: "Lab 2: Behind the Magic of OpenCode"
nav_order: 4
permalink: /lessons/harness-components/planning-and-execution/
---

# 4. Planning and Execution

In Lab 1, before writing `chunk_pdfs.py`, we switched to **Plan** mode ([#13]({{ '/downloads/lab1-trace-demo.html' | relative_url }}#/session/ses_e3b26034dffevfCDf3plyBVSPC/record/13){:target="_blank" rel="noopener"}). OpenCode proposed a design without touching any project files, and reminded us at the end of its reply to switch to **Build** before implementing. Only after we switched to **Build** ([#14–#20]({{ '/downloads/lab1-trace-demo.html' | relative_url }}#/session/ses_e3b26034dffevfCDf3plyBVSPC/record/14){:target="_blank" rel="noopener"}) did it create files and run tests.

Separating **planning** from **execution** is a general **plan-and-execute** workflow across modern coding agents—including **OpenCode** (`Plan` / `Build`), **Claude Code** (Plan Mode), and **OpenAI Codex** (`/plan`). Instead of letting the model edit files immediately, the harness splits work into read-only planning and execution for two reasons:

- **Safe exploration:** the model can inspect the repository without accidentally editing files or running destructive commands.
- **Multi-turn alignment:** you and the model can clarify requirements and revise the approach over several turns before touching any code.

Where does OpenCode put these rules—in **code and permissions**, in **harness reminders**, or in **your own instructions**?

## 4.1 Plan Mode: Read-Only Boundaries and Multi-Turn Discussion

**1. Code and permissions (the read-only boundary).** OpenCode represents primary modes like Plan and Build as built-in agents (the `/agents` menu from Lab 1). [PlanPlugin](https://github.com/anomalyco/opencode/blob/1097e2668b1e08ad63bdf0b1c4860b9bc01e420c/packages/core/src/plugin/plan.ts#L34) defines Plan as a read-only agent, allows the `question` tool, and denies `edit` everywhere except its own `~/.opencode/plan` folder:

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

Our Lab 1 project's `opencode.json` tightens Plan mode further by denying both `edit` and `shell` on `*` outright (overriding the plan-folder exception above). When `SessionContext.select()` builds the tool list in [**Section 2.1**]({{ '/lessons/harness-components/context-and-memory/#21-context-management-preparing-each-model-request' | relative_url }}), [Tool.snapshot()](https://github.com/anomalyco/opencode/blob/1097e2668b1e08ad63bdf0b1c4860b9bc01e420c/packages/core/src/tool.ts#L255) removes any wholly disabled tool before the request is sent. Open [**#13 → Request → Raw request → REQUEST BODY**]({{ '/downloads/lab1-trace-demo.html' | relative_url }}#/session/ses_e3b26034dffevfCDf3plyBVSPC/record/13){:target="_blank" rel="noopener"}: the `tools` array contains only **6** read-only and clarifying tools (`glob`, `grep`, `read`, `skill`, `webfetch`, `question`)—`write`, `edit`, and `shell` are not even sent to the model. Read-only mode is enforced in code, not just by wording.

**2. Harness `<system-reminder>` (multi-turn discussion).** Permissions block edits, while [PlanPlugin's `enter` reminder](https://github.com/anomalyco/opencode/blob/1097e2668b1e08ad63bdf0b1c4860b9bc01e420c/packages/core/src/plugin/plan.ts#L14) tells the model how to behave in conversation:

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

When we switched to Plan before `#13`, [PlanPlugin](https://github.com/anomalyco/opencode/blob/1097e2668b1e08ad63bdf0b1c4860b9bc01e420c/packages/core/src/plugin/plan.ts#L75) inserted this block as a `role: "user"` message right before our prompt. Because you stay in Plan mode until you switch agents (line 20), planning is **multi-turn**: you can ask follow-up questions and refine the plan across several turns before anything is implemented.

**3. Asking clarifying questions.** Allowing the `question` tool (line 38) lets the model ask structured questions; it does not require the model to ask first. The Plan reminder above tells it to discuss the plan, but does not explicitly encourage clarifying questions. Our Lab 1 `AGENTS.md` does: "Understand the goal first. Ask when an important requirement is unclear."

## 4.2 Switching to Build Mode: Lifting Restrictions

When we switched to **Build** before `#14`, two things changed together:

1. **Editing and shell tools returned:** `Tool.snapshot(permissions)` restored the blocked tools—including `write`, `edit`, and `shell`—bringing [**#14 → Request**]({{ '/downloads/lab1-trace-demo.html' | relative_url }}#/session/ses_e3b26034dffevfCDf3plyBVSPC/record/14){:target="_blank" rel="noopener"} from **6** tools back to **10** so `#14 Response` could emit `write` calls.
2. **A `leave` reminder canceled the earlier Plan reminder:** Because `#13`'s Plan reminder is still in the replayed message history ([Section 2.1]({{ '/lessons/harness-components/context-and-memory/#21-context-management-preparing-each-model-request' | relative_url }})), [PlanPlugin](https://github.com/anomalyco/opencode/blob/1097e2668b1e08ad63bdf0b1c4860b9bc01e420c/packages/core/src/plugin/plan.ts#L23) injects a second reminder right before `#14`'s prompt:

```text
23  const leave = `<system-reminder>
24  You are NO LONGER in Plan mode. The previous Plan restrictions no longer apply. Any Plan mode instructions from earlier in this conversation are no longer active.
25  </system-reminder>`
```

You can see it directly in `#14 → Request → Raw request → REQUEST BODY`, right below `#13`'s plan:

[![#14 Raw request: the Plan/Build reminder outlined in red]({{ '/assets/lab-02/05-reminder-highlighted.png' | relative_url }})]({{ '/assets/lab-02/05-reminder-highlighted.png' | relative_url }}){:target="_blank" rel="noopener"}

| Layer | What it controls in OpenCode's Plan → Build workflow |
|---|---|
| **Code & permissions** (`PlanPlugin` + `opencode.json`) | In Lab 1, our Plan-mode settings exclude `write`, `edit`, and `shell` from the tools offered to the model. Switching to Build makes them available again, but their use still follows the project's permission rules. |
| **Harness `<system-reminder>`** (`PlanPlugin`) | Guides multi-turn behavior: tells the model to discuss without implementing until you switch agents, then cancels Plan instructions in Build. |
| **Your instructions** (`AGENTS.md` / user prompt) | Shapes how the model plans—such as encouraging it to ask clarifying questions before proposing a plan. |

{% include lesson-navigation.html previous_url="/lessons/harness-components/agent-skills/" previous_title="Agent Skills" next_url="/lessons/harness-components/tool-use/" next_title="Tool Use" %}
