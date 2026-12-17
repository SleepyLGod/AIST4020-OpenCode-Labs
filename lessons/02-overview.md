---
layout: default
title: "2. The Agent Harness: An Overview"
parent: "Lab 2: Harness Engineering Overview"
nav_order: 2
nav_exclude: true
search_exclude: true
permalink: /lessons/harness-engineering/overview/
---

# 2. The Agent Harness: An Overview

The diagram below shows how OpenCode organizes the work seen in the [opening terminal screenshot]({{ '/lessons/harness-engineering/#implementation-screenshot' | relative_url }}).

<div markdown="0">
  <a id="harness-flow" class="harness-diagram-link" href="{{ '/assets/lab-02/diagram.html' | relative_url }}" target="_blank" rel="noopener" aria-label="Open flow diagram in a new tab">
    <iframe class="harness-diagram" src="{{ '/assets/lab-02/diagram.html' | relative_url }}" title="One prompt and repeated model calls" tabindex="-1"></iframe>
  </a>
</div>

OpenCode sends requests to the model, executes the requested tools, and includes their results in the next request. The model uses this feedback to choose the next operation, without a new user prompt at each step.

The software around the model that organizes this work is the **agent harness**. Designing how these parts work together is **harness engineering**. The table below maps the relevant concepts to OpenCode's harness components:

| Concept | OpenCode Components | In This Run |
|---|---|---|
| **Agentic Loop** | [SessionRunnerLLM](https://github.com/anomalyco/opencode/blob/1097e2668b1e08ad63bdf0b1c4860b9bc01e420c/packages/core/src/session/runner/llm.ts) | OpenCode continues automatically, stopping after #20 with no new tool calls or pending user input. |
| **Context and Memory Management** | [SessionContext](https://github.com/anomalyco/opencode/blob/1097e2668b1e08ad63bdf0b1c4860b9bc01e420c/packages/core/src/session/context.ts) · [SessionModelRequest](https://github.com/anomalyco/opencode/blob/1097e2668b1e08ad63bdf0b1c4860b9bc01e420c/packages/core/src/session/model-request.ts)<br>[SessionStore](https://github.com/anomalyco/opencode/blob/1097e2668b1e08ad63bdf0b1c4860b9bc01e420c/packages/core/src/session/store.ts) · [SessionCompaction](https://github.com/anomalyco/opencode/blob/1097e2668b1e08ad63bdf0b1c4860b9bc01e420c/packages/core/src/session/compaction.ts) | OpenCode assembles instructions, message history, the new user prompt, and tool definitions into #14.<br>It retains message history for later turns. Auto compaction can summarize longer histories. |
| **Agent Skills** | [SkillInstructions](https://github.com/anomalyco/opencode/blob/1097e2668b1e08ad63bdf0b1c4860b9bc01e420c/packages/core/src/skill/instructions.ts) | OpenCode lists the installed PDF Skill; the model reads its instructions during setup. |
| **Planning and Execution** | Plan/Build modes · [PlanPlugin](https://github.com/anomalyco/opencode/blob/1097e2668b1e08ad63bdf0b1c4860b9bc01e420c/packages/core/src/plugin/plan.ts) | Switching to Build lifts Plan's editing restrictions and tells the model that Plan mode has ended. |
| **Tool Use** | [Tool](https://github.com/anomalyco/opencode/blob/1097e2668b1e08ad63bdf0b1c4860b9bc01e420c/packages/core/src/tool.ts) · [tool/runtime.ts](https://github.com/anomalyco/opencode/blob/1097e2668b1e08ad63bdf0b1c4860b9bc01e420c/packages/core/src/tool/runtime.ts) | OpenCode provides tool definitions, then validates and executes the model's two `write` calls. |
| **Guardrails** | [Permission](https://github.com/anomalyco/opencode/blob/1097e2668b1e08ad63bdf0b1c4860b9bc01e420c/packages/core/src/permission.ts) | Permission rules are used to restrict edits in Plan mode and require approval for file writes during implementation. |

We will now follow #14, from the implementation prompt through the model's response and OpenCode's file writes, to the next request, #15.

{% include lesson-navigation.html previous_url="/lessons/harness-engineering/preparation/" previous_title="Preparation" next_url="/lessons/harness-engineering/model-request/" next_title="Preparing the Model Request" %}
