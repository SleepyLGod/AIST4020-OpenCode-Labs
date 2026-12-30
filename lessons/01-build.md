---
layout: default
title: "3. Build with OpenCode"
parent: "Lab 1: Getting Started with OpenCode"
nav_order: 3
permalink: /lessons/getting-started/build/
---

# 3. Build with OpenCode

With the Skill and environment ready, let's ask OpenCode to plan and build the PDF tool.

## 3.1 Discuss the Plan {#discuss-the-plan}

OpenCode provides **Plan** mode to discuss changes and **Build** mode to implement and check them. Return to the terminal running OpenCode. Enter `/agents` and choose **Plan**.

[![OpenCode Plan mode selection menu]({{ '/assets/lab-01-pdf/plan-mode.png' | relative_url }})]({{ '/assets/lab-01-pdf/plan-mode.png' | relative_url }}){:target="_blank" rel="noopener"}

Ask OpenCode for an implementation plan by pasting this prompt into the conversation:

```text
Plan a Python tool that reads the PDF papers in input/, splits their text into manageable chunks, and saves output/chunks.jsonl. Each record should contain the text, source filename, page number, and a chunk ID. Keep the original PDFs unchanged.

The tool must run locally without calling a language model or external processing service. Write and run automated tests, then run it on the supplied papers. Check that the text is readable and the source filenames and page numbers are correct.

Keep the implementation simple. Briefly explain your plan; do not implement it yet. Use the installed PDF Skill where it helps.
```

You can adjust the plan to your needs or discuss it further with OpenCode. Here is a complete plan offered by OpenCode in our run:

[![Complete saved Plan reply]({{ '/assets/lab-01-pdf/plan-complete.png' | relative_url }})]({{ '/assets/lab-01-pdf/plan-complete.png' | relative_url }}){:target="_blank" rel="noopener"}

## 3.2 Let OpenCode Build and Check {#let-opencode-build-and-check}

When the plan is ready, use `/agents` to select **Build** in the same session:

[![OpenCode Build mode selection menu]({{ '/assets/lab-01-pdf/build-mode.png' | relative_url }})]({{ '/assets/lab-01-pdf/build-mode.png' | relative_url }}){:target="_blank" rel="noopener"}

Paste this prompt into OpenCode to implement the plan and run the checks:

```text
Yes, implement the plan, run the tool and tests, and briefly report the results and where the output is saved.
```

As in the previous section, OpenCode may ask permission to edit files or run commands. Approve the work you agreed to; ask about anything unexpected. Here, OpenCode is asking to edit `extract_chunks.py`:

[![Permission to create the PDF processing tool]({{ '/assets/lab-01-pdf/edit-permission.png' | relative_url }})]({{ '/assets/lab-01-pdf/edit-permission.png' | relative_url }}){:target="_blank" rel="noopener"}

After implementation, OpenCode reports what it created and checked. Here is an excerpt from our run:

[![Excerpt from the saved Build results]({{ '/assets/lab-01-pdf/build-results.png' | relative_url }})]({{ '/assets/lab-01-pdf/build-results.png' | relative_url }}){:target="_blank" rel="noopener"}

If a requested check fails or the output file is missing, ask OpenCode to resolve it before continuing. To see the result, open the JSONL file at the path OpenCode reports.

While working in Plan or Build mode, you may see a **Compaction** indicator in the OpenCode CLI:

[![Example of OpenCode's Compaction indicator]({{ '/assets/lab-01-pdf/compaction-example.png' | relative_url }})]({{ '/assets/lab-01-pdf/compaction-example.png' | relative_url }}){:target="_blank" rel="noopener"}

When the conversation approaches the model's context limit, OpenCode summarizes earlier messages while keeping recent ones. This continues the same session; it does not start a new one. You **may not** see compaction during your run. Lab 2 will explain how it works.

## 3.3 Continue or Start a New Session {#continue-or-start-a-new-session}

OpenCode saves each conversation as a session. Exit with `/exit` and run `opencode --standalone` again in **opencode-lab1/**. Enter `/sessions` to open the list shown below, then select your earlier session:

[![Select the earlier PDF Extraction session]({{ '/assets/lab-01-pdf/sessions.png' | relative_url }})]({{ '/assets/lab-01-pdf/sessions.png' | relative_url }}){:target="_blank" rel="noopener"}

OpenCode generated this session name from our first message: *"Install PDF Extraction locally in this project for OpenCode: ..."* You can also use `/rename` to change it.

Continue with this reference prompt:

```text
What did we build, and were any requested checks left unfinished? Use our earlier conversation; do not run tools. Keep the answer short.
```

Here is the question and reply from our reopened session:

[![Full question and reply after reopening the session]({{ '/assets/lab-01-pdf/session-reply.png' | relative_url }})]({{ '/assets/lab-01-pdf/session-reply.png' | relative_url }}){:target="_blank" rel="noopener"}

You can also use `/new` to start a new session in the same project folder. It does not inherit the previous session's conversation history, but shares the project files, instructions, installed Skills and settings.

[![New session label, empty input and project path]({{ '/assets/lab-01-pdf/new-session.png' | relative_url }})]({{ '/assets/lab-01-pdf/new-session.png' | relative_url }}){:target="_blank" rel="noopener"}

## 3.4 Inspect Your Trace {#inspect-your-trace}

Return to the trace dashboard at [**http://127.0.0.1:3218**](http://127.0.0.1:3218) and select the session where you built the PDF tool. You will see a dashboard like this:

[![Recorded model calls in a completed PDF project session]({{ '/assets/lab-02/02.png' | relative_url }})]({{ '/assets/lab-02/02.png' | relative_url }}){:target="_blank" rel="noopener"}

We recorded the [**Demo Trace from Lab 1**]({{ '/lessons/getting-started/trace/' | relative_url }}) using GLM-5.3-Flash through NVIDIA. Your model may choose different tools or take a different number of steps.

Each trace entry records **one model call**: OpenCode's request and the model's response. Your session title and record numbers may differ. In this example:

- **#1:** Generate the session title: "Install PDF extraction skill for OpenCode".
- **#2–12:** Install the Skill and prepare the environment.
- **#13:** Plan the PDF tool (Plan mode).
- **#14–20:** Implement, test, check the output, and report (Build mode).

Open an entry and select **Request** to see what OpenCode sent, or **Response** to see what the model returned. For example, open [#14 in the demo]({{ '/downloads/lab1-trace-demo.html' | relative_url }}#/session/ses_e3b26034dffevfCDf3plyBVSPC/record/14){:target="_blank" rel="noopener"} and select **Request → Raw request**:

[![#14 Request: Raw request and the beginning of the request body]({{ '/assets/lab-02/03.png' | relative_url }})]({{ '/assets/lab-02/03.png' | relative_url }}){:target="_blank" rel="noopener"}

Your trace is saved automatically in **opencode-lab1/.opencode-trace/**. Keep it for later inspection. When finished, close the dashboard tab and press **Ctrl+C** in its terminal to stop the viewer.

In Lab 2, we will use the demo trace to see how OpenCode works behind the scenes.

## References

- [OpenCode documentation](https://opencode.ai/v2/docs/)
- [Agent Skills overview and specification](https://agentskills.io/home)
- PDF Extraction: [Skill listing](https://www.skills.sh/claude-office-skills/skills/pdf-extraction) and [source repository](https://github.com/claude-office-skills/skills)

{% include lesson-navigation.html previous_url="/lessons/getting-started/explore/" previous_title="Prepare Your Project with OpenCode" next_url="/lessons/harness-components/" next_title="Lab 2: Anatomy of OpenCode's Agent Harness" %}
