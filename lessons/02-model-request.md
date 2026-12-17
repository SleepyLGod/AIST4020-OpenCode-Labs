---
layout: default
title: "3. Preparing the Model Request"
parent: "Lab 2: Harness Engineering Overview"
nav_order: 3
nav_exclude: true
search_exclude: true
permalink: /lessons/harness-engineering/model-request/
---

# 3. Preparing the Model Request

Open [#14]({{ '/downloads/lab1-trace-demo.html' | relative_url }}#/session/ses_e3b26034dffevfCDf3plyBVSPC/record/14){:target="_blank" rel="noopener"} **→ Request → Raw request → REQUEST BODY**. The context mentioned in [diagram step 2]({{ '/lessons/harness-engineering/overview/#harness-flow' | relative_url }}) appears in two fields of this request body:

- **`messages`**: instructions, previous messages, and the new user prompt.
- **`tools`**: Tool definitions.

## 3.1 Instructions

**Instructions** tell the model how to work. Here, they include OpenCode's built-in guidance and the project rules we wrote in `AGENTS.md`.

These appear in the `content` of the first message, with `role: "system"`, alongside information about the model and working environment:

[![#14 Raw request: system role and the beginning of its content]({{ '/assets/lab-02/14-system-message.png' | relative_url }})]({{ '/assets/lab-02/14-system-message.png' | relative_url }}){:target="_blank" rel="noopener"}

The opening comes from a template in [`packages/core/src/session/runner/prompt/system.txt`](https://github.com/anomalyco/opencode/blob/1097e2668b1e08ad63bdf0b1c4860b9bc01e420c/packages/core/src/session/runner/prompt/system.txt#L1):

{% raw %}
```text
You are an AI agent running in OpenCode, a coding agent harness. Help the user accomplish their goals using the tools you have available.

# Harness
- Responses are rendered as GitHub-flavored Markdown.
...
${OPENCODE_TOOL_GUIDANCE}
...
```
{% endraw %}

When building the system prompt, [SessionSystemPrompt](https://github.com/anomalyco/opencode/blob/1097e2668b1e08ad63bdf0b1c4860b9bc01e420c/packages/core/src/session/system-prompt.ts#L3) replaces the placeholder `${OPENCODE_TOOL_GUIDANCE}` with predefined guidance for the tools available in this session. In this lab, those tools include `write`, so the replacement includes:

{% raw %}
```text
- Use the write tool to create files or completely replace their content. Prefer using the edit tool for targeted changes.
...
```
{% endraw %}

**AGENTS.md.** Below the built-in instructions, the same system message contains the project rules we wrote in `AGENTS.md` in Lab 1:

[![#14 Raw request: AGENTS.md source path and contents outlined in red]({{ '/assets/lab-02/14-agents-request-precise.png' | relative_url }})]({{ '/assets/lab-02/14-agents-request-precise.png' | relative_url }}){:target="_blank" rel="noopener"}

You can put instructions for all your projects in a user-level `AGENTS.md`; on macOS, its default location is `~/.config/opencode/AGENTS.md`. You can also keep project-specific instructions in the project's `AGENTS.md`, as we did in Lab 1.

[ConfigInstructionPlugin](https://github.com/anomalyco/opencode/blob/1097e2668b1e08ad63bdf0b1c4860b9bc01e420c/packages/core/src/config/plugin/instruction.ts#L78) loads the user-level file and applicable `AGENTS.md` files found by searching upward from the current working directory. OpenCode [includes their contents](https://github.com/anomalyco/opencode/blob/1097e2668b1e08ad63bdf0b1c4860b9bc01e420c/packages/core/src/instruction-discovery.ts#L81) in the system message.

You can add user-level instructions or edit your project's `AGENTS.md`, then inspect a new request in your trace to see how OpenCode combines them.

<details markdown="1">
<summary>Model and Environment Information</summary>

OpenCode also adds these details to the system message:

- `# Your Model`: the model and provider, added by [`identity.ts`](https://github.com/anomalyco/opencode/blob/1097e2668b1e08ad63bdf0b1c4860b9bc01e420c/packages/core/src/plugin/identity.ts#L10).

- `Today's date: Tue Nov 10 2026` and `<env>`: the date and working environment, supplied by [`builtins.ts`](https://github.com/anomalyco/opencode/blob/1097e2668b1e08ad63bdf0b1c4860b9bc01e420c/packages/core/src/instructions/builtins.ts#L24).

</details>

## 3.2 Previous Messages

The **previous messages** follow the system message in the request body. Here is an excerpt:

[![#14 Raw request: previous user prompt, assistant response and tool result]({{ '/assets/lab-02/14-previous-messages.png' | relative_url }})]({{ '/assets/lab-02/14-previous-messages.png' | relative_url }}){:target="_blank" rel="noopener"}

This message history includes three roles:

- **`user`:** Our earlier prompts, such as the request to install the PDF Extraction Skill shown above.

- **`assistant`:** Previous model responses. Here, the model says it will check the environment and requests tool calls.

- **`tool`:** Results from tools run by OpenCode. Here, the first result reports the installed tools and their versions.

Near the end of `messages`, immediately after the model's plan, we see a `user` message we did not type: "You are NO LONGER in Plan mode. ..."

[![#14 Raw request: the Plan/Build reminder outlined in red]({{ '/assets/lab-02/05-reminder-highlighted.png' | relative_url }})]({{ '/assets/lab-02/05-reminder-highlighted.png' | relative_url }}){:target="_blank" rel="noopener"}

This is a **Plan/Build reminder**. When we switch from Plan to Build, [PlanPlugin](https://github.com/anomalyco/opencode/blob/1097e2668b1e08ad63bdf0b1c4860b9bc01e420c/packages/core/src/plugin/plan.ts#L75) adds it to tell the model that the earlier Plan restrictions no longer apply. OpenCode [includes the reminder as a `user` message](https://github.com/anomalyco/opencode/blob/1097e2668b1e08ad63bdf0b1c4860b9bc01e420c/packages/core/src/session/runner/to-llm-message.ts#L274) in the request.

## 3.3 New User Prompt

Where does the new user prompt asking OpenCode to implement the plan appear in #14?

[![CLI: switching to Build and sending the implementation prompt]({{ '/assets/lab-02/06.png' | relative_url }})]({{ '/assets/lab-02/06.png' | relative_url }}){:target="_blank" rel="noopener"}

It appears as the last `user` message in the request body's `messages`, immediately after the reminder:

[![Lab 2 - #14 Raw request - current]({{ '/assets/lab-02/07.png' | relative_url }})]({{ '/assets/lab-02/07.png' | relative_url }}){:target="_blank" rel="noopener"}

## 3.4 Tool Definitions

The tool definitions in diagram step 2 appear in the request body's `tools` array. For example, the `write` tool definition appears here:

[![Lab 2 - #14 Raw request - tools]({{ '/assets/lab-02/08.png' | relative_url }})]({{ '/assets/lab-02/08.png' | relative_url }}){:target="_blank" rel="noopener"}

The `description` explains what `write` does. The `parameters` field specifies what the model must provide when requesting `write`: a file path (`path`) and the text to write (`content`). Both must be strings. Neither can be omitted because both are listed in `required`. These requirements form the tool's **input schema**.

The tool's name, description, and input requirements are all declared in [write.ts](https://github.com/anomalyco/opencode/blob/1097e2668b1e08ad63bdf0b1c4860b9bc01e420c/packages/core/src/tool/plugin/write.ts#L20). OpenCode [converts them into a tool definition](https://github.com/anomalyco/opencode/blob/1097e2668b1e08ad63bdf0b1c4860b9bc01e420c/packages/core/src/tool/runtime.ts#L21) for the request. The model uses this definition to request a file write; OpenCode runs the write implementation after receiving the call.

## 3.5 Building and Sending the Request

When we submit the new user prompt in Section 3.3, OpenCode automatically prepares and sends request #14. [SessionContext](https://github.com/anomalyco/opencode/blob/1097e2668b1e08ad63bdf0b1c4860b9bc01e420c/packages/core/src/session/context.ts#L169) loads the previous messages and this new user prompt, and [SessionModelRequest](https://github.com/anomalyco/opencode/blob/1097e2668b1e08ad63bdf0b1c4860b9bc01e420c/packages/core/src/session/model-request.ts#L277) combines them with the instructions and tool definitions introduced above.

[SessionStep](https://github.com/anomalyco/opencode/blob/1097e2668b1e08ad63bdf0b1c4860b9bc01e420c/packages/core/src/session/runner/step.ts#L99) sends this input to the model through [OpenAIChat](https://github.com/anomalyco/opencode/blob/1097e2668b1e08ad63bdf0b1c4860b9bc01e420c/packages/ai/src/protocols/openai-chat.ts#L796), which converts it to the API request format shown in the trace.

Next, we inspect what the model returns in [#14]({{ '/downloads/lab1-trace-demo.html' | relative_url }}#/session/ses_e3b26034dffevfCDf3plyBVSPC/record/14){:target="_blank" rel="noopener"} **→ Response**.

{% include lesson-navigation.html previous_url="/lessons/harness-engineering/overview/" previous_title="The Agent Harness: An Overview" next_url="/lessons/harness-engineering/tool-execution/" next_title="Executing the Model's Tool Calls" %}
