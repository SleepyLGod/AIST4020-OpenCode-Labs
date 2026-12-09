---
layout: default
title: "3. Agent Skills"
parent: "Lab 2: Behind the Magic of OpenCode"
nav_order: 3
permalink: /lessons/harness-components/agent-skills/
---

# 3. Agent Skills

In [**Section 2**]({{ '/lessons/harness-components/context-and-memory/' | relative_url }}), we saw that OpenCode loads `AGENTS.md` into the system message on every request. That works well for concise, always-on project rules. By contrast, specialized workflows such as Lab 1's **529-line** `pdf-extraction` `SKILL.md` (~16.7 KB) are too large and task-specific to inject upfront on every turn.

Following the [Agent Skills](https://agentskills.io/home) **progressive disclosure** pattern, OpenCode exposes only a compact catalog upfront and leaves a Skill's full instructions—and any bundled resources—to be loaded on demand. Below, we see how OpenCode wires that into its context pipeline and Lab 1 trace.

## 3.1 Discovery: Injecting the Skill Catalog

In [**Section 2.1**]({{ '/lessons/harness-components/context-and-memory/#21-context-management-preparing-each-model-request' | relative_url }}), `SessionContext.select()` calls `skillInstructions.load(permissions)` on every step. Inside [SkillInstructions](https://github.com/anomalyco/opencode/blob/1097e2668b1e08ad63bdf0b1c4860b9bc01e420c/packages/core/src/skill/instructions.ts#L79), `load()` checks permissions, keeps only three short fields for each allowed Skill—`id`, `name`, and `description`—and formats them as an `<available_skills>` list:

```text
79  load: Effect.fn("SkillInstructions.load")(function* (permissions) {
80    const available = Skill.available(yield* skills.list(), permissions)
81      .flatMap((skill) =>
82        skill.description === undefined || skill.autoinvoke === false
83          ? []
84          : [{ id: skill.id, name: skill.name, description: skill.description }],
85      )
```

After installing `pdf-extraction`, OpenCode adds an update message to tell the model that the Skill is available. Open [**#8 → Request → Raw request → REQUEST BODY**]({{ '/downloads/lab1-trace-demo.html' | relative_url }}#/session/ses_e3b26034dffevfCDf3plyBVSPC/record/8){:target="_blank" rel="noopener"} and scroll to the end of `messages`. Wrapped in `<system-update>`, the message contains brief instructions for loading Skills and the new Skill's ID, name, and description—not its full `SKILL.md`. Below is its Skill catalog excerpt:

```xml
<available_skills>
  <skill>
    <id>pdf-extraction</id>
    <name>pdf-extraction</name>
    <description>Extract text, tables, and metadata from PDFs using pdfplumber</description>
  </skill>
</available_skills>
```

At this point, the model knows *what* `pdf-extraction` is for, without paying the context cost of its 529-line manual.

## 3.2 Activation: Loading Full Instructions on Demand

Once the catalog is visible, the model can request a Skill's full instructions. In the Demo Trace, [**#8 → Response**]({{ '/downloads/lab1-trace-demo.html' | relative_url }}#/session/ses_e3b26034dffevfCDf3plyBVSPC/record/8){:target="_blank" rel="noopener"} called `read` on `.agents/skills/pdf-extraction/SKILL.md` (already shown in an earlier directory listing), and the full 529 lines entered context only in [**#9 → Request**]({{ '/downloads/lab1-trace-demo.html' | relative_url }}#/session/ses_e3b26034dffevfCDf3plyBVSPC/record/9){:target="_blank" rel="noopener"}.

OpenCode also provides a built-in **`skill`** tool to load a Skill's full instructions by `id`, as shown in this separate Lab 1 run:

[![OpenCode loading the pdf-extraction Skill via the skill tool]({{ '/assets/lab-01-pdf/skill-loaded.png' | relative_url }})]({{ '/assets/lab-01-pdf/skill-loaded.png' | relative_url }}){:target="_blank" rel="noopener"}

If a Skill also includes extra reference files or helper scripts, the model loads or runs them only when needed, keeping unused material out of context.

| Mechanism | Loaded up front | When full text enters context |
|---|---|---|
| **`AGENTS.md`** | Full project/user rules (in the system message) | From the start of every session |
| **Agent Skills** | Only `id`, `name`, and `description` | On demand, when the model (or user) activates the Skill |

{% include lesson-navigation.html previous_url="/lessons/harness-components/context-and-memory/" previous_title="Context and Memory Management" next_url="/lessons/harness-components/planning-and-execution/" next_title="Planning and Execution" %}
