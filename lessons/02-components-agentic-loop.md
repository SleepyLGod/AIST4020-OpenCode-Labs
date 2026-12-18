---
layout: default
title: "1. The Agentic Loop"
parent: "Lab 2: Anatomy of OpenCode's Agent Harness"
nav_order: 1
permalink: /lessons/harness-components/agentic-loop/
---

# 1. The Agentic Loop

In the [**Demo Trace from Lab 1**]({{ '/lessons/getting-started/trace/' | relative_url }}), excluding the title-generation call ([#1]({{ '/downloads/lab1-trace-demo.html' | relative_url }}#/session/ses_e3b26034dffevfCDf3plyBVSPC/record/1){:target="_blank" rel="noopener"}), our three user task prompts led to 19 model calls:

- Install the PDF Skill and prepare the environment ([#2–#12]({{ '/downloads/lab1-trace-demo.html' | relative_url }}#/session/ses_e3b26034dffevfCDf3plyBVSPC/record/2){:target="_blank" rel="noopener"}): 11 model calls.
- Propose a plan ([#13]({{ '/downloads/lab1-trace-demo.html' | relative_url }}#/session/ses_e3b26034dffevfCDf3plyBVSPC/record/13){:target="_blank" rel="noopener"}): 1 model call, with no tool calls.
- Implement the plan, run tests, and report the results ([#14–#20]({{ '/downloads/lab1-trace-demo.html' | relative_url }}#/session/ses_e3b26034dffevfCDf3plyBVSPC/record/14){:target="_blank" rel="noopener"}): 7 model calls.

How did OpenCode turn one user prompt into 7 (or 11) model calls in a row without us prompting again at each step—while the planning prompt took just one?

OpenCode drives each task with an **[agentic loop](https://code.claude.com/docs/en/how-claude-code-works#the-agentic-loop)**, combining a model that reasons with tools that act. Each time, the model decides what to do next; when it requests tools, OpenCode executes the allowed tools and sends their results back in the next model request. Repeating this cycle lets OpenCode gather context, take action, and verify results—adapting to the task instead of running a fixed number of calls.

Below, we follow the final task (#14–#20) alongside OpenCode's source code to see how the loop continues and when OpenCode stops and returns control to you.

## 1.1 How OpenCode Runs the Loop

The diagram below shows how OpenCode coordinates this loop:

<div markdown="0">
  <a id="agentic-loop-flow" class="harness-diagram-link" href="{{ '/assets/lab-02-components/agentic-loop.html' | relative_url }}" target="_blank" rel="noopener" aria-label="Enlarge the agentic loop diagram">
    <iframe class="harness-diagram" src="{{ '/assets/lab-02-components/agentic-loop.html' | relative_url }}" title="OpenCode's agentic loop: model calls, tool results, and returning control" tabindex="-1"></iframe>
  </a>
</div>

Notice the return arrow: after the tools finish, control goes back to **Prepare model input**, not to the user. We will examine what goes into each request in [**Section 2: Context and Memory Management**]({{ '/lessons/harness-components/context-and-memory/' | relative_url }}).

[SessionRunnerLLM](https://github.com/anomalyco/opencode/blob/1097e2668b1e08ad63bdf0b1c4860b9bc01e420c/packages/core/src/session/runner/llm.ts#L186) coordinates this loop. One **iteration** prepares a model request, calls the model, and handles its response, including any requested tools.

The excerpts keep the original line numbers, with `...` marking omitted code.

```text
186  while (true) {
187    const next = yield* advanceToStep()
188    if (next._tag !== "Ready") return next
189    continuing = yield* runStep(next.context, step)
       ...
193  }
```

*In these TypeScript excerpts, you can read `yield*` like `await`.*
{: .fs-3 }

`advanceToStep()` checks whether another iteration is needed. If it returns `Ready`, OpenCode runs one iteration through `runStep()`. The result, stored in `continuing`, tells OpenCode whether another model call is needed. If `advanceToStep()` does not return `Ready`, line 188 exits the loop.

## 1.2 From Tool Calls to the Next Request

After switching to Build, we sent this prompt in #14:

```text
Yes, implement the plan, run the tool and tests, and briefly report the results and where the output is saved.
```

In [#14 → Response → Raw response]({{ '/downloads/lab1-trace-demo.html' | relative_url }}#/session/ses_e3b26034dffevfCDf3plyBVSPC/record/14){:target="_blank" rel="noopener"}, the model does not write the files itself—it returns two `write` tool calls (`chunk_pdfs.py` and `test_chunk_pdfs.py`) and ends with `finish_reason: "tool_calls"`:

[![#14 Raw response: two write tool calls outlined, followed by finish_reason tool_calls]({{ '/assets/lab-02/response14-full-annotated.png' | relative_url }})]({{ '/assets/lab-02/response14-full-annotated.png' | relative_url }}){:target="_blank" rel="noopener"}

OpenCode then runs the requested tools—writing both files after approval and collecting their results—before sending the next model request.

Open [**#15 → Request → Raw request → REQUEST BODY**]({{ '/downloads/lab1-trace-demo.html' | relative_url }}#/session/ses_e3b26034dffevfCDf3plyBVSPC/record/15){:target="_blank" rel="noopener"}:

<div markdown="0">
  <a href="{{ '/assets/lab-02/15-request-numbered.html' | relative_url }}" target="_blank" rel="noopener" aria-label="Enlarge #15 request with numbered messages">
    {% include trace15-numbered.html %}
  </a>
</div>

- **Assistant message (1):** the model's two `write` calls from #14, for `chunk_pdfs.py` (**A**) and `test_chunk_pdfs.py` (**B**).
- **Tool results (2 and 3):** the write results, including "`Created file successfully: chunk_pdfs.py`". The matching IDs marked **A** and **B** connect each result to its call.

This follows the diagram's return arrow: the results from **5A** become part of the next model input in **step 2**. Both writes belong to #14's iteration; #15 starts the next one automatically.

Each iteration runs inside [runStep()](https://github.com/anomalyco/opencode/blob/1097e2668b1e08ad63bdf0b1c4860b9bc01e420c/packages/core/src/session/runner/llm.ts#L233), which connects the loop to the rest of the harness:

```text
233  const prepared = yield* context.request
234    .primary({
         ...
247    })
       ...
259  const outcome = yield* steps.attempt({
       ...
265    prepared: {
266      ...prepared,
         ...
269    },
       ...
287  })
288  const completed = yield* SessionStep.Outcome.$match(outcome, {
       ...
295      return outcome.needsContinuation
       ...
350  })
351  if (completed !== undefined) return completed
```

- **Prepare model input (lines 233–247):** `context.request.primary()` uses [SessionModelRequest](https://github.com/anomalyco/opencode/blob/1097e2668b1e08ad63bdf0b1c4860b9bc01e420c/packages/core/src/session/model-request.ts#L277) to assemble the request (**step 2**, covered in [**Section 2: Context and Memory Management**]({{ '/lessons/harness-components/context-and-memory/' | relative_url }})).
- **Call the model and run tools (lines 259–287):** `steps.attempt()` hands that input to [SessionStep](https://github.com/anomalyco/opencode/blob/1097e2668b1e08ad63bdf0b1c4860b9bc01e420c/packages/core/src/session/runner/step.ts#L107) to stream the response and execute requested tools (**steps 3–5A** in #14, covered in [**Section 5: Tool Use**]({{ '/lessons/harness-components/tool-use/' | relative_url }}) and [**Section 6: Guardrails**]({{ '/lessons/harness-components/guardrails/' | relative_url }})).
- **Decide whether to continue (lines 288–351):** `runStep()` returns `outcome.needsContinuation` from the [continuation check](https://github.com/anomalyco/opencode/blob/1097e2668b1e08ad63bdf0b1c4860b9bc01e420c/packages/core/src/session/runner/publish-llm-event.ts#L649). For #14's two writes, it returns `true`, so the outer loop continues with #15.

The loop keeps running as each new result comes back. After receiving the write results in #15, the model [asks OpenCode to run the tests]({{ '/downloads/lab1-trace-demo.html' | relative_url }}#/session/ses_e3b26034dffevfCDf3plyBVSPC/record/15){:target="_blank" rel="noopener"} with the `shell` tool. The command reports that `pytest` is missing. OpenCode includes that result in [#16 Request]({{ '/downloads/lab1-trace-demo.html' | relative_url }}#/session/ses_e3b26034dffevfCDf3plyBVSPC/record/16){:target="_blank" rel="noopener"}, and the model asks it to install `pytest` and retry. The retry reports `2 failed, 5 passed`, so in [#17]({{ '/downloads/lab1-trace-demo.html' | relative_url }}#/session/ses_e3b26034dffevfCDf3plyBVSPC/record/17){:target="_blank" rel="noopener"} the model asks for fixes. Failed checks become feedback through the same loop.

## 1.3 Returning Control to You

After further tests and output checks, [#20]({{ '/downloads/lab1-trace-demo.html' | relative_url }}#/session/ses_e3b26034dffevfCDf3plyBVSPC/record/20){:target="_blank" rel="noopener"} returns a report, which OpenCode displays in the terminal. Why is there no #21?

[![Terminal: the report's final Files created line]({{ '/assets/lab-02/19.png' | relative_url }})]({{ '/assets/lab-02/19.png' | relative_url }}){:target="_blank" rel="noopener"}

Here is the end of **#20 → Response → Raw response**:

[![#20 Raw response: report text highlighted, with finish_reason stop marked separately]({{ '/assets/lab-02/18-highlighted.png' | relative_url }})]({{ '/assets/lab-02/18-highlighted.png' | relative_url }}){:target="_blank" rel="noopener"}

The highlighted `delta.content` chunks make up the "Files created" line shown above. Unlike #14, the full #20 response contains no tool calls, so the final highlighted field is `finish_reason: "stop"` rather than `"tool_calls"`. Even so, `finish_reason` only describes how the model's response ended; OpenCode still decides whether to start another iteration.

With no tool calls to handle in #20, `runStep()` returns `false`. There is no pending user input (such as a message sent while OpenCode was running) or other reason to continue, so [advanceToStep()](https://github.com/anomalyco/opencode/blob/1097e2668b1e08ad63bdf0b1c4860b9bc01e420c/packages/core/src/session/runner/llm.ts#L159) returns `Complete`. Line 188 then exits the loop (**diagram step 5B**). OpenCode keeps the session open and waits for your next prompt instead of sending #21.

This also explains why #13 took just one model call: the model returned a plan without requesting any tools.

## References

- [Claude Code: The agentic loop](https://code.claude.com/docs/en/how-claude-code-works#the-agentic-loop)
- [Anthropic: Building effective agents](https://www.anthropic.com/research/building-effective-agents)

{% include lesson-navigation.html previous_url="/lessons/harness-components/" previous_title="Anatomy of OpenCode's Agent Harness" next_url="/lessons/harness-components/context-and-memory/" next_title="Context and Memory Management" %}
