---
layout: default
title: "5. When OpenCode Continues or Stops"
parent: "Lab 2: Harness Engineering Overview"
nav_order: 5
nav_exclude: true
search_exclude: true
permalink: /lessons/harness-engineering/feedback/
---

# 5. When OpenCode Continues or Stops

After writing both files, OpenCode sends their results in [**#15 Request**]({{ '/downloads/lab1-trace-demo.html' | relative_url }}#/session/ses_e3b26034dffevfCDf3plyBVSPC/record/15){:target="_blank" rel="noopener"} without waiting for another user prompt. The loop stops after #20. How does OpenCode prepare the next request, and decide whether to continue?

First, look at OpenCode's next request: [**#15 → Request → Raw request → REQUEST BODY**]({{ '/downloads/lab1-trace-demo.html' | relative_url }}#/session/ses_e3b26034dffevfCDf3plyBVSPC/record/15){:target="_blank" rel="noopener"}. In [#14]({{ '/downloads/lab1-trace-demo.html' | relative_url }}#/session/ses_e3b26034dffevfCDf3plyBVSPC/record/14){:target="_blank" rel="noopener"}, `messages` ended with your new user prompt. In #15, three entries follow those previous messages:

<div markdown="0">
  <a href="{{ '/assets/lab-02/15-request-numbered.html' | relative_url }}" target="_blank" rel="noopener" aria-label="Enlarge #15 request with numbered messages">
    {% include trace15-numbered.html %}
  </a>
</div>

- **Assistant message (1).** OpenCode includes the model's response from #14 as an `assistant` message. Its `tool_calls` array field contains the two `write` calls: `chunk_pdfs.py` (**A**) and `test_chunk_pdfs.py` (**B**).
- **[Tool results]({{ '/lessons/harness-engineering/overview/#harness-flow' | relative_url }}) (2 and 3).** Each `tool` message contains a write result in `content`, such as "`Created file successfully: chunk_pdfs.py`" mentioned in [Section 4]({{ '/lessons/harness-engineering/tool-execution/#42-permission-before-execution' | relative_url }}). Its `tool_call_id` matches the corresponding call's `id`, as marked by **A** and **B**.

<span id="51-add-tool-results-to-the-next-request"></span>
<span id="51-save-results-and-build-messages"></span>

## 5.1 Keeping Calls and Results

After each write, OpenCode's [SessionMessageUpdater](https://github.com/anomalyco/opencode/blob/1097e2668b1e08ad63bdf0b1c4860b9bc01e420c/packages/core/src/session/message-updater.ts#L345) records the result alongside the original tool call in the session's message history. Keeping the calls and results is part of **memory**; including them in the next model request connects that memory to **context management**, both introduced in [Section 2]({{ '/lessons/harness-engineering/overview/' | relative_url }}).

When preparing #15, OpenCode reads the saved message history through [SessionStore](https://github.com/anomalyco/opencode/blob/1097e2668b1e08ad63bdf0b1c4860b9bc01e420c/packages/core/src/session/store.ts#L188) and [converts the calls and results into request messages](https://github.com/anomalyco/opencode/blob/1097e2668b1e08ad63bdf0b1c4860b9bc01e420c/packages/core/src/session/runner/to-llm-message.ts#L119). Each result keeps its original call ID as [`tool_call_id`](https://github.com/anomalyco/opencode/blob/1097e2668b1e08ad63bdf0b1c4860b9bc01e420c/packages/ai/src/protocols/openai-chat.ts#L451), so the model can match it to the corresponding call, as shown by A and B above.

<span id="52-start-the-next-model-turn"></span>

## 5.2 Continuing Without a New Prompt

OpenCode not only runs the model's requested tools and saves their results; it also sends those results back to the model automatically so the task can continue without another user prompt.

[SessionRunnerLLM](https://github.com/anomalyco/opencode/blob/1097e2668b1e08ad63bdf0b1c4860b9bc01e420c/packages/core/src/session/runner/llm.ts#L185) continues the **agentic loop** when the current turn includes [tool calls handled by OpenCode](https://github.com/anomalyco/opencode/blob/1097e2668b1e08ad63bdf0b1c4860b9bc01e420c/packages/core/src/session/runner/publish-llm-event.ts#L649). After [#14's response and both writes finish](https://github.com/anomalyco/opencode/blob/1097e2668b1e08ad63bdf0b1c4860b9bc01e420c/packages/core/src/session/runner/step.ts#L136), it repeats the request preparation from [Section 3]({{ '/lessons/harness-engineering/model-request/#35-building-and-sending-the-request' | relative_url }}) with the updated message history. [SessionStep](https://github.com/anomalyco/opencode/blob/1097e2668b1e08ad63bdf0b1c4860b9bc01e420c/packages/core/src/session/runner/step.ts#L99) then sends request #15, following the [return arrow in the diagram]({{ '/lessons/harness-engineering/overview/#harness-flow' | relative_url }}).

## 5.3 The Loop Continues

The agentic loop continues as the model requests further tool calls. For example, in [#15]({{ '/downloads/lab1-trace-demo.html' | relative_url }}#/session/ses_e3b26034dffevfCDf3plyBVSPC/record/15){:target="_blank" rel="noopener"} **→ Response → Raw response**, it asks OpenCode to run the tests with the `shell` tool:

[![#15 Raw response: shell call and test command]({{ '/assets/lab-02/15.png' | relative_url }})]({{ '/assets/lab-02/15.png' | relative_url }}){:target="_blank" rel="noopener"}

The command reports that `pytest` is missing. OpenCode includes that result in #16 Request, and the model asks it to install `pytest` and retry. The retry reports `2 failed, 5 passed`, so in #17 the model asks for fixes. In #18 it asks OpenCode to rerun the tests and process the PDFs.

## 5.4 Why OpenCode Stops After #20
{: #why-opencode-stops-after-20}

In [#19]({{ '/downloads/lab1-trace-demo.html' | relative_url }}#/session/ses_e3b26034dffevfCDf3plyBVSPC/record/19){:target="_blank" rel="noopener"} **→ Response**, the model requests the `shell` tool to check the output. OpenCode runs the check and sends its result in [#20]({{ '/downloads/lab1-trace-demo.html' | relative_url }}#/session/ses_e3b26034dffevfCDf3plyBVSPC/record/20){:target="_blank" rel="noopener"} **→ Request**. The model returns a report, which OpenCode displays in the terminal. Why is there no #21?

[![Terminal: the report's final “Files created” line]({{ '/assets/lab-02/19.png' | relative_url }})]({{ '/assets/lab-02/19.png' | relative_url }}){:target="_blank" rel="noopener"}

Here is the end of [#20]({{ '/downloads/lab1-trace-demo.html' | relative_url }}#/session/ses_e3b26034dffevfCDf3plyBVSPC/record/20){:target="_blank" rel="noopener"} **→ Response → Raw response**:

[![#20 Raw response: report text highlighted, with finish_reason stop marked separately]({{ '/assets/lab-02/18-highlighted.png' | relative_url }})]({{ '/assets/lab-02/18-highlighted.png' | relative_url }}){:target="_blank" rel="noopener"}

Unlike #14's two `write` calls, #20 returns a report, with no tool calls in its full response. The highlighted `delta.content` values make up the "Files created" line shown in the terminal above. The final highlighted field is `finish_reason: "stop"`, rather than `"tool_calls"` as in [#14]({{ '/downloads/lab1-trace-demo.html' | relative_url }}#/session/ses_e3b26034dffevfCDf3plyBVSPC/record/14){:target="_blank" rel="noopener"}.

With no new tool results to send back and no pending user input in this run, [SessionRunnerLLM](https://github.com/anomalyco/opencode/blob/1097e2668b1e08ad63bdf0b1c4860b9bc01e420c/packages/core/src/session/runner/llm.ts#L159) ends the loop and waits for your next prompt instead of sending #21 ([diagram step 5B]({{ '/lessons/harness-engineering/overview/#harness-flow' | relative_url }})).
{: #loop-exit-check}

## References

- [OpenCode 2.2.0 session runner](https://github.com/anomalyco/opencode/blob/1097e2668b1e08ad63bdf0b1c4860b9bc01e420c/packages/core/src/session/runner/llm.ts)

- [Model request construction](https://github.com/anomalyco/opencode/blob/1097e2668b1e08ad63bdf0b1c4860b9bc01e420c/packages/core/src/session/model-request.ts)

- [Built-in system instructions](https://github.com/anomalyco/opencode/blob/1097e2668b1e08ad63bdf0b1c4860b9bc01e420c/packages/core/src/session/system-prompt.ts#L17)

- [Plan mode implementation](https://github.com/anomalyco/opencode/blob/1097e2668b1e08ad63bdf0b1c4860b9bc01e420c/packages/core/src/plugin/plan.ts)

- [Tool-call execution](https://github.com/anomalyco/opencode/blob/1097e2668b1e08ad63bdf0b1c4860b9bc01e420c/packages/core/src/session/runner/step.ts)

- [Tool lookup and dispatch](https://github.com/anomalyco/opencode/blob/1097e2668b1e08ad63bdf0b1c4860b9bc01e420c/packages/core/src/tool.ts#L313)

- [Argument validation and tool execution](https://github.com/anomalyco/opencode/blob/1097e2668b1e08ad63bdf0b1c4860b9bc01e420c/packages/core/src/tool/runtime.ts#L29)

- [Write tool implementation](https://github.com/anomalyco/opencode/blob/1097e2668b1e08ad63bdf0b1c4860b9bc01e420c/packages/core/src/tool/plugin/write.ts)

- [Tool results in model messages](https://github.com/anomalyco/opencode/blob/1097e2668b1e08ad63bdf0b1c4860b9bc01e420c/packages/core/src/session/runner/to-llm-message.ts)

- [Tool activity and continuation](https://github.com/anomalyco/opencode/blob/1097e2668b1e08ad63bdf0b1c4860b9bc01e420c/packages/core/src/session/runner/publish-llm-event.ts#L649)

{% include lesson-navigation.html previous_url="/lessons/harness-engineering/tool-execution/" previous_title="Executing the Model's Tool Calls" %}
