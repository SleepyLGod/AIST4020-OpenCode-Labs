---
layout: default
title: "5. Tool Use"
parent: "Lab 2: Anatomy of OpenCode's Agent Harness"
nav_order: 5
permalink: /lessons/harness-components/tool-use/
---

# 5. Tool Use

Switching to **Build** makes the `write` tool available to the model. When the model returns a response containing a `write` tool call, how does OpenCode turn that call into an actual file?

## 5.1 Defining and Registering a Tool

A tool needs an **input schema** that specifies its arguments and an **execution function** that performs the action. OpenCode uses the same schema to tell the model what arguments to provide and to check the arguments it receives.

In [write.ts](https://github.com/anomalyco/opencode/blob/1097e2668b1e08ad63bdf0b1c4860b9bc01e420c/packages/core/src/tool/plugin/write.ts#L20), OpenCode defines the schema `Input`, then calls `editor.add()` to register it together with `execute` in the [Tool registry](https://github.com/anomalyco/opencode/blob/1097e2668b1e08ad63bdf0b1c4860b9bc01e420c/packages/core/src/tool.ts#L200):

```text
20  export const name = "write"
    ...
23  export const Input = Schema.Struct({
24    path: Schema.String.annotate({
25      description: "Path to the file to write to",
26    }),
27    content: Schema.String.annotate({ description: "Content to write to the file" }),
28  })
    ...
57  editor.add({
58    name,
59    options: { codemode: false, permission: "edit" },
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

- **Input schema (`Input`):** declares the arguments every `write` call must supply—two required strings, `path` and `content`, each with a short description for the model.
- **Execution function (`execute`):** calls `permission.assert()` to check whether writing to `path` is allowed, pausing for user approval or blocking forbidden paths. If allowed, it writes `content` to `path` and returns the result text. [**Section 6: Guardrails**]({{ '/lessons/harness-components/guardrails/' | relative_url }}) explains these permission checks in detail.

During registration, [tool/runtime.ts](https://github.com/anomalyco/opencode/blob/1097e2668b1e08ad63bdf0b1c4860b9bc01e420c/packages/core/src/tool/runtime.ts#L21) converts `Input` into a JSON schema (`inputSchema`) for the model:

```text
21  export const definition = (tool: Tool.Info<any, any>): ToolDefinition => ({
22    type: "tool",
23    name: effectiveName(tool),
24    description: tool.description,
25    inputSchema: inputJsonSchema(tool.input),
      ...
27  })
```

## 5.2 Before and After a Model Call

**Before the call.** During the **Prepare model input** step ([Section 2.1]({{ '/lessons/harness-components/context-and-memory/#21-context-management-preparing-each-model-request' | relative_url }})), OpenCode filters the registered tools using the current mode's permissions—for example, excluding `write` in Plan mode under our Lab 1 settings ([Section 4.1]({{ '/lessons/harness-components/planning-and-execution/#41-plan-mode-read-only-boundaries-and-multi-turn-discussion' | relative_url }})). For each tool that remains available, OpenCode converts its stored definition into the API format and places its `inputSchema` under `function.parameters` inside the request's **`tools` array** (matching the `write` JSON block shown in Section 2.1).

**After the response.** OpenCode [looks up each requested tool by name](https://github.com/anomalyco/opencode/blob/1097e2668b1e08ad63bdf0b1c4860b9bc01e420c/packages/core/src/tool.ts#L313) among the tools available for this request. In #14, both calls specify `function.name: "write"`.

The shared `execute` function in [tool/runtime.ts](https://github.com/anomalyco/opencode/blob/1097e2668b1e08ad63bdf0b1c4860b9bc01e420c/packages/core/src/tool/runtime.ts#L29) validates the arguments before calling the tool's own `execute` function:

```text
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

1. **Validate the call:** OpenCode [checks](https://github.com/anomalyco/opencode/blob/1097e2668b1e08ad63bdf0b1c4860b9bc01e420c/packages/core/src/tool.ts#L306) that the requested tool is available and validates the arguments against that tool's input schema (`decodeInput()`). If validation fails, OpenCode returns the error as a tool result so the model can correct its call.

   For example, in [**#4 → Response**]({{ '/downloads/lab1-trace-demo.html' | relative_url }}#/session/ses_e3b26034dffevfCDf3plyBVSPC/record/4){:target="_blank" rel="noopener"}, the model called `question` without the required `options` field. OpenCode reported `questions[0].options: Missing key` in [**#5 → Request**]({{ '/downloads/lab1-trace-demo.html' | relative_url }}#/session/ses_e3b26034dffevfCDf3plyBVSPC/record/5){:target="_blank" rel="noopener"}, and the model retried with `options` in [**#5 → Response**]({{ '/downloads/lab1-trace-demo.html' | relative_url }}#/session/ses_e3b26034dffevfCDf3plyBVSPC/record/5){:target="_blank" rel="noopener"}.

2. **Execute the tool:** Once the arguments are valid, OpenCode calls the tool's `execute` function from Section 5.1. For `chunk_pdfs.py` in #14, it returns `"Created file successfully: chunk_pdfs.py"`.

Session storage then saves that result in SQLite ([Section 2.2]({{ '/lessons/harness-components/context-and-memory/#22-memory-saving-and-reusing-session-history' | relative_url }})), and the loop runner sends it back to the model in `#15` ([Section 1.2]({{ '/lessons/harness-components/agentic-loop/#12-from-tool-calls-to-the-next-request' | relative_url }})).

## References

- [Claude API: How tool use works](https://platform.claude.com/docs/en/agents-and-tools/tool-use/how-tool-use-works)

{% include lesson-navigation.html previous_url="/lessons/harness-components/planning-and-execution/" previous_title="Planning and Execution" next_url="/lessons/harness-components/guardrails/" next_title="Guardrails" %}
