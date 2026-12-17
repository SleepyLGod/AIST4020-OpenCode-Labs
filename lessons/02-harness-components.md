---
layout: default
title: "Lab 2: Behind the Magic of OpenCode"
nav_order: 3
has_children: true
has_toc: false
permalink: /lessons/harness-components/
---

# Behind the Magic of OpenCode: Harness Engineering

Imagine building the PDF tool from Lab 1 with just you and a model, without OpenCode. First, you describe the tools the model can request and the inputs they need. The model asks to run a test; you run it and send back the output. You also keep the conversation history and include the relevant messages in the next request. You repeat this process as the task progresses.

With OpenCode, you state your task requirements and approve the actions you agree to. OpenCode manages the model calls and tool execution for you. The software around the model that organizes this work is the **agent harness**. Designing how its components work together is **harness engineering**.

The table below connects the concepts behind these behaviors to OpenCode's components:

| Concept | OpenCode Components | In Lab 1 |
|---|---|---|
| [**1. The Agentic Loop**]({{ '/lessons/harness-components/agentic-loop/' | relative_url }}) | [SessionRunnerLLM](https://github.com/anomalyco/opencode/blob/1097e2668b1e08ad63bdf0b1c4860b9bc01e420c/packages/core/src/session/runner/llm.ts) | OpenCode automatically runs the loop: call the model, execute its requested tools, and send the results back for the next model call. |
| [**2. Context and Memory Management**]({{ '/lessons/harness-components/context-and-memory/' | relative_url }}) | [SessionContext](https://github.com/anomalyco/opencode/blob/1097e2668b1e08ad63bdf0b1c4860b9bc01e420c/packages/core/src/session/context.ts) · [SessionModelRequest](https://github.com/anomalyco/opencode/blob/1097e2668b1e08ad63bdf0b1c4860b9bc01e420c/packages/core/src/session/model-request.ts)<br>[SessionStore](https://github.com/anomalyco/opencode/blob/1097e2668b1e08ad63bdf0b1c4860b9bc01e420c/packages/core/src/session/store.ts) · [SessionCompaction](https://github.com/anomalyco/opencode/blob/1097e2668b1e08ad63bdf0b1c4860b9bc01e420c/packages/core/src/session/compaction.ts) | OpenCode assembles instructions, message history, any new user prompt, and tool definitions for each model request.<br>It retains message history for later model calls and can summarize longer histories through compaction. |
| [**3. Agent Skills**]({{ '/lessons/harness-components/agent-skills/' | relative_url }}) | [SkillInstructions](https://github.com/anomalyco/opencode/blob/1097e2668b1e08ad63bdf0b1c4860b9bc01e420c/packages/core/src/skill/instructions.ts) | OpenCode automatically includes the PDF Skill's name and description in the model's context. The model then requests its full instructions. |
| [**4. Planning and Execution**]({{ '/lessons/harness-components/planning-and-execution/' | relative_url }}) | Plan/Build agents · [PlanPlugin](https://github.com/anomalyco/opencode/blob/1097e2668b1e08ad63bdf0b1c4860b9bc01e420c/packages/core/src/plugin/plan.ts) | Plan mode restricts edits for read-only exploration and discussion; switching to Build lifts those restrictions and tells the model that Plan mode has ended. |
| [**5. Tool Use**]({{ '/lessons/harness-components/tool-use/' | relative_url }}) | [Tool](https://github.com/anomalyco/opencode/blob/1097e2668b1e08ad63bdf0b1c4860b9bc01e420c/packages/core/src/tool.ts) · [tool/runtime.ts](https://github.com/anomalyco/opencode/blob/1097e2668b1e08ad63bdf0b1c4860b9bc01e420c/packages/core/src/tool/runtime.ts) | OpenCode provides tool definitions, then validates and executes the model's tool calls to write files and run commands. |
| [**6. Guardrails**]({{ '/lessons/harness-components/guardrails/' | relative_url }}) | [Permission](https://github.com/anomalyco/opencode/blob/1097e2668b1e08ad63bdf0b1c4860b9bc01e420c/packages/core/src/permission.ts) | Permission rules restrict edits in Plan mode and gate file writes and shell commands during implementation. |

We will revisit the [**Demo Trace from Lab 1**]({{ '/lessons/getting-started/trace/' | relative_url }}) and OpenCode's source code to see how each component is designed and how they work together.

{% include lesson-navigation.html previous_url="/lessons/getting-started/build/" previous_title="Build with OpenCode" next_url="/lessons/harness-components/agentic-loop/" next_title="The Agentic Loop" %}
