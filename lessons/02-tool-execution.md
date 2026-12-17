---
layout: default
title: "4. Executing the Model's Tool Calls"
parent: "Lab 2: Harness Engineering Overview"
nav_order: 4
nav_exclude: true
search_exclude: true
permalink: /lessons/harness-engineering/tool-execution/
---

# 4. Executing the Model's Tool Calls

<span id="41-read-the-models-response"></span>

OpenCode has sent the request. Let's first look at the model's response. Open [#14]({{ '/downloads/lab1-trace-demo.html' | relative_url }}#/session/ses_e3b26034dffevfCDf3plyBVSPC/record/14){:target="_blank" rel="noopener"} **→ Response → Raw response → RESPONSE BODY**:

[![#14 Response body with six numbered parts and two tool calls outlined; long Python code omitted]({{ '/assets/lab-02/response14-full-numbered.png' | relative_url }})]({{ '/assets/lab-02/response14-full-numbered.png' | relative_url }}){:target="_blank" rel="noopener"}

The six numbered parts show:

1. **The model's role.** Inside `choices[0].delta`, `role` is `assistant`.
2. **Write `chunk_pdfs.py`.** Here, `function.name` is `write`. Its `function.arguments` string contains `path` and `content`: the filename and Python code to write. The outer `delta.content` is ordinary reply text, empty here; it is not the file content.
3. **Write `test_chunk_pdfs.py`.** The second call uses the same tool, with a different `path` and `content`.
4. **Finish reason.** The API reports `finish_reason: "tool_calls"` because the model requested tools.
5. **Token usage.** `usage` reports token counts.
6. **`[DONE]`** marks the end of the response stream for #14.

OpenCode [reads the two calls](https://github.com/anomalyco/opencode/blob/1097e2668b1e08ad63bdf0b1c4860b9bc01e420c/packages/ai/src/protocols/openai-chat.ts#L1062) from `delta.tool_calls` and handles them through the tool-execution steps in [diagram step 5A]({{ '/lessons/harness-engineering/overview/#harness-flow' | relative_url }}).

<span id="42-find-and-run-the-tool"></span>
<span id="41-find-and-run-the-tool"></span>
<span id="41-from-a-tool-call-to-an-operation"></span>

## 4.1 Starting from a Tool Call

Both calls have `function.name: "write"`. OpenCode's [Tool](https://github.com/anomalyco/opencode/blob/1097e2668b1e08ad63bdf0b1c4860b9bc01e420c/packages/core/src/tool.ts#L313) component uses this name to select the `write` tool defined in [write.ts](https://github.com/anomalyco/opencode/blob/1097e2668b1e08ad63bdf0b1c4860b9bc01e420c/packages/core/src/tool/plugin/write.ts#L20), which we saw in [Section 3.4]({{ '/lessons/harness-engineering/model-request/#34-tool-definitions' | relative_url }}). That file contains both the tool definition sent to the model and the code OpenCode runs when the tool is called.

Before running that code, [tool/runtime.ts](https://github.com/anomalyco/opencode/blob/1097e2668b1e08ad63bdf0b1c4860b9bc01e420c/packages/core/src/tool/runtime.ts#L29) checks the arguments from `function.arguments` against the tool's input schema: both `path` and `content` must be present and must be strings.

The arguments meet the tool's input requirements, but OpenCode must still check whether the file write is allowed.

<span id="43-approval-file-write-and-result"></span>
<span id="42-approval-file-write-and-result"></span>

## 4.2 Permission Before Execution

Before creating `chunk_pdfs.py`, OpenCode asks for approval:

[![CLI: approval before writing chunk\_pdfs.py]({{ '/assets/lab-02/11.png' | relative_url }})]({{ '/assets/lab-02/11.png' | relative_url }}){:target="_blank" rel="noopener"}

OpenCode's [Permission](https://github.com/anomalyco/opencode/blob/1097e2668b1e08ad63bdf0b1c4860b9bc01e420c/packages/core/src/permission.ts#L222) component checks the permission rules for the requested file change. These rules specify whether OpenCode may change the file automatically, must ask us first, or must refuse. Here, it waits for our approval before writing: this is an execution-side **guardrail**. We will explore permission rules and guardrails in later labs.

Inside [write.ts](https://github.com/anomalyco/opencode/blob/1097e2668b1e08ad63bdf0b1c4860b9bc01e420c/packages/core/src/tool/plugin/write.ts#L79), the `write` tool's execution code calls Permission before changing the file. It checks the `edit` permission, which covers file changes including creating new files.

Once we approve, OpenCode writes the Python code from the call's `content` argument to `chunk_pdfs.py`.

After creating the file, the `write` tool [returns](https://github.com/anomalyco/opencode/blob/1097e2668b1e08ad63bdf0b1c4860b9bc01e420c/packages/core/src/tool/plugin/write.ts#L39) "`Created file successfully: chunk_pdfs.py`" to OpenCode's [session runner](https://github.com/anomalyco/opencode/blob/1097e2668b1e08ad63bdf0b1c4860b9bc01e420c/packages/core/src/session/runner/step.ts#L121). [Section 5]({{ '/lessons/harness-engineering/feedback/' | relative_url }}) shows how OpenCode includes this result in request #15 to the model.

{% include lesson-navigation.html previous_url="/lessons/harness-engineering/model-request/" previous_title="Preparing the Model Request" next_url="/lessons/harness-engineering/feedback/" next_title="When OpenCode Continues or Stops" %}
