---
layout: default
title: "5. Tool Use"
parent: "Lab 2: Behind the Magic of OpenCode"
nav_order: 5
permalink: /lessons/harness-components/tool-use/
---

# 5. Tool Use

In `#14`, the model saw a JSON description of `write` in the request, returned two `write` calls in its response, and OpenCode paused for our approval before creating `chunk_pdfs.py` and `test_chunk_pdfs.py`.

Every tool in an agent harness has two faces: **what the model sees** (how to call it) and **what the harness runs** (how to validate and execute that call). Below, we see how OpenCode registers both together and uses them before and after each model call.

## 5.1 Defining and Registering a Tool

Each built-in tool registers itself in OpenCode's [Tool registry](https://github.com/anomalyco/opencode/blob/1097e2668b1e08ad63bdf0b1c4860b9bc01e420c/packages/core/src/tool.ts#L200) as a single unit. In [write.ts](https://github.com/anomalyco/opencode/blob/1097e2668b1e08ad63bdf0b1c4860b9bc01e420c/packages/core/src/tool/plugin/write.ts#L20), the `write` tool declares its `Input` schema (`path` and `content`) alongside its `execute` handler:

```text
20  export const name = "write"
    ...
23  export const Input = Schema.Struct({
24    path: Schema.String.annotate({
25      description: "Path to the file to write to",
26    }),
27    content: Schema.String.annotate({ description: "Content to write to the file" }),
28  })
```

```text
57  editor.add({
58    name,
      ...
62    input: Input,
      ...
64    execute: (input, context) =>
65      Effect.gen(function* () {
          ...
78        yield* permission.assert({
79          action: "edit",
80          resources: [target.resource],
            ...
86        })
87        const result = yield* fileMutation.writeTextPreservingBom({ target, content: input.content })
          ...
97  }),
```

**`Input`** specifies the arguments the model must supply; **`execute`** provides the code OpenCode runs. `editor.add()` registers both under the name `write`.

## 5.2 Before and After a Model Call

[tool/runtime.ts](https://github.com/anomalyco/opencode/blob/1097e2668b1e08ad63bdf0b1c4860b9bc01e420c/packages/core/src/tool/runtime.ts#L21) connects registered tools to the two sides of the loop through `definition()` and `execute()`:

```text
21  export const definition = (tool: Tool.Info<any, any>): ToolDefinition => ({
22    type: "tool",
23    name: effectiveName(tool),
24    description: tool.description,
25    inputSchema: inputJsonSchema(tool.input),
      ...
27  })
28
29  export const execute = (tool: Tool.Info<any, any>, input: unknown, context: Tool.Context) =>
30    Effect.gen(function* () {
31      const decoded = yield* decodeInput(tool, input)
        ...
37      const result = yield* tool.execute(decoded, context).pipe(
          ...
45      )
        ...
61    })
```

- **Before the call (`definition`):** After permissions filter out disabled tools (such as `write` during Plan mode in [Section 4.1]({{ '/lessons/harness-components/planning-and-execution/#41-plan-mode-read-only-boundaries-and-multi-turn-discussion' | relative_url }})), OpenCode converts each active tool's `Input` into a JSON schema for the request's **`tools` array** and includes matching tool guidance in the **`system` message** ([Section 2.1]({{ '/lessons/harness-components/context-and-memory/#21-context-management-preparing-each-model-request' | relative_url }})).
- **After the response (`execute`):** When `#14 Response` requests `write`, OpenCode never passes raw model JSON straight to disk:
  1. [Tool](https://github.com/anomalyco/opencode/blob/1097e2668b1e08ad63bdf0b1c4860b9bc01e420c/packages/core/src/tool.ts#L306) verifies that `"write"` is active for this request, and `decodeInput()` (line 31) checks the arguments against `Input`. If a tool is unavailable or its arguments are invalid, OpenCode returns a `Tool.Error` result so the model can fix its call on the next turn instead of crashing the harness.
  2. Once validated, `tool.execute()` (lines 37–45) runs `write`'s implementation—pausing at `permission.assert()` for our approval ([**Section 6: Guardrails**]({{ '/lessons/harness-components/guardrails/' | relative_url }})), writing `chunk_pdfs.py`, and returning the result text. Session storage then saves that result ([Section 2.2]({{ '/lessons/harness-components/context-and-memory/#22-memory-saving-and-reusing-session-history' | relative_url }})), and the loop runner continues with `#15` ([Section 1.2]({{ '/lessons/harness-components/agentic-loop/#12-from-tool-calls-to-the-next-request' | relative_url }})).

{% include lesson-navigation.html previous_url="/lessons/harness-components/planning-and-execution/" previous_title="Planning and Execution" next_url="/lessons/harness-components/guardrails/" next_title="Guardrails" %}
