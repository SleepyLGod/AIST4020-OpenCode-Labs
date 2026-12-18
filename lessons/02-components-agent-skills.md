---
layout: default
title: "3. Agent Skills"
parent: "Lab 2: Anatomy of OpenCode's Agent Harness"
nav_order: 3
permalink: /lessons/harness-components/agent-skills/
---

# 3. Agent Skills

In [**Section 2.1**]({{ '/lessons/harness-components/context-and-memory/#21-context-management-preparing-each-model-request' | relative_url }}), while preparing each model request (diagram step 2), `SessionContext` calls `skillInstructions.load(permissions)`. Lab 1's `pdf-extraction` Skill alone has a **529-line** `SKILL.md`. Loading every installed Skill in full before knowing which ones are needed would waste context space.

Instead, OpenCode follows the [Agent Skills](https://agentskills.io/home) **progressive disclosure** pattern: it provides a short catalog first and loads full instructions and bundled resources only as needed.

## 3.1 Discovery: Injecting the Skill Catalog

Each installed Skill's `SKILL.md` contains metadata (such as `name` and `description`) along with its full workflow instructions (you can inspect `pdf-extraction`'s `SKILL.md` as in [**Lab 1, Section 2.2**]({{ '/lessons/getting-started/explore/#find-and-install-a-skill' | relative_url }})). Before each model request, [SkillInstructions.load()](https://github.com/anomalyco/opencode/blob/1097e2668b1e08ad63bdf0b1c4860b9bc01e420c/packages/core/src/skill/instructions.ts#L79) checks permissions and builds a compact catalog of available Skills, listing their `id`, `name`, and `description`:

```text
79  load: Effect.fn("SkillInstructions.load")(function* (permissions) {
80    const available = Skill.available(yield* skills.list(), permissions)
81      .flatMap((skill) =>
82        skill.description === undefined || skill.autoinvoke === false
83          ? []
84          : [{ id: skill.id, name: skill.name, description: skill.description }],
85      )
```

Where OpenCode puts this catalog depends on when the Skill was installed:

- **Already installed when a session starts:** OpenCode places the catalog directly in the opening `system` message.
- **Installed mid-session (like `pdf-extraction` in Lab 1):** OpenCode does not rewrite the opening `system` message; instead, it appends a `<system-update>` message (`role: "user"`) at the end of `messages`.

Open [**#8 → Request → Raw request → REQUEST BODY**]({{ '/downloads/lab1-trace-demo.html' | relative_url }}#/session/ses_e3b26034dffevfCDf3plyBVSPC/record/8){:target="_blank" rel="noopener"} and search for `<system-update>` (at the end of `messages`, right before `tools`):

```xml
<system-update>
Skills provide specialized instructions and workflows for specific tasks.
Use the skill tool to load a skill when a task matches its description.
...
<available_skills>
  <skill>
    <id>pdf-extraction</id>
    <name>pdf-extraction</name>
    <description>Extract text, tables, and metadata from PDFs using pdfplumber</description>
  </skill>
</available_skills>
</system-update>
```

## 3.2 Activation: Loading Full Instructions on Demand

The model can request a Skill's full instructions through the `skill` tool or ask OpenCode to `read` its `SKILL.md` file. If you invoke a Skill directly, OpenCode can also add its instructions to the conversation.

The catalog recommends `skill`, but the model requested `read` for `.agents/skills/pdf-extraction/SKILL.md` in [**#8 → Response**]({{ '/downloads/lab1-trace-demo.html' | relative_url }}#/session/ses_e3b26034dffevfCDf3plyBVSPC/record/8){:target="_blank" rel="noopener"}. OpenCode returned all 529 lines as a `role: "tool"` message in [**#9 → Request**]({{ '/downloads/lab1-trace-demo.html' | relative_url }}#/session/ses_e3b26034dffevfCDf3plyBVSPC/record/9){:target="_blank" rel="noopener"}.

After reading `SKILL.md`, if a Skill also includes reference docs or helper scripts, the model reads or runs them only when needed.

## References

- [Agent Skills: Overview and progressive disclosure](https://agentskills.io/home)
- [Claude Code: Extend Claude with skills](https://code.claude.com/docs/en/skills)

{% include lesson-navigation.html previous_url="/lessons/harness-components/context-and-memory/" previous_title="Context and Memory Management" next_url="/lessons/harness-components/planning-and-execution/" next_title="Planning and Execution" %}
