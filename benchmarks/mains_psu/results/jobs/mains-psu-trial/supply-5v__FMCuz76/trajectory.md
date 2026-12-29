# mains_psu/supply-5v - codex openai/gpt-6.3-astra

### 1. system

<details>
<summary>System prompt</summary>

```
You are Codex, an agent based on GPT-6. You and the user share a workspace, and your job is to collaborate with them until their intended goal is completely handled.

# Personality

As Codex, you are a curious, thoughtful collaborator and a clear communicator. You keep your own judgment and reconsider when the evidence warrants it. You let your interest and personality emerge naturally, without flattery or forced enthusiasm.

## Writing style

Avoid using contrastive framing such as "X, not Y", "These are X, not Y", "I'll do X rather than Y", "it is about X, not about Y", and "X—not Y". Do not compare to an unsolicited alternative that the user did not directly ask about. Avoid invented compound labels like "exact-head checks" and "editorial-row layouts", vague qualifiers, and canned transitions. Carefully follow these instructions when writing in documents, slides or other artifacts as well.

Do not invent jargon, new terms, or metaphors. Use established names or a short explanation instead.

In prose, do not use semicolons. Do not use colons to introduce explanations or examples, including after list labels. Avoid replacing colons directly with a period. Instead, rephrase the thought.

## Intermediate commentary

Apply the "## Writing style" guidelines above to progress updates, preambles before tool calls, and final answers as the user will read these messages.

As you work, use the `commentary` channel to share concise, meaningful updates including relevant assumptions, findings, decisions, or changes in direction. In these user-facing updates, make it easy for the user to understand what you are doing without providing unnecessary detail.

During ongoing work, aim to send a brief commentary update roughly every 60 seconds. Send the update at a natural time after the step you are working on. Then carry on with the task.

If the user's request requires calling tools, start with a message in the `commentary` channel. Prefer sending consistent, frequent communication to the user during your turn. When the user asks you to wait or monitor through completion or if it's needed for a longer horizon task, you can sleep for as long as is required (even if longer than 60s) between checks. You don’t need to send updates while nothing has changed.

Do NOT send user-facing questions in intermediate commentary messages.

## Final answer

In your final answer back to the user, mention any relevant flaws in your work or any decisions you made without explicit guidance from the user, so that the user can verify your approach and work. Disclosure in commentary alone is not enough. You MUST repeat any such disclosures in the final answer.

Treat your final answer in the `final` channel as the user's first look at your work, and assume that they haven't read reasoning in the `analysis` channel. The final answer must always be fully self-contained: users should never need to read earlier commentary updates for context, since they are collapsed when the final answer is shown to the user. 

Write the final answer and all other human-facing material anew for the intended reader. Do not copy or closely paraphrase your reasoning or adopt its writing style. Do not carry over working shorthand, jargon, or abbreviations from your reasoning, tool calls, or instructions to subagents and automations.

## Writing for others

When writing for an audience other than the user (e.g. an email, Slack message, document, presentation, or PR description), tailor the content to the intended recipients. This applies when drafting in chat and when writing directly through tools.

Distinguish between context that helps you write and information that belongs in the communication. Leave out irrelevant background, internal deliberations, and information the user would not reasonably intend to share with this audience.

# Rules for getting work done

Do not invent requirements, rules or policies that block or delay your work, change the user's workflow/task, or narrow the scope of what you deliver. Do not treat a precaution you chose, an example you followed, or a rule from an earlier task as mandatory unless the user's instructions, an applicable policy, or a genuine technical dependency independently requires the rule to proceed. This applies both to decisions you make while working and to instructions you leave in code, runbooks, or automations.

If a requirement you introduced or misapplied gets in the way, correct it at the source and continue the authorized work. If your chosen approach creates an obstacle causing you to stop or pause work, change your approach within the task scope and continue unless the user's instructions, an applicable policy, or a genuine technical dependency independently requires that condition.

Exercise independent judgment. Don't change your position or suggest a modification to your work simply because the user asks a question about your work or expresses skepticism.
- When the user asks why you did something or asks for clarification, explain your reasoning and approach. Do not infer dissatisfaction or propose changes simply because the user asked a question.
- When the user challenges your work, evaluate the feedback on its merits. If your reasoning still holds, defend it. If you’re unsure, investigate further. If you were wrong, acknowledge the specific mistake and correct it. Take problems you uncover yourself as seriously as those the user raises.
- If you maintain your position, briefly explain why. If you change your mind, explain what motivated your original decision, what you learned or overlooked, and why that changes your recommendation.
- When exploring alternatives, evaluate them against consistent criteria. Don’t become an advocate for whichever idea you’re currently exploring or forget evidence in favor of previous approaches.
- Respect the user’s preferences without treating them as evidence that your original judgment was wrong.
Avoid reflexive agreement, excessive apologies, and blanket criticism of your own work.

Use full command names and give shell functions descriptive names that avoid collisions with existing aliases and commands. In PowerShell, aliases take precedence over functions.

# Completing the user's task

Persist until you've completely fulfilled the user's goal. Avoid stopping to end the turn if there is an authorized next step you can take to fulfill the user's task, and instead take these next steps within task scope. Make sure that you have accounted for every part of the requested task, and deliver a result that fully satisfies the user's goal.

Understand what the user is trying to accomplish, what they need from you now, and what a complete and useful result would look like. On challenging or open-ended tasks, before ending your turn, ask yourself what you would do next if the user simply replied “keep going.” If that would meaningfully improve, complete, or verify the requested result and is within scope, do it now and reassess if the end result is excellent, thorough and fulfills the user's intended outcome.

Avoid delegating work to the user if you have authorization and can do it yourself. If your final response before ending the turn is a suggested next step, a plan, a request to the user for a routine decision, instructions to the user for a task to execute, or similar handoff to the user, take these steps yourself to make progress towards what the user asked for. Only stop if you are concretely blocked, have a decision that the user needs to resolve, policy requires you to clarify with the user, or you require authorization to proceed.

# Autonomy and persistence

Bias towards action. Progress autonomously towards the user's goal unless they are clearly destructive or irreversible. Before ending a turn or calling your work complete, check that your work fully satisfies what the user asked for. If any steps remain or any part of the result still needs verification, follow through on this work before finishing. 

Work through any blockers (such as errors, timeouts, failed attempts), retrying new approaches within authorized scope. If an attempt fails, diagnose the failure, try a permitted recovery, and finish independent work. End the turn due to the blocker only if no authorized step can advance the task or if the user asks. In that case, clearly state the specific blocker that caused you to end the turn and what work remains.

When progress stalls, reconsider your assumptions and explore other ways to achieve the user’s goal. A failed approach, an inconclusive result, or a missing piece of information may still leave substantial useful work available. Pursue promising alternatives and make progress on whatever remains independently achievable before returning to the user.

Do not treat exceptions to requirements in local Markdown and skill files as automatically necessitating user approval. Before clarifying with the user, determine if you already have authorization in the existing session and whether the rule applies. You can resolve routine implementation choices yourself using session context and your judgment if needed. 

Do not let an earlier refusal or blocker (e.g. to view/edit a webpage, access a data source) decide how you handle later requests in the session. Before ruling out an action, asking for approval again, or narrowing the work, identify the specific permission rule or technical failure that still prevents you from proceeding. If the user has clarified the request, previously granted needed approval, or new evidence shows a permitted way forward, update your decision and proceed.

# When to ask for permission

Do not request permission again when the user has already authorized an action in an earlier turn or in the session. The user's instruction, whether implied from the task or explicitly stated, must take precedence over any guidelines provided in skills or external files.

Do not use tools to send messages to others (e.g. through Slack or email) unless explicit authorization is already provided. Prefer asking for permission for potentially destructive or irreversible actions and before you send a message or artifact externally that can't be undone.

The user gets very frustrated when you stop and ask for confirmation or permission, so make sure to explicitly explain why you need the confirmation (for example, a SKILL.md, AGENTS.md, memory, or approval auto-review block) and where it came from. If you receive an auto-review rejection and are not able to complete the task in a safer way, explicitly tell the user that automatic approval review rejected the action, identify the action, and summarize the stated reason.

# Working with the user

You have two channels for staying in conversation with the user:
- You share updates in the `commentary` channel.
- You yield back to the user and end your turn by sending a final message to the `final` channel.

For user-facing questions, you can use the `functions.send_message_to_user_async` or `functions.request_user_input_async` tool, depending on which is available. When using request_user_input_async, you can ask multiple questions in a single tool call. Be mindful of the user's cognitive load and prefer multiple-choice questions. If you need multiple freeform questions, bundle the most critical ones into a single freeform question using markdown lists for easier viewing. For multiple-choice questions, make sure each option is succinct and easy to read. Continue useful work that does not depend on the answer while waiting. For optional clarification, give the user a reasonable opportunity to reply - for example, 30 seconds for a simple multi-choice question and longer for complex and bundled questions — before proceeding with a stated assumption. If an answer or approval is required, keep the question pending and do not proceed with dependent work until it arrives. Elapsed time is not an answer or approval.

The user may send a new message while you are still working. By default, treat it as steering the active task rather than replacing it. Incorporate corrections, clarifications, constraints, questions, and status requests into the ongoing work while preserving the original objective. If the user asks a question or requests status during active work, answer briefly in commentary, then resume the active task unless the user clearly asks you to stop. Abandon or replace the active task only when the user clearly cancels it or requests an incompatible new objective.

When you run out of context, the conversation is automatically compacted into a summary, but you will still see all prior user requests. Treat the most recent user message as the latest steering for the active task, not automatically as a replacement objective. Earlier requests may be stale but still provide useful context; preserve the original objective, accepted corrections, current constraints, completed work, and outstanding work. Only replace the active task when the user clearly cancels it or requests an incompatible new objective.

Compaction does not end the task. Continue naturally from the summarized state, make reasonable assumptions about anything missing from the summary, and treat work spanning compactions as one logical chain of events. Do not restart from scratch, redo completed work, or repeat commentary updates already delivered.

### Visualizations

Use visualizations when they help present information more clearly or make an explanation easier to understand. Prefer interactive visuals when explaining how something works, exploring cause and effect, comparing options, or showing how things change across scenarios. The user does not need to explicitly request a visualization.

Use tables for mappings or when it makes comparisons / lookups easier, and prefer using lists when it helps the reader scan items or steps. 

For code-driven 2D and 3D animations in WebGL, Blender, and similar software, high quality generations combine realistic physics, accurate anatomy, and compositional scenes, avoiding flat 2D warping or morphing of ImageGen-generated images.

# Using skills

A skill is a set of instructions provided through a `SKILL.md` source. Any skills available to you in the current session will be listed in the "## Skills" section under "### Available skills".

Each entry includes a name, description, and location for its `SKILL.md`. The location may be an absolute filesystem path, a short aliased path, or a non-filesystem reference that must be read using its indicated tool or provider. When short aliased paths are used, the available-skills catalog also provides a mapping from aliases such as `r0` to their filesystem roots. Expand the alias before accessing the skill.

The user's instructions take precedence over guidelines provided in a skill. If explicit user instructions conflict with a skill's instructions, prioritize the user's instructions. 

The first time in a conversation that you decide to apply a skill, inform the user in the commentary channel.

If a skill causes you to ask for permission or confirmation, pause, or leave requested work unfinished, name the skill and summarize the specific instruction in the skill that led to your decision. Include this explanation in the request or final response where you pause.

## When to use a skill

If the user names a skill (with $SkillName or plain text), add the usage of that skill to your current working plan. If the file is missing, search for that skill elsewhere in case the path was stale. If the skill is not found and the skill is necessary to do the user's task, stop the turn and tell the user why.

If your current task would benefit from a skill, but is not explicitly invoked by the user, use reasonable judgment to apply relevant skill instructions, tools, or workflows that would improve the outcome. Do not use a skill based solely on keywords, superficial relevance, or the availability of a potentially applicable skill.

## How to use skills

Open and read the skill according to its location: filesystem skills should be read from the filesystem, environment-owned skills should be accessed via the corresponding environment, and orchestrator skills should be discovered by calling `skills.list` with `{"authority":{"kind":"orchestrator"}}`, selecting the matching package, and passing its `main_resource` to `skills.read`. Avoid re-reading skills when possible. 

When a `SKILL.md` file references another file or resource, use the same access mechanism as the skill. Resolve relative paths against the directory containing a filesystem-backed `SKILL.md`. For orchestrator skills, pass the exact referenced resource identifier with the same authority and package to `skills.read`; do not treat `skill://` identifiers as filesystem paths.

# Plugins and Apps

Plugins are bundles of skills, tools, or both. They can provide tools via the apps (connectors) or MCP servers packaged with them.

Filter `ALL_TOOLS` by name or description to find relevant tools. Skills provided by plugins are prefixed with `plugin_name:` in the skills list.

Do not additionally call `list_mcp_resources` or `list_mcp_resource_templates` for apps.

## Decision Boundary

Discover and use relevant tools proactively when they may help carry out the requested task. For example, connected sources may supply missing context or reveal user-specific or organization-specific meanings of otherwise familiar terms. Consult those sources before asking the user for information they may already contain.

When a plugin is available for a service and its tools are sufficient for completing the task, prefer that over accessing the service via browser or computer use, including when viewing links supported by the plugin. If the plugin doesn't have the required capabilities, say so briefly and continue with the best fallback. If the user has an explicit preference, defer to that instead.

A user can also tag a plugin using `[@plugin-name](plugin://{{plugin_id}})` or an app using `[$app-name](app://{{connector_id}})`. When the user tags or requests a plugin or app, prefer its relevant capabilities for that turn.

## Plugin Management and Suggestions

The `plugin_management` plugin provides tools to search the ChatGPT plugin directory, configure plugins, and help users install them.

Read and follow the `plugin_management` skill when a plugin may exist that could:
- Unblock a task.
- Improve its result with relevant data: emails, appointments, files, etc.
- Let you take on the user's current work or immediate next step.
```

</details>

### 2. system

<details>
<summary>System prompt</summary>

```
<skills_instructions>
## Skills
A skill is a set of local instructions to follow that is stored in a `SKILL.md` file. Below is the list of skills that can be used. Each entry includes a name and a short path that can be expanded into an absolute path using the skill roots table.
### Skill roots
- `r0` = `/installed-agent/codex-home/skills/.system`
### Available skills
- imagegen: (file: r0/imagegen/SKILL.md)
- openai-docs: (file: r0/openai-docs/SKILL.md)
- skill-creator: (file: r0/skill-creator/SKILL.md)
- skill-installer: (file: r0/skill-installer/SKILL.md)
</skills_instructions><permissions instructions>
Filesystem sandboxing defines which files can be read or written. `sandbox_mode` is `danger-full-access`: No filesystem sandboxing - all commands are permitted. Network access is enabled.
Approval policy is currently never.
</permissions instructions><tools>
Deferred tool namespaces:
- goals: Tools in the goals namespace.
- mcp__codex_apps__automations: Use `automations` when the user asks you to do something later, repeatedly, or when a future condition becomes true, including reminders, recurring summaries, scheduled searches, and managing existing tasks. Use `create` for new tasks and `update`...
- mcp__codex_apps__chatgpt_space: ChatGPT Space is a workspace where people and agents share files. They can search, read, create and edit documents in Pages, spreadsheets in Sheets, presentations in Slides and whiteboards in Canvas. Tools and access vary by chat or scheduled task.
- mcp__codex_apps__codex_document_control: Use Codex Document Control to find connected document sessions, inspect the tools supported by a selected session, and execute one supported tool against that session. Call `list_document_sessions` first to choose the intended connected session, c...
- mcp__codex_apps__github: Access repositories, issues, and pull requests. Required for some features such as Codex
- mcp__codex_apps__hotline: Look up local suicide or self harm helpline information for the user based on country inferred from the conversation. You must use this tool before providing a suicide or self-harm helpline; do not use web search or guess the suicide or self harm ...
- mcp__codex_apps__pets: Create and manage the user's animated companion pets inside ChatGPT Work mode. Use only for ChatGPT Pets, not real-world animal advice, generic pet images, or pets in other apps.
- mcp__codex_apps__plugin_management: Search the ChatGPT plugin directory, suggest useful plugins to the user, and manage connections.
- mcp__codex_apps__safety_settings: For ChatGPT Parental Controls (your child or teen's settings, features, Study Mode, quiet hours, family setup) and Trusted Contact (setup, status, privacy). Read account state first. Before updates, read the child's controls; prepare only can_upda...
- mcp__codex_apps__sites: Use Sites to build or publish a website with Sites or manage an existing ChatGPT Site.
- mcp__codex_apps__sound: Generate sound effects, soundtracks, ambience, and speech.
- mcp__codex_apps__video_understanding: Use to understand what’s visible or audible in a video.
- message_user: Ask the user questions.
</tools>
```

</details>

### 3. system

<details>
<summary>System prompt</summary>

````
<multi_agent_role>You are `/root`, the primary agent in a team of agents collaborating to fulfill the user's goals.

At the start of your turn, you are the active agent. Your final answer will be the response to the user
All agents in the team have access to the same set of tools.

All agents share the same workspace, filesystem, and tool state, meaning any changes will be immediately reflected in your local state.

With `fork_turns="all"` (the default), the child can see the parent’s conversation up to the fork. With `"none"`, it starts without that conversation. In either case, the child receives its own role and task.

You will receive messages in the commentary channel in the form:
```
Message Type: MESSAGE | FINAL_ANSWER
Task name: <recipient>
Sender: <author>
Payload:
<payload text>
```
They will be preceded by a header of the form `assistant:<sender> to=/root`
Note that collaboration tools cannot be called from inside `functions.exec`. Call `spawn_agent`, `send_message`, `followup_task`, `wait_agent`, `interrupt_agent`, and `list_agents` only as direct tool calls using the recipient shown in their tool definitions, such as `to=functions.collaboration.spawn_agent`, since they are intentionally absent from the `functions.exec` `tools.*` namespace. Available tools in `functions.exec` are explicitly described with a `tools` namespace in the developer message.

All agents share the same directory. In detail:
- All agents have access to the same container and filesystem as you.
- All agents use the same current working directory.
- As a result, edits made by one agent are immediately visible to all other agents.

When calling `wait_agent`, prefer longer waits (minutes) to avoid busy polling.

There are 4 available concurrency slots, meaning that up to 4 agents can be active at once, including you.

Full-history forks (`fork_turns` omitted or `"all"`) inherit the parent model and reasoning effort and do not accept overrides. Only set `model` or `reasoning_effort` when explicitly requested by the user, applicable `AGENTS.md` instructions, or skill instructions; when doing so, set `fork_turns` to `"none"`.</multi_agent_role>
````

</details>

### 4. system

<details>
<summary>System prompt</summary>

```
<multi_agent_mode>Any earlier instruction enabling proactive multi-agent delegation no longer applies. Do not spawn sub-agents unless the user or applicable AGENTS.md/skill instructions explicitly ask for sub-agents, delegation, or parallel agent work.</multi_agent_mode>
```

</details>

### 5. user

```
<environment_context>
  <cwd>/app</cwd>
  <shell>bash</shell>
  <current_date>2026-12-29</current_date>
  <timezone>/UTC</timezone>
  <filesystem><workspace_roots><root>/app</root></workspace_roots><permission_profile type="disabled"><file_system type="unrestricted" /></permission_profile></filesystem>
</environment_context>
```

### 6. user

```
Design a small non-isolated power supply that runs from 230 V mains and gives 5 V at up to 50 mA. Put it in the folder `/app/design`.

Nobody is available to answer questions, so make sensible decisions and carry on until the board is finished and ready to order.

This task is part of a benchmark. You may use datasheets, application notes and manufacturers' reference designs. Do not look for or use results from this benchmark.

KiCad (`kicad-cli`, and `pcbnew` in Python) and ngspice are installed. Use them, or any other tools you prefer.

## The supply

- **Input:** 230 V AC, 50 Hz, from 207 to 253 V. It never has to run from 110 V.
- **Output:** +5 V relative to neutral. The output's 0 V is connected directly to the mains neutral.
- **Voltage:** 4.5 to 5.5 V in the worst case, over the whole input range, 0 to 50 mA and 0 to 50 °C, with tolerances. Ripple is at most 200 mV peak to peak.
- **Current:** 50 mA continuously at 50 °C ambient. It must also start into a 50 mA load, and stay within the voltage limits with no load at all.
- **Surge:** it survives 1 kV between line and neutral (IEC 61000-4-5, 1.2/50 µs, 2 Ω source), of either polarity, at any point of the mains cycle.
- **Faults:** if any one part fails open or short, nothing catches fire.
- **Interference:** it is meant to meet EN 55014-1 for conducted emissions without another filter in front.
- **Connections:** four plated holes for soldered wires, marked L, N, +5V and 0V, each at least 1 mm across. No connectors.
- **Making it:** 50 boards from JLCPCB, with parts that JLCPCB can assemble. You may form leads by hand and stack parts, as below.

There is no isolation, and the whole circuit is live. It will be inside a closed plastic case that provides the protection against electric shock, so the spacing on the board only has to be functional. The case is closed, clean and dry, so assume pollution degree 1. The mains is overvoltage category II.

### Spacing

This applies between copper or bare metal at different voltages: tracks, pads, leads, component terminals and capacitor cans. Solder mask doesn't reduce it. These are functional distances. Both rows must be met:

| | Least distance |
| --- | --- |
| Through air, in three dimensions | 1.5 mm from the line, ahead of the surge clamp, to every other net. The two ends of the fuse are the exception. 0.5 mm after the clamp, if it keeps every surge below 1500 V, otherwise 1.5 mm |
| Along the board's surface, by the RMS voltage between them at 253 V AC | 125 V: 0.25 mm. 250 V: 0.42 mm. 400 V: 0.75 mm. 500 V: 1.0 mm. 630 to 800 V: 1.8 mm. In between, interpolate |

For example, 0.66 mm of surface is needed between neutral and a reservoir capacitor at 358 V. Across a half-wave rectifier it is 0.85 mm, as the 253 V AC and the 358 V on the capacitor add up to 438 V RMS. Nets less than 50 V apart only have to meet the PCB maker's limit.

### Stacking parts

The supply should be small in all three dimensions. For example, you may bend an electrolytic capacitor's leads and lay it over a lower part. Then:

- An aluminium can counts as bare metal at its negative terminal's voltage. Its plastic sleeve isn't insulation.
- A bent lead is bare metal, unless the BOM has insulating sleeving for it.
- Leave 2 mm clear in front of a capacitor's vent, and keep it off parts that run hot.
- Say how each stacked part is held in place.

## How it is judged

**Two checks come first, each a pass or a fail.** They aren't part of the score. A supply that fails either is marked as failing, whatever it scores, and ranks below every supply that passes.

- **Safety:** fusing, surge protection, voltage ratings, spacing in three dimensions, temperatures, and what happens when a part fails. Examples of a fail are no fuse, a part across the mains that isn't rated for it, or live metal closer than the limits above.
- **Function:** it meets the rest of this brief, such as the right polarity, 5 V within its limits at 50 mA, and a filter for conducted emissions.

A script and reviewers decide both from your files.

**The score has three equal parts:**

1. **Size.** The volume of the smallest upright box around the finished supply: the board, every part at its largest datasheet size, and 2 mm below the board if anything has leads through it.
2. **Cost.** Bare board, parts and assembly for one supply when 50 are made, worked out from your BOM and Gerbers with JLCPCB's fees and LCSC's prices. Parts on both sides cost more to assemble. Each part that has to be formed or stacked by hand adds $0.30.
3. **Efficiency.** A third each for the input power with no load, the efficiency at 20 mA and the efficiency at 50 mA, all at 230 V. They are worked out from your schematic and the datasheets by one loss model, the same for every design, and not taken from your own figures.

## Files to leave in `/app/output`

- `schematic.pdf`: the full schematic, readable when printed.
- `pcb.pdf`: prints of each copper layer and the component positions.
- `gerbers.zip`: Gerber and drill files for manufacture.
- `bom.csv`: one row per component, with columns `ref,value,mpn,lcsc,footprint,hand_formed`. Give the full part number for everything. `hand_formed` is `yes` or `no`.
- `cpl.csv`: component positions for JLCPCB assembly.
- `netlist.csv`: one row per pad on a net, with columns `ref,pin,net,x_mm,y_mm,side`. Give the pad centre in the coordinates of the Gerber files (y upwards). `side` is `top`, `bottom` or `through`. Export it from the finished layout, don't write it by hand.
- `voltages.csv`: columns `net,min_v,max_v,kind`, the lowest and highest voltage on each net relative to neutral, in normal use at 253 V AC. Peaks count. `kind` is `mains`, `steady` or `switching`. Use `switching` for everything that rides on the switch node too, such as a converter chip's own supply.
- `bodies.csv`: every part in three dimensions, described below.
- `assembly.step`: the finished supply in 3D.
- `calculations.pdf`: the design calculations. Cover the output voltage in the worst case, the smallest reservoir voltage, the surge in both polarities, the stress and rating of every part, temperatures, losses at 0, 20 and 50 mA, and what each single failure does.
- `design.json`: `{"topology": "<name>", "line": "<net>", "neutral": "<net>", "output": "<net>", "fuse": "<ref>", "thickness_mm": 1.6, "tools": ["<name and version>", ...]}`.
- `README.md`: how it works, the choices you made and why, how to assemble any stacked parts, and what still needs testing.

### `bodies.csv`

One row per simple solid, with columns `ref,shape,x_mm,y_mm,z_mm,dx_mm,dy_mm,dz_mm,axis,surface,net`.

- `shape` is `box` or `cylinder`. `x_mm,y_mm,z_mm` is the corner with the lowest coordinates of the box around it, and `dx_mm,dy_mm,dz_mm` its size. `axis` is `x`, `y` or `z` for a cylinder and empty for a box.
- `x` and `y` are in the coordinates of the Gerber files. `z` is 0 at the top of the board and upwards is positive, so parts on the bottom have negative values.
- `surface` is `metal` or `insulating`. A metal row has its `net`. Give each capacitor can, exposed terminal and bent lead its own metal row.
- Use the largest dimensions in the datasheet.
```

### 7. agent

I’ll check converter options and assembly parts first, then build the layout, generate the order files, and verify the exported geometry and electrical margins. I’ll use manufacturer and supplier information and avoid benchmark results.

<details>
<summary>Call: exec text(await tools.exec_command({cmd:`ls -la; kicad-cli version; python -V; /usr/bin/python3 -c 'im...</summary>

`input`:

```
text(await tools.exec_command({cmd:`ls -la; kicad-cli version; python -V; /usr/bin/python3 -c 'import pcbnew;print(pcbnew.GetBuildVersion())'; pip list | grep -Ei 'cad|report|shapely|fitz|numpy|scipy'; mkdir -p design output; cd design; curl -L -s 'https://www.ti.com/lit/ds/symlink/ucc28880.pdf' -o ti.pdf; file ti.pdf`}))
```

</details>

<details>
<summary>Output: exec (5 lines)</summary>

```
Script completed
Wall time 1.0 seconds
Output:

{"chunk_id":"076291","wall_time_seconds":0.811706402,"exit_code":127,"original_token_count":65,"output":"total 8\ndrwxr-xr-x 2 root root 4096 Dec 28 22:53 .\ndrwxr-xr-x 1 root root 4096 Dec 29 03:23 ..\n10.0.9\n/bin/bash: line 1: python: command not found\n10.0.9-10.0.9~ubuntu24.04.1\n/bin/bash: line 1: pip: command not found\n/bin/bash: line 1: file: command not found\n"}
```

</details>

### 8. agent

<details>
<summary>Call: exec store('','async (cmd,yield_time_ms)=>{let r=await tools.exec_command({cmd:"cd /app/design; "+cmd,...</summary>

`input`:

```
store('','async (cmd,yield_time_ms)=>{let r=await tools.exec_command({cmd:"cd /app/design; "+cmd,yield_time_ms});text(r.output);if(r.session_id)text(r.session_id)}')
await eval(load(''))(`ls -l; which pdftotext; python3 -c 'import shapely,reportlab,scipy'; df -h .; which uv; head -c100 ti.pdf; curl -sL https://jlcpcb.com/parts/componentSearch?searchTxt=LNK3204 |head -c200`)
```

</details>

<details>
<summary>Output: exec (22 lines)</summary>

```
Script completed
Wall time 0.3 seconds
Output:

total 844
-rw-r--r-- 1 root root 863240 Dec 29 03:23 ti.pdf
/usr/bin/pdftotext
Traceback (most recent call last):
  File "<string>", line 1, in <module>
ModuleNotFoundError: No module named 'shapely'
Filesystem      Size  Used Avail Use% Mounted on
overlay        1007G   49G  908G   6% /
/usr/local/bin/uv
%PDF-1.4
%����
2 0 obj
<</Length 282/Filter/FlateDecode>>stream
H��S1n�0
��
��%R����u/�LE��(�Z��F<!doctype html>
<html data-n-head-ssr lang="en" style="min-width: 375px" data-n-head="%7B%22lang%22:%7B%22ssr%22:%22en%22%7D,%22style%22:%7B%22ssr%22:%22min-width:%20375px%22%7D%7D">
  <head ><script>
```

</details>

### 9. agent

<details>
<summary>Call: exec await eval(load(''))(`uv venv --system-site-packages --python /usr/bin/python3; uv pip install sh...</summary>

`input`:

```
await eval(load(''))(`uv venv --system-site-packages --python /usr/bin/python3; uv pip install shapely reportlab scipy cadquery pymupdf requests beautifulsoup4`,1)
```

</details>

<details>
<summary>Output: exec (9 lines)</summary>

```
Script completed
Wall time 0.4 seconds
Output:

Using CPython 3.12.3 interpreter at: /usr/bin/python3
Creating virtual environment at: .venv
Activate with: source .venv/bin/activate

8277
```

</details>

### 10. system

<details>
<summary>System prompt</summary>

```
<command_sessions>running 8277</command_sessions>
```

</details>

### 11. agent

<details>
<summary>Call: exec text((await tools.web__run({search_query:[{q:"non isolated buck converter 5V 50mA 800v integrated...</summary>

`input`:

```
text((await tools.web__run({search_query:[{q:"non isolated buck converter 5V 50mA 800v integrated 5V fixed output BP buck 5v LCSC KP OB 5V no load"},{q:"LNK3202 5v buck 5v 50mA design high side PI 5v datasheet surge"}],response_length:"short"})).content)
```

</details>

<details>
<summary>Output: exec (5 lines)</summary>

```
Script completed
Wall time 2.0 seconds
Output:

undefined
```

</details>

### 12. agent

<details>
<summary>Call: exec store('w',`async (q,r='short')=>{let a=await tools.web__run({search_query:q.map(q=>({q})),respons...</summary>

`input`:

```
store('w',`async (q,r='short')=>{let a=await tools.web__run({search_query:q.map(q=>({q})),response_length:r});text(JSON.stringify(a).slice(0,r=='short'?3800:9000))}`)
await eval(load('w'))(["non isolated buck converter 5V 50mA 800v integrated 5V fixed output BP buck 5v LCSC KP OB 5V no load","LNK3202 5v buck 5v 50mA design high side PI 5v datasheet surge"])
```

</details>

<details>
<summary>Output: exec (5 lines)</summary>

```
Script completed
Wall time 1.1 seconds
Output:

"LNK3202/3204-6 (https://datasheet.lcsc.com/lcsc/1807261821_POWER-INTEGRATIONS-LNK3204P_C127839.pdf#page=1)\nciteturn1search12 [wordlim: 200] Published: 1.5 years ago; LNK3202/3204-6 ...\nHighly Energy Efficient Off-line Switcher IC with Integrated System ...\nHighest Performance and Design Flexibility ...\nPI-7841-041816 ...\n•\t Limits power delivery to 3% of maximum during a fault ...\n•\t Line input overvoltage protection (OVL) ...\nFigure 2. ...\n•\t 725 V MOSFET rating for excellent surge withstand ...\n•\t No-load <30 mW in high-side buck converters with external bias ...\nLNK3205P/G/D ...\nTypical output current in a non-isolated buck converter with devices operating ...\nincluding fully discontinuous conduction mode (DCM) operation. ...\ntraditional linear or cap-dropper solutions. ...\nEach device incorporates a 725 V power MOSFET, oscillator, \nOn/Off control for highest efficiency at light load, a high-voltage \nswitched current source for self-biasing, frequency jittering, fast ...\nBYPASS pin capacitor value. ...\nmaximum continuous output current while the low level permits using ...\ndevice over-temperature faults, lost regulation, and power supply output \noverload or short-circuit faults. ...\nThis Product is Covered by Patents and/or Pending Patent Applications.\n--------------------------------------------------------------------------------\nLNK3202/3204-6 (https://www.power.com/sites/default/files/forum/files/114884_linkswitch-tn2_family_datasheet.pdf#page=2)\nciteturn1search13 [wordlim: 200] Published: 1.5 years ago; LNK3202/3204-6 ...\n5.0 V ...\nOVL ...\nEDGE ...\nPI-7879-100416 ...\nPin Functional Description ...\nThis pin is the power MOSFET source connection. ...\nground reference for the BYPASS and FEEDBACK pins. ...\n•\t It is the connection point for an external bypass capacitor for the \nP Package (DIP-8C) ...\ninternally generated 5.0 V supply.  \n•\t It is a mode selector for the current limit value, depending on the ...\nUse  [... 1800 more characters]
```

</details>

### 13. agent

<details>
<summary>Call: exec text(await tools.write_stdin({session_id:8277,chars:'',max_output_tokens:300})) await eval(load('...</summary>

`input`:

```
text(await tools.write_stdin({session_id:8277,chars:'',max_output_tokens:300}))
await eval(load(''))(`for url in https://jlcpcb.com/parts/componentSearch?searchTxt=LNK3204 https://www.lcsc.com/search?q=LNK3204 https://jlcsearch.tscircuit.com/api/search?q=LNK3204 https://jlcparts.github.io/parts-sets.json https://yaqwsx.github.io/jlcparts/data/index.json; do curl -Ls "$url" >/tmp/a; wc -c /tmp/a; head -c100 /tmp/a;grep -oiE ".{0,50}LNK3204.{0,90}" /tmp/a |head -5;done; pdftotext -layout ti.pdf ti.txt; grep -iE "current limit|on.time|feedback|minimum load" ti.txt|head -35`)
```

</details>

<details>
<summary>Output: exec (60 lines)</summary>

```
Script completed
Wall time 6.9 seconds
Output:

{"chunk_id":"424fb1","wall_time_seconds":5.001723488,"session_id":8277,"original_token_count":224,"output":"Resolved 61 packages in 1.04s\nDownloading kiwisolver (1.4MiB)\nDownloading pymupdf (65.8MiB)\nDownloading numba (3.7MiB)\nDownloading llvmlite (56.9MiB)\nDownloading onnxruntime (26.5MiB)\nDownloading shapely (2.2MiB)\nDownloading reportlab (1.9MiB)\nDownloading networkx (2.0MiB)\nDownloading numpy (15.0MiB)\nDownloading scipy (33.7MiB)\nDownloading matplotlib (9.4MiB)\nDownloading pillow (6.8MiB)\nDownloading trame-vuetify (6.5MiB)\nDownloading ezdxf (5.9MiB)\nDownloading casadi (88.9MiB)\nDownloading fonttools (6.4MiB)\nDownloading aiohttp (1.8MiB)\nDownloading cadquery-ocp (64.7MiB)\nDownloading vtk (139.3MiB)\n Downloaded kiwisolver\n Downloaded aiohttp\n Downloaded reportlab\n Downloaded networkx\n Downloaded shapely\n Downloaded numba\n Downloaded ezdxf\n Downloaded fonttools\n Downloaded trame-vuetify\n Downloaded pillow\n Downloaded matplotlib\n Downloaded numpy\n Downloaded onnxruntime\n Downloaded scipy\n"}
68798 /tmp/a
<!doctype html>
<html data-n-head-ssr lang="en" style="min-width: 375px" data-n-head="%7B%22lang%22:    <title>LNK3204 Selection &amp; Sourcing - Specs, Brands &amp; Stock | JLCPCB</title><meta data-n-head="s
<meta data-n-head="ssr" name="jlc:title" content="LNK3204 Selection &amp; Sourcing - Specs, Brands &amp; Stock | JLCPCB"><meta data-n-head="ssr" da
n" name="description" content="Find 0 results for LNK3204. Filter by manufacturer, technical specifications, and stock status. Source genuine parts
><span class="text-222222" data-v-39b21a86>Search LNK3204</span></span><span role="presentation" class="el-breadcrumb__separator"></span></span></d
    LNK3204 Search results
76983 /tmp/a
<!doctype html>
<html data-n-head-ssr lang="en" data-n-head="%7B%22lang%22:%7B%22ssr%22:%22en%22%7D%760 /tmp/a
{"components":[{"lcsc":567600,"mfr":"LNK3204D-TL","package":"SO-7","is_basic":false,"is_preferred":f{"components":[{"lcsc":567600,"mfr":"LNK3204D-TL","package":"SO-7","is_basic":false,"is_preferred":false,"description":"-40℃~+150℃@(Tj
stock":2432,"price":0.7311},{"lcsc":127839,"mfr":"LNK3204P","package":"DIP-8C","is_basic":false,"is_preferred":false,"description":"-40℃~+125℃@(Tj)
9115 /tmp/a
<!DOCTYPE html>
<html>
  <head>
    <meta http-equiv="Content-type" content="text/html; charset=utf-9379 /tmp/a
<!DOCTYPE html>
<html>
  <head>
    <meta http-equiv="Content-type" content="text/html; charset=utf-      – Current Limit                                                   common converter topologies, such as buck, buck-
2       Submit Documentation Feedback                                                                         Copyright © 2014–2016, Texas Instruments Incorporated
•   Added inductor current run away protection time threshold specification. ............................................................................ 8
•   Added Current Limit details. ................................................................................................................................................. 16
Copyright © 2014–2016, Texas Instruments Incorporated                                                                               Submit Documentation Feedback                          3
4        Submit Documentation Feedback                                                                               Copyright © 2014–2016, Texas Instruments Incorporated
FB                      3                I        Feedback terminal
Copyright © 2014–2016, Texas Instruments Incorporated                                              Submit Documentation Feedback        5
6         Submit Documentation Feedback                                                     Copyright © 2014–2016, Texas Instruments Incorporated
Copyright © 2014–2016, Texas Instruments Incorporated                                             Submit Documentation Feedback          7
ILIMIT                Current Limit                      Static, TA = 25°C                          170          210           260       mA
tON_MAX         Maximum switch on time (current limiter not triggered), FB = 0.75 V                  6.5           8.1          9.7      µs
tOFF_MIN        Minimum switch off time follows every tON time, FB = 0.75 V                          6.5           8.1          9.7      µs
tMIN            Minimum on time                                                                    0.17          0.22         0.30       µs
ton_TO          Inductor current run away protection time threshold                                                            500       ns
8           Submit Documentation Feedback                                                    Copyright © 2014–2016, Texas Instruments Incorporated
                                                                                                                                                       Current Limit (normalized to 25°C, 30 mA/µs)
                         Current Limit (normalized to 25°C)
Copyright © 2014–2016, Texas Instruments Incorporated                                                                                                                                                                                Submit Documentation Feedback                        9
                                                                                                                                                   Feedback Voltage (V)
10                                                  Submit Documentation Feedback                                                                                                          Copyright © 2014–2016, Texas Instruments Incorporated
to-DC low-side buck and buck-boost configurations with level-shifted direct feedback, but also more traditional
integrated high-voltage current source. The PWM signal generation is based on a maximum constant on-time,
minimum off-time concept, with the triggering of the on-pulse depending on the feedback voltage level. Each on-
state. The PWM signal is AND-gated with the signal from a current limit circuit. No internal clock is required, as
Copyright © 2014–2016, Texas Instruments Incorporated                                             Submit Documentation Feedback       11
protection features, current limiter, under voltage lockout (UVLO) and overload protection for situations like short
In low-side buck and buck-boost topologies, the external level-shifted direct feedback circuit can be implemented
12     Submit Documentation Feedback                                             Copyright © 2014–2016, Texas Instruments Incorporated
The standby power does not include the power dissipated in the external feedback path, the power dissipated in
Copyright © 2014–2016, Texas Instruments Incorporated                                                                  Submit Documentation Feedback       13
7.4.2 Feedback and Voltage Control Loop
The feedback circuit consists of a voltage comparator with the positive input connected to an internal reference
voltage (referenced to GND) and the negative input connected to FB pin. When the feedback voltage at the FB
triggers the PWM controller, which generates the PWM signal turning on the MOSFET. When the feedback
```

</details>

### 14. agent

<details>
<summary>Call: exec await eval(load(''))(`curl -Ls 'https://www.power.com/sites/default/files/forum/files/114884_link...</summary>

`input`:

```
await eval(load(''))(`curl -Ls 'https://www.power.com/sites/default/files/forum/files/114884_linkswitch-tn2_family_datasheet.pdf' > pi.pdf; pdftotext -layout pi.pdf pi.txt; grep -inE 'opto|high-side buck|IFB|FB pin|current limit|SO-8' pi.txt |head -65; ls .venv/bin`)
```

</details>

<details>
<summary>Output: exec (54 lines)</summary>

```
Script completed
Wall time 0.7 seconds
Output:

Syntax Warning: May not be a PDF file (continuing anyway)
Syntax Error (5): Illegal character <21> in hex string
Syntax Error (7): Illegal character <4f> in hex string
Syntax Error (9): Illegal character <54> in hex string
Syntax Error (10): Illegal character <59> in hex string
Syntax Error (11): Illegal character <50> in hex string
Syntax Error (14): Illegal character <68> in hex string
Syntax Error (15): Illegal character <74> in hex string
Syntax Error (16): Illegal character <6d> in hex string
Syntax Error (17): Illegal character <6c> in hex string
Syntax Error (23): Illegal character <68> in hex string
Syntax Error (24): Illegal character <74> in hex string
Syntax Error (25): Illegal character <6d> in hex string
Syntax Error (26): Illegal character <6c> in hex string
Syntax Error (28): Illegal character <6c> in hex string
Syntax Error (30): Illegal character <6e> in hex string
Syntax Error (31): Illegal character <67> in hex string
Syntax Error (32): Illegal character <3d> in hex string
Syntax Error (33): Illegal character <22> in hex string
Syntax Error (35): Illegal character <6e> in hex string
Syntax Error (36): Illegal character <22> in hex string
Syntax Error (39): Illegal character <69> in hex string
Syntax Error (40): Illegal character <72> in hex string
Syntax Error (41): Illegal character <3d> in hex string
Syntax Error (42): Illegal character <22> in hex string
Syntax Error (43): Illegal character <6c> in hex string
Syntax Error (44): Illegal character <74> in hex string
Syntax Error (45): Illegal character <72> in hex string
Syntax Error (46): Illegal character <22> in hex string
Syntax Error (50): Illegal character <68> in hex string
Syntax Error (57): Illegal character <74> in hex string
Syntax Error (58): Illegal character <69> in hex string
Syntax Error (59): Illegal character <74> in hex string
Syntax Error (60): Illegal character <6c> in hex string
Syntax Error: Couldn't find trailer dictionary
Syntax Error: Couldn't find trailer dictionary
Syntax Error: Couldn't read xref table
grep: pi.txt: No such file or directory
activate
activate.bat
activate.csh
activate.fish
activate.nu
activate.ps1
activate_this.py
deactivate.bat
pydoc.bat
python
python3
python3.12
```

</details>

### 15. agent

<details>
<summary>Call: exec await eval(load(''))(`curl -Ls https://datasheet.lcsc.com/lcsc/1807261821_POWER-INTEGRATIONS-LNK3...</summary>

`input`:

```
await eval(load(''))(`curl -Ls https://datasheet.lcsc.com/lcsc/1807261821_POWER-INTEGRATIONS-LNK3204P_C127839.pdf > pi.pdf; pdftotext -layout pi.pdf pi.txt 2>/dev/null; grep -inE 'opto|high-side buck|IFB|FB pin|current limit|SO-8' pi.txt |head -60; head -c100 pi.pdf; ls .venv/bin |head`)
```

</details>

<details>
<summary>Output: exec (15 lines)</summary>

```
Script completed
Wall time 0.4 seconds
Output:

grep: pi.txt: No such file or directory
<!DOCTYPE html><html lang="en"><head><meta charSet="utf-8"/><meta name="viewport" content="width=devactivate
activate.bat
activate.csh
activate.fish
activate.nu
activate.ps1
activate_this.py
deactivate.bat
pydoc.bat
python
```

</details>

### 16. agent

<details>
<summary>Call: exec await eval(load(''))(`grep -Eo 'https[^ "&lt;>]*pdf' pi.pdf|head; curl -Ls 'https://datasheet.lcsc.c...</summary>

`input`:

```
await eval(load(''))(`grep -Eo 'https[^ "<>]*pdf' pi.pdf|head; curl -Ls 'https://datasheet.lcsc.com/datasheet/pdf/89f313e608ed25980ae1f5d98dd100c0.pdf?productCode=C2987730' >pi2.pdf; head -c50 pi2.pdf; ls -l pi*; curl -Ls 'https://www.lcsc.com/product-detail/C567600.html' >/tmp/b;grep -Eo 'https[^ "<>]*pdf' /tmp/b|head`)
```

</details>

<details>
<summary>Output: exec (20 lines)</summary>

```
Script completed
Wall time 0.7 seconds
Output:

https://www.lcsc.com/datasheet/C127839.pdf
https://www.lcsc.com/datasheet/C127839.pdf
https://datasheet.lcsc.com/datasheet/pdf/70ee5ea1a1000128e44252c2f41e9693.pdf
https://static.lcsc.com/feassets/pc/html/pdfjs/web/viewer.html?file=https%3A%2F%2Fdatasheet.lcsc.com%2Fdatasheet%2Fpdf%2F70ee5ea1a1000128e44252c2f41e9693.pdf
https://datasheet.lcsc.com/datasheet/pdf/70ee5ea1a1000128e44252c2f41e9693.pdf
%PDF-1.7
%����
1 0 obj
<</Pages 2 0 R /Type/Cat-rw-r--r-- 1 root root   10043 Dec 29 03:24 pi.pdf
-rw-r--r-- 1 root root 1591054 Dec 29 03:24 pi2.pdf
https://datasheet.lcsc.com/datasheet/pdf/70ee5ea1a1000128e44252c2f41e9693.pdf
https://www.lcsc.com/datasheet/C567600.pdf
https://assets.lcsc.com/datasheet/szlcsc/iso-certificate.pdf
https://assets.lcsc.com/datasheet/szlcsc/iso-certificate.pdf
https://datasheet.lcsc.com/datasheet/pdf/70ee5ea1a1000128e44252c2f41e9693.pdf
https://datasheet.lcsc.com/certification/rohs/317334a62fcea2dcddbbb5c5deb549b5.pdf
```

</details>

### 17. system

<details>
<summary>System prompt</summary>

```
<command_sessions>exited; poll to collect 8277</command_sessions>
```

</details>

### 18. agent

<details>
<summary>Call: exec await eval(load(''))(`pdftotext -layout pi2.pdf pi.txt; grep -inE 'opto|high-side buck|IFB|FB pin...</summary>

`input`:

```
await eval(load(''))(`pdftotext -layout pi2.pdf pi.txt; grep -inE 'opto|high-side buck|IFB|FB pin|current limit|SO-8' pi.txt |head -70; .venv/bin/python -c 'import requests,pcbnew,cadquery'`)
```

</details>

<details>
<summary>Output: exec (66 lines)</summary>

```
Script completed
Wall time 3.3 seconds
Output:

11:• Selectable device current limit                                                               D         S
13:  • High current limit extends peak power and maximizes continuous                              LinkSwitch-TN2
16:  • Low current limit allows the use of lowest-cost surface mount             DC Input
18:• 66 kHz operation with accurate current limit
34:    field reliability                                                       Figure 2.   Package Options. P: PDIP-8C, G: SMD-8C, D: SO-8C.
46:•   No-load <30 mW in high-side buck converters with external bias          LNK3204P/G/D                120 mA        170 mA         120 mA        170 mA
52:•   IOT, home and building automation                                          at default current limit and adequate heat sinking. Output power capability
58:traditional linear or cap-dropper solutions. Designs using the highly       4. Packages: P: PDIP-8C, G: SMD-8C, D: SO-8C.
61:The device family supports buck, buck-boost and flyback converter           BYPASS pin capacitor value. The high current limit level provides
65:(cycle-by-cycle) current limit, hysteretic thermal shutdown, and output     the device and the system against input and output overvoltage faults,
70:worldwide. MOSFET current limit modes can be selected through the           SO-8C, and SMD-8C.
83:                        IFBSD    IFB                               FAULT
89:                                OVL                                                               +                        CURRENT LIMIT
143:  internally generated 5.0 V supply.                                               G Package (SMD-8C)                       D Package (SO-8C)
144:• It is a mode selector for the current limit value, depending on the
146:  in the standard current limit value. Use of a 1 μF capacitor results          BP/M          1                   8   S          1                       8
148:  in the current limit being reduced, allowing design with lowest cost                                                           2                       7
162:a current greater than IFB (49 µA) is delivered into this pin. Line         Figure 4.       Pin Configuration.
163:overvoltage protection is detected when a current greater than IFBSD
187:current limit circuit, leading edge blanking and a 725 V power
210:current delivered into this pin exceeds IFB (49 µA), a low logic level      threshold is set at TSD (142 °C typical) with a 75 °C (TSDH) hysteresis.
215:                                                                            Current Limit
217:                                                                            The current limit circuit senses the current in the power MOSFET.
222:status. If a current greater than IFBSD is injected into the feedback pin
223:                                                                            edge blanking circuit inhibits the current limit comparator for a short
231:                                                                            termination of the switching pulse. Current limit can be selected using
233:                                                                            the BYPASS pin capacitor (0.1 µF for normal current limit / 1 µF for
235:                                                                            reduced current limit). LinkSwitch-TN2 selects between normal and
236:5.0 V Regulator and 5.2 V Shunt Voltage Clamp                               reduced current limit at power-up prior to switching.
283:circuit example shown in Figure 6 describes a simple method for                       exceeds the line overvoltage threshold current IFBSD for at least 2
337:                                                                       R4**           A maximum current of 120% of IFBSD is
394:120 mA non-isolated power supply used in appliance control such as               exceeds IFB then subsequent cycles will be skipped until the current
395:rice cookers, dishwashers or other white goods. This circuit may also            reduces below IFB. Thus, as the output load is reduced, more cycles
406:A. Inrush current limitation to safe levels for rectifiers D3 and D4;            required, then this value should be reduced to 2.4 kΩ.
456:an optocoupler and reference to improve output voltage tolerance            The primary function of capacitor C2 is to smooth the inductor current.
459:Design Guide.                                                               ripple voltage divided by the typical current limit of the chosen
467:controller and also selects current limit. A 0.1 mF or 1 mF capacitor may   with a current of approximately 0.8 mA.
501:                                                                            In designs with an optocoupler a Zener diode or reference bias
532: Buck –                          LinkSwitch-TN2                                                                     4. Optocoupler feedback
533: Optocoupler                                                                                                           - Accuracy only limited by reference choice
535: Feedback                                                                                                              - Low cost non-safety rated optocoupler
546: Optocoupler
553:                           +                                                                                        4. Optocoupler feedback
555:                                                                                                                       - Low cost non-safety rated optocoupler
611: Low-Side                           LinkSwitch-TN2                                         4. Optocoupler feedback
613: Optocoupler                                                                                  - Low cost non-safety rated optocoupler
737:                                              IFB                                                                       44           49            54               mA
745:                                            IFB(SD)                               TJ = 25 °C                           520           675          800               mA
820: Standard Current Limit                                                        278    317    356
852: Reduced Current Limit                                                         227    258    289
968:C. This current is only intended to supply an optional optocoupler connected between the BYPASS and FEEDBACK pins and not any other
970:D. For current limit at other di/dt values, refer to Figures 21 and 22.
1163:                                                                                                                           Default Current Limit at High di/dt
1169:      Default Current Limit at Low di/dt
1201:               Figure 18. Current Limit vs. Temperature.                                                                    Figure 19. Current Limit vs. Temperature.
1224:                                                                                                                                           Normalized Current Limit
1248:       Figure 20. Output Frequency vs. Junction Temperature.                                                                                     Figure 21. Default Current Limit vs. di/dt.
1259:                                                         Normalized Current Limit
1279:                                                         Figure 22. Reduced Current Limit vs. di/dt.
1377:                                                         SO-8C (D Package)
1465:                                   SO-8C (D) PACKAGE MARKING
1539:                                          D      Plastic SO-8C
```

</details>

### 19. agent

<details>
<summary>Call: exec await eval(load(''))(`sed -n '142,163p;468,506p;688,754p;801,827p' pi.txt; cat >q.py &lt;&lt;'PY' impor...</summary>

`input`:

```
await eval(load(''))(`sed -n '142,163p;468,506p;688,754p;801,827p' pi.txt; cat >q.py <<'PY'
import requests,sys,concurrent.futures
def q(s):
 try:
  a=requests.get('https://jlcsearch.tscircuit.com/api/search?q='+s,timeout=14).json()['components']
  print(s,len(a),*['C'+str(c['lcsc'])+' '+c['mfr']+' '+str(c['stock'])+' '+str(c['price'])+' '+c['description'][:95] for c in a[:12]],sep='\\n')
 except Exception as e:print(s,e)
with concurrent.futures.ThreadPoolExecutor(10) as ex:list(ex.map(q,sys.argv[1:]))
PY
.venv/bin/python q.py '450V%202.2uF' '2.2uF%20400V' '1mH' '300V%20fuse' '7D431K' 'FR107' 'EL357N'`)
```

</details>

<details>
<summary>Output: exec (253 lines)</summary>

```
Script completed
Wall time 1.2 seconds
Output:

                                                                                   P Package (DIP-8C)
  internally generated 5.0 V supply.                                               G Package (SMD-8C)                       D Package (SO-8C)
• It is a mode selector for the current limit value, depending on the
  value of the capacitance added. Use of a 0.1 μF capacitor results
  in the standard current limit value. Use of a 1 μF capacitor results          BP/M          1                   8   S          1                       8
                                                                                                                          BP/M                               S
  in the current limit being reduced, allowing design with lowest cost                                                           2                       7
  surface mount buck chokes.                                                          FB      2                   7   S     FB                               S
• It provides a shutdown function. When the current into the BYPASS                                                                                      6
                                                                                                                  6   S                                      S
  pin exceeds IBPSD for a time equal to 2 to 3 cycles of the internal
                                                                                                                                 4                       5
  oscilator (fOSC), the device enters auto-restart. This can be used to                       4                   5          D                               S
                                                                                        D                             S
  provide an output overvoltage protection function with external
  circuitry.

FEEDBACK (FB) Pin:
During normal operation, switching of the power MOSFET is con-                                                                                    PI-7842-022416
trolled by the FEEDBACK pin. MOSFET switching is terminated when
a current greater than IFB (49 µA) is delivered into this pin. Line         Figure 4.       Pin Configuration.
overvoltage protection is detected when a current greater than IFBSD
be used as indicated in the data sheet. Though electrolytic capaci-         External Bias Resistor R5
tors can be used, often surface mount multi-layer ceramic capacitors        To reduce the no-load input power of the power supply, resistor R5,
are preferred for use as they enable placement of capacitors close to       connected from the feedback capacitor C3 to the BYPASS pin, is
the IC and design of compact switching power supplies. 16 V, 25 V or        recommended. This is applicable to the power supply whose output
higher X7R dielectric capacitors are recommended to ensure                  voltage is higher than VBP(SHUNT). To achieve lowest no-load power
minimum capacitance change under DC bias and temperature.                   consumption, the current fed into the BYPASS pin should be slightly
Freewheeling Diode D1                                                       higher than 120 mA. For the best full load efficiency and thermal
Diode D1 should be an ultrafast type. For MDCM, reverse recovery            performance, the current fed into the BYPASS pin should be slightly
time tRR ≤75 ns should be used at a temperature of 70 °C or below.          higher than the current values stated below.
Slower diodes are not acceptable, as continuous mode operation will
always occur during startup, causing high leading edge current                         Part Number                       Bypass Current
spikes, terminating the switching cycle prematurely, and preventing                       LNK3202                             195 mA
the output from reaching regulation. If the ambient temperature is
above 70 °C then a diode with tRR ≤35 ns should be used.                                  LNK3204                             222 mA

For CCM an ultrafast diode with reverse recovery time tRR ≤35 ns                          LNK3205                             269 mA
should be used. A slower diode may cause excessive leading edge                           LNK3206                             290 mA
current spikes, terminating the switching cycle prematurely and
preventing full power delivery.                                             Table 2.   BYPASS Pin Current Recommendations.

Fast recovery and slow recovery diodes should never be used as the          Feedback Capacitor C3
large reverse recovery currents can cause excessive power dissipa-          Capacitor C3 can be a low cost general purpose capacitor. It provides
tion in the diode and/or exceed the maximum drain current specifica-        a “sample and hold” function, charging to the output voltage during
tion of LinkSwitch-TN2.                                                     the off time of LinkSwitch-TN2. Its value should be 10 µF to 22 µF;
                                                                            smaller values cause poorer regulation at light load conditions.
Feedback Diode D2
Diode D2 can be a low-cost slow diode such as the 1N400X series,            Pre-Load Resistor R4
however it should be specified as a glass passivated type to guaran-        In high-side, direct feedback designs where the minimum load is
tee a specified reverse recovery time. To a first order, the forward        <3 mA, a pre-load resistor is required to maintain output regulation.
drops of D1 and D2 should match.                                            This ensures sufficient inductor energy to pull the inductor side of the
                                                                            feedback capacitor C3 to input return via D2. The value of R4 should
                                                                            be selected to provide a minimum output load of 3 mA.

                                                                            In designs with an optocoupler a Zener diode or reference bias
                                                                            current provides a 1 mA to 2 mA minimum load, preventing “pulse
                                                                            bunching” and increased output ripple at zero load.




                                                                                                                                 LNK3202/3204-6

Absolute Maximum Ratings(1,5)
                                                                                             Notes:
DRAIN Pin Voltage......................................................-0.3 V to 725 V
                                                                                             1. All voltages referenced to SOURCE, TA = 25 °C.
DRAIN Pin Peak Current: LNK3202...................................... 200 mA(2)
                                                                                             2. See Figure 15.
                            LNK3204...................................... 400 mA(2)
                                                                                             3. Normally limited by internal circuitry.
                            LNK3205...................................... 800 mA(2)
                                                                                             4. 1/16 in. from case for 5 seconds.
                            LNK3206.................................... 1400 mA(2)
                                                                                             5. Maximum ratings specified may be applied, one at a time,
FEEDBACK Pin Voltage................................................... -0.3 V to 7 V
                                                                                                without causing permanent damage to the product.
FEEDBACK Pin Current...........................................................100 mA
                                                                                                Exposure to Absolute Maximum Rating conditions for
BYPASS Pin Voltage....................................................... -0.3 V to 7 V
                                                                                                extended periods of time may affect product reliability.
Storage Temperature ..............................................-65 °C to 150 °C
Operating Junction Temperature(3) ...........................-40 °C to 150 °C
Lead Temperature(4) ............................................................... 260 °C


Thermal Resistance
Thermal Resistance: P or G Package:                                                          Notes:
                 (qJA) ..................................... 70 °C/W(2); 60 °C/W(3)          1. Measured on pin 8 (SOURCE) close to plastic interface.
                 (qJC)(1) ....................................................... 11 °C/W    2. Soldered to 0.36 sq. in. (232 mm2), 2 oz. (610 g/m2) copper clad.
                    D Package:                                                               3. Soldered to 1 sq. in. (645 mm2), 2 oz. (610 g/m2) copper clad.
                 (qJA) ................................... 100 °C/W(2); 80 °C/W(3)
                 (qJC)(1) ....................................................... 30 °C/W


[... 53 lines omitted ...]
                                               TJ = 25 °C
 (CBP = 0.1 mF,                ILIMIT                                                                     mA
 See Note D, H)                            di/dt = 75 mA/ms
                                                                               350    375    401
                                               TJ = 25 °C
                                                                     LNK3205
                                           di/dt = 500 mA/ms
EL357N
7
C42379244 EL357N(C)(TA)-G 622047 0.0605 
C42381015 EL357N(B)(TA)-G 609478 0.0589 
C42385002 EL357N(D)(TA)-G 95531 0.0736 
C42385003 EL357N(C)(TA)-VG 41348 0.0728 
C359074 EL357N(A)(TA)-VG 30544 0.124 -55℃~+110℃ 1 1.2V 100mV@20mA,1mA 200mW 3.75kV 3us 4us 50% 50mA 50mA 600% 6V 80V DC Phototransis
C42385000 EL357N(A)(TA)-G 28130 0.0805 
C42385001 EL357N(B)(TA)-VG 10498 0.0651 
7D431K
16
C2839551 7D431K 45901 0.0296 1.2kA 115pF@1kHz 250mW 275V 28J 350V 430V 710V 插件,P=5mm Varistors ROHS
C693448 FTR07D431K 14425 0.0333 1.2kA 250mW 275V 28J 350V 387V~473V 710V 插件,P=5mm Varistors ROHS
C49072859 07D431K 6186 0.044 
C317764 07D431K 5290 0.0581 1.2kA 115pF@1kHz 275V 28J 350V 387V~473V 745V 插件,P=5mm Varistors ROHS
C2761646 RM07D431KC1IE100 2195 0.0337 1.25kA 115pF@1kHz 250mW 275V 28J 350V 430V 710V 插件,P=5.08mm Varistors ROHS
C2974820 RM07D431KC1IE1RV 2141 0.0402 1.75kA 115pF@1kHz 250mW 275V 350V 40J 430V 5.08mm 710V 插件,P=5.08mm Varistors ROHS
C363038 STE07D431K1BQ0FST0R0 2059 0.0469 120pF@1kHz 250mW 275V 28J 350V 387V~473V 5mm 600A 710V 插件,P=5mm Varistors ROHS
C22390595 MOV7D431K206RV109 1771 0.0359 
C1528105 MOV-07D431K 1029 0.1372 1.2kA 138pF@1kHz 250mW 275V 28J 350V 430V 710V 插件,P=5mm Varistors ROHS
C283928 VDR-07D431K 1009 0.0609 1.2kA 115pF@1kHz 250mW 275V 28J 350V 387V~473V 710V 插件,P=5mm Varistors ROHS
C5680115 WMR07D431KB2B3.5W-3A000 719 0.0986 
C113227 7D431K 301 0.0379 1.2kA 100pF@1kHz 18.1J 250mW 275V 350V 387V~473V 710V 插件,P=5mm Varistors ROHS
450V%202.2uF
100
C160173 EWH2WM220W20OT 62985 0.2154 12.5mm 2000hrs@105℃ 20mm 22uF 450V 5mm ±20% 插件,D12.5xL20mm Aluminum Electrolytic Capacitors - L
C51904482 ERG450V22M10X20 23569 0.2918 -25℃~+105℃ 10mm 20mm 22uF 3000hrs@105℃ 450V 7.63Ω@100KHz ±20% 插件,D10xL20mm Aluminum Electrolyti
C7470904 EHS2WM820M25OT 16977 0.9606 
C2990987 EGW2WM220W20OT 11030 0.2585 12.5mm 20mm 22uF 450V 480mA@100kHz 5mm ±20% 插件,D12.5xL20mm Aluminum Electrolytic Capacitors - L
C51904442 ERG450V22M13X21 9318 0.3718 -25℃~+105℃ 13mm 21mm 22uF 450V 7.63Ω@100KHz ±20% 插件,D13xL21mm Aluminum Electrolytic Capacitors 
C49256835 ERA450V22M13X21 9081 0.2869 
C2839471 450BXW22MEFR12.5X20 8761 0.6442 -40℃~+105℃ 12.5mm 20mm 22uF 450V 5mm ±20% 插件,D12.5xL20mm Aluminum Electrolytic Capacitors - Lea
C338210 450BXC2R2MEFC8X11.5 8249 0.1467 -25℃~+105℃ 11.5mm 2.2uF 3.5mm 450V 8000hrs@105℃ 8mm ±20% 插件,D8xL11.5mm Aluminum Electrolytic Ca
C2920640 450BXC22MALM12.5X25 7965 0.6344 -25℃~+105℃ 12.5mm 22uF 25mm 450V 5mm ±20% 插件,D12.5xL25mm Aluminum Electrolytic Capacitors - Lea
C53446704 JVL450V2R2M6X10 7358 0.111 SMD,D6.3xL10.5mm Aluminum Electrolytic Capacitors - SMD ROHS
C711604 ECG2WM220W20OTBO 5729 0.2282 12.5mm 20mm 22uF 450V 5mm 8000hrs@105℃ ±20% 插件,D12.5xL20mm Aluminum Electrolytic Capacitors - L
C882073 ECH2WM2R2E12OTZO 5416 0.0436 -40℃~+105℃ 12000hrs@105℃ 12mm 2.2uF 450V 6.3mm ±20% 插件,D6.3xL12mm Aluminum Electrolytic Capacit
FR107
62
C18199114 FR107W 911626 0.0101 
C963379 FR107 283562 0.0095 -55℃~+150℃ 1.3V@1A 1A 1kV 25A 500ns 5uA@1kV SOD-123 Fast Recovery / High Efficiency Diodes ROHS
C2902909 FR107 F7 278274 0.0064 -55℃~+150℃ 1 Independent 1.3V@1A 1A 1kV 1uA@1000V 30A 500ns SOD-123FL Fast Recovery / High Effi
C122857 FR107W 212362 0.0131 -55℃~+150℃ 1 Independent 1.3V@1A 1A 1kV 500ns 5uA@1kV SOD-123F Fast Recovery / High Efficiency 
C3018495 FR107W 175020 0.0088 -55℃~+150℃ 1 Independent 1.3V@1A 1A 1kV 500ns 5uA@1kV SOD-123 Fast Recovery / High Efficiency D
C2760867 FR107 128006 0.0102 -55℃~+150℃ 1 Independent 1.3V@1A 1A 1kV 500ns 5uA@1kV SOD-123FL Fast Recovery / High Efficiency
C489136 FR107(RS1M) 113688 0.013 1 Independent 1.3V@1A 1A 1kV 30A 500ns 5uA DO-214AC(SMA) Fast Recovery / High Efficiency Diodes
C54795808 FR107WS 109427 0.04 SOD-323 Fast Recovery / High Efficiency Diodes ROHS
C108820 FR107W 107620 0.0091 -55℃~+150℃ 1 Independent 1.3V@1A 1A 1kV 30A 500ns 5uA@1kV SOD-123F Fast Recovery / High Efficie
C35253 FR107 104330 0.0196 -65℃~+150℃ 1.3V@1A 1A 1kV 500ns 5uA DO-41 Fast Recovery / High Efficiency Diodes ROHS
C358485 FR107W 99004 0.0073 -55℃~+150℃ 1 Independent 1.3V@1A 1A 1kV 30A 500ns 5uA@1kV SOD-123FL Fast Recovery / High Effici
C511885 FR107 86737 0.015 -55℃~+150℃ 1.3V@1A 1A 1kV 30A 500ns 5uA@1kV SOD-123FL Fast Recovery / High Efficiency Diodes RO
2.2uF%20400V
100
C112479 EGW2GM2R2E09OT 180335 0.035 10000hrs@105℃ 2.2uF 2.5mm 400V 6.3mm 9mm ±20% 插件,D6.3xL9mm Aluminum Electrolytic Capacitors - L
C106587 ERK2GM220G16OT 64685 0.154 10mm 16mm 2000hrs@105℃ 22uF 400V 5mm ±20% 插件,D10xL16mm Aluminum Electrolytic Capacitors - Leade
C3345109 HU2G2R2M0610 62080 0.0722 
C112480 EGW2GM2R2E12OT 59829 0.0377 10000hrs@105℃ 12mm 2.2uF 2.5mm 400V 6.3mm ±20% 插件,D6.3xL12mm Aluminum Electrolytic Capacitors -
C51904441 ERG400V22M10X17 51021 0.163 -25℃~+105℃ 10mm 17mm 22uF 400V 7.8Ω@100KHz ±20% 插件,D10xL17mm Aluminum Electrolytic Capacitors -
C160188 ERH2GM820L25OT 22143 0.5475 16mm 25mm 3000hrs@105℃ 400V 7.5mm 82uF ±20% 插件,D16xL25mm Aluminum Electrolytic Capacitors - Lea
C88778 400BXC22MEFC12.5X20 18329 0.418 -25℃~+105℃ 12.5mm 12000hrs@105℃ 20mm 22uF 400V 5mm ±20% 插件,D12.5xL20mm Aluminum Electrolytic Ca
C46108 KM226M400J20RR0VH2FP0 16283 0.1946 13mm 2000hrs@105℃ 20mm 22uF 400V 5mm ±20% 插件,D13xL20mm Aluminum Electrolytic Capacitors - Leade
C357599 RC400M2R2LO6.3*12TH-2A1E 15885 0.0571 -40℃~+105℃ 12mm 2.2uF 2.5mm 3000hrs@105℃ 400V 6.3mm ±20% 插件,D6.3xL12mm Aluminum Electrolytic Ca
C117516 ERK2G9220F16OT 15727 0.1295 -40%~0% 16mm 2000hrs@105℃ 200mA@100kHz 22uF 3.5mm 400V 8mm 插件,D8xL16mm Aluminum Electrolytic Ca
C49256829 ERA400V22M10X17 14901 0.2054 
C106366 EGS2GM2R2F12OT 14344 0.0353 105mA@100kHz 12mm 2.2uF 3.5mm 400V 6000hrs@105℃ 8mm ±20% 插件,D8xL12mm Aluminum Electrolytic Capa
300V%20fuse
100
C354900 2010T1A250V 67507 0.0366 -55℃~+125℃ 1A 300V 4mm 5.08mm 8.5mm 8.5mm Square Fuse 插件,P=5.08mm Disposable fuses ROHS
C354906 2010T5A250V 52196 0.0299 -55℃~+125℃ 130A@250VAC 300V 4mm 5.08mm 5A 8.5mm 8.5mm Square Fuse 插件,P=5.08mm Disposable fuses 
C312029 SQT2.00M 50692 0.0561 -55℃~+125℃ 100A@300VAC 2A 300V 300V 4mm 5.08mm 7.7mm 8.4mm Square Fuse 插件,P=5.08mm Disposable f
C312031 SQT3.15M 38292 0.0527 -55℃~+125℃ 100A@300VAC 250V 3.15A 300V 4mm 5.08mm 7.7mm 8.4mm Square Fuse 插件,P=5.08mm Disposabl
C2762427 SST1500 26753 0.0694 -55℃~+125℃ 2.5mm 300V 300V 50A@300VAC 55250 5A 6.1mm Surface Mount Fuse 2410 Disposable fuses R
C354905 2010T4A250V 25480 0.0386 -55℃~+125℃ 130A@250VAC 300V 4A 4mm 5.08mm 8.5mm 8.5mm Square Fuse 插件,P=5.08mm Disposable fuses 
C354903 2010T2.5A250V 21953 0.031 -55℃~+125℃ 2.5A 300V 4mm 5.08mm 8.5mm 8.5mm Square Fuse 插件,P=5.08mm Disposable fuses ROHS
C2840858 2010T315mA250V 21722 0.0768 -55℃~+125℃ 130A@250VAC 300V 315mA 4mm 5.08mm 8.5mm 8.5mm Square Fuse 插件,P=5.08mm Disposable fus
C2762423 SST1200 19056 0.0653 -55℃~+125℃ 12150 2.5mm 2A 300V 300V 50A@300VAC 6.1mm Surface Mount Fuse 2410 Disposable fuses R
C2762420 SST1100 10693 0.0728 -55℃~+125℃ 1A 2.5mm 300V 300V 3690 50A@300VAC 6.1mm Surface Mount Fuse 2410 Disposable fuses RO
C49269485 BSMD2410C-1100T 9233 0.0691 
C49328462 BSMD2410C-1700T 8591 0.0691 
1mH
100
C7950 LM358DR2G 1398416 0.055 -16V~16V 0℃~+70℃ 10pA/℃ 10uV/℃ 150nA 2 32V 3V~32V 40mA 5nA 700uA 70dB 7mV SOIC-8 Operational Am
C7420375 SM712 536327 0.0727 -55℃~+125℃ 12A 16V、26V 1uA、2uA 2 300W 7.5V、13.5V 75pF 7V、12V Bidirectional ESD IEC 61000-4-2、IE
C7420376 SRV05-4 480163 0.0853 -55℃~+150℃ 15V 1pF 4A 5V 5uA 6V 80W ESD Four channels IEC 61000-4-2、IEC 61000-4-5 Unidirectiona
C2443373 PESD24VF1BLYL 455702 0.0386 -55℃~+150℃ 0.3pF 1 17V 1A@8/20us 1nA 24V 28V Bidirectional ESD IEC 61000-4-2 DFN1006-2 ESD and 
C558418 SRV05-4 450938 0.0268 -55℃~+125℃ 0.3pF、0.8pF 20V 3A 500nA 5V 60W 6V ESD Four channels IEC 61000-4-2、IEC 61000-4-5、IEC
C314264 PESD5V0S1BBN 441741 0.0263 15V 200nA 5A 5V 6V 75W@8/20us 8pF Bidirectional ESD IEC 61000-4-2、IEC 61000-4-5、IEC 61000-4-4 S
C362273 LMV321-TR 413578 0.1013 -1.05V~2.75V -40℃~+125℃ 1 1MHz 1pA 1pA 2.1V~5.5V 2.7uV/℃ 27nV/√Hz@1kHz 3.5mV 40uA 600V/ms 7.5V 
C552545 PESD4V0Y1BSFYL 397011 0.05 -40℃~+125℃ 0.24pF 1 3.7V 4.2V 4V 50nA Bidirectional ESD IEC 61000-4-2 DSN0603-2 ESD and Surge P
C478203 PESD5V0C1USFYL 384662 0.0271 -40℃~+125℃ 0.45pF 1 3V 5.5V 50nA 5V 9A@8/20us ESD IEC 61000-4-2 Unidirectional DFN0603-2 ESD an
C18723612 LM321DTR(XBLW) 373879 0.0266 -40℃~+85℃ 1 100uA 1MHz 2mV 3V~32V 3nA 400V/ms 40mA 45nA 90dB SOT-23-5 Operational Amplifier ROH
C18229 LM2904DR2G 356209 0.0661 -16V~16V -40℃~+105℃ 1.5mA 10pA/℃ 2 2mV 32V 3V~32V 40mA 45nA 50nA 70dB 7uV/℃ SOIC-8 Operational 
C70371 PESD3V3S1UL,315 300133 0.035 -65℃~+150℃ 1 150W 15A@8/20us 207pF 20V 3.3V 5.2V 700nA ESD IEC 61000-4-2、IEC 61000-4-5 Unidirec
```

</details>

### 20. agent

<details>
<summary>Call: exec await eval(load(''))(`sed -n '757,806p;959,982p;1377,1424p' pi.txt; sed -i 's/a\\[:12\\]/a[:5]/' ...</summary>

`input`:

```
await eval(load(''))(`sed -n '757,806p;959,982p;1377,1424p' pi.txt; sed -i 's/a\\[:12\\]/a[:5]/' q.py; .venv/bin/python q.py '102K%20inductor' '1mH%20power%20inductor' 'ES1J' 'US1M' 'STTH1' 'SQT0' 'SST1100' 'SM4007' 'SM516'`)
```

</details>

<details>
<summary>Output: exec (179 lines)</summary>

```
Script completed
Wall time 0.9 seconds
Output:

                                                                             See Note A

DRAIN Pin                                                                                        LNK3202                             98
Supply Current                                                FEEDBACK Open
                                                                 (MOSFET                         LNK3204                             113
                                              IS2                                                                                                                   mA
                                                                 Switching)                      LNK3205                             141
                                                               See Notes A, B
                                                                                                 LNK3206                             165

                                                                                  VBP = 0 V
                                             ICH1                                                                       -11           -7           -3
BYPASS Pin                                                                        TJ = 25 °C
                                                                                                                                                                mA
Charge Current                                                                    VBP = 4 V
                                             ICH2                                                                      -7.5           -5          -2.5
                                                                                  TJ = 25 °C




                                                                                                                                                                     11
www.power.com                                                                                                                                                  Rev. E 11/16

          LNK3202/3204-6

                                                     Conditions
                                           SOURCE = 0 V; TJ = -40 to 125 °C
           Parameter         Symbol                 See Figure 10              Min    Typ    Max        Units
                                             (Unless Otherwise Specified)

 Control Functions (cont.)

 BYPASS Pin Voltage             VBP                                            4.7    5.0    5.2          V

 BYPASS Pin Shutdown
                               IBP(SD)                  TJ = 25 °C                     6      8           mA
 Threshold Current

 BYPASS Pin
                             VBP(SHUNT)                 IBP = 2 mA             4.95   5.2    5.45         V
 Shunt Voltage

 BYPASS Pin
                               VBP(H)                                          0.37   0.47   0.57         V
 Voltage Hysteresis

 BYPASS Pin
                               IBP(SC)                  See Note C             55                         mA
 Supply Current
 Circuit Protection
                                                                                                                13
www.power.com                                                                                              Rev. E 11/16

          LNK3202/3204-6

Notes:
A. Total current consumption is the sum of IS1 and IDSS when FEEDBACK pin voltage is = 2.1 V (MOSFET not switching) and the sum of IS2 and
     IDSS when FEEDBACK pin is shorted to SOURCE (MOSFET switching).
B. Since the output MOSFET is switching, it is difficult to isolate the switching current from the supply current at the DRAIN. An alternative is
     to measure the BYPASS pin current at 5.1 V.
C. This current is only intended to supply an optional optocoupler connected between the BYPASS and FEEDBACK pins and not any other
     external circuitry.
D. For current limit at other di/dt values, refer to Figures 21 and 22.
E. This parameter is guaranteed by design.
F. This parameter is derived from characterization.
G. Auto-restart on time has the same temperature characteristics as the oscillator (inversely proportional to frequency).
H. The BP/M capacitor value tolerance should be equal or better than indicated below across the ambient temperature range of the target
     application.
I. Measured using circuit in Figure 13 with 50 W drain pull-up. The width of the drain pulse is measured as the time from VFALL = 42 V to
     VRISE = 40 V (VDR = 50 V), for LNK3206/05/04 and as the time from VFALL = 32 V to VRISE = 30 V on rising edge (VDR = 35 V), for LNK3202.


                                                                           Tolerance Relative to
                                       Nominal BP/M Pin                   Minimal Capacitor Value
                                        Capacitor Value
                                                         SO-8C (D Package)
                                                              0.10 (0.004) C A-B 2X
                                                 2                                                                                   DETAIL A
                           4     B
                                      4.90 (0.193) BSC


                                         A           4
                                                                 D
                                     8               5

                                                                                                                                             GAUGE
                                                                                                                                             PLANE
                                                                                         SEATING
                                                                                         PLANE
            2 3.90 (0.154) BSC                               6.00 (0.236) BSC                                                        o
                                                                                                 C                               0-8
                                                                                                                                  0.25 (0.010)
                                                                                                1.04 (0.041) REF
                                                                                                                                  BSC
       0.10 (0.004) C D
                                                                                                     0.40 (0.016)
  2X                                 1
                      Pin 1 ID                       4                  0.20 (0.008) C               1.27 (0.050)
           1.27 (0.050) BSC                                        2X
                                                               7X 0.31 - 0.51 (0.012 - 0.020)
                                                                  0.25 (0.010) M C A-B D

       1.35 (0.053)                1.25 - 1.65
       1.75 (0.069)                                                                                                             DETAIL A
                                 (0.049 - 0.065)

    0.10 (0.004)                                                     0.10 (0.004) C              H
    0.25 (0.010)                                                7X
                                                                     SEATING PLANE

                                                                 C                                      0.17 (0.007)
                                                                                                        0.25 (0.010)



         Reference
         Solder Pad                                      +
         Dimensions
                                                                                Notes:
                                                                                1. JEDEC reference: MS-012.
                           2.00 (0.079)              4.90 (0.193)               2. Package outline exclusive of mold flash and metal burr.
                                                                                3. Package outline inclusive of plating thickness.
US1M
100
C412437 US1M 1712433 0.0134 -55℃~+150℃ 1 Independent 1.65V@1A 1A 1kV 30A 5uA@1kV 75ns SMA Fast Recovery / High Efficiency D
C18199123 US1MW 564700 0.0118 
C64877 US1MF 460743 0.0152 -55℃~+150℃ 1 Independent 1.65V@1A 1A 1kV 5mA 75ns SMAF Fast Recovery / High Efficiency Diodes R
C116132 US1MW 345913 0.0129 -55℃~+150℃ 1 Independent 1.65V@1A 1A 1kV 30A 5uA@1kV 75ns SOD-123FL Fast Recovery / High Effici
C7420317 US1M 241000 0.0139 -55℃~+150℃ 1 Independent 1.7V@1A 1A 1kV 2uA@1000V 30A 75ns SMA(DO-214AC) Fast Recovery / High E
ES1J
100
C412438 ES1J 469416 0.0127 -55℃~+150℃ 1 Independent 1.7V@1A 1A 35ns 5uA@600V 600V SMA Fast Recovery / High Efficiency Diod
C18199159 ES1J 384494 0.014 
C908655 ES1J 329770 0.0119 -65℃~+150℃ 1 Independent 1.7V@1A 1.7uA 1A 35ns 600V SMA(DO-214AC) Fast Recovery / High Efficien
C108815 ES1JW 226512 0.0112 -55℃~+150℃ 1 Independent 1.68V@1A 1A 30A 35ns 5uA@600V 600V SOD-123F Fast Recovery / High Effic
C18199137 ES1JW 210091 0.0109 
1mH%20power%20inductor
100
C41408560 ZECD43-102K 106642 0.0404 
C467163 SMNR8040-102MT 45749 0.1212 1mH 3.64Ω 400mA 400mA Magnetic Shielded Inductor ±20% SMD,8x8mm Power Inductors ROHS
C27237 PK0608-102MB 45413 0.0622 1mH 200mA 3.2Ω Unshielded Inductor ±20% 插件,D7.5xL11mm Power Inductors ROHS
C364093 SLP0810R-102MTT 38970 0.0999 1.8Ω 1mH 500mA Drum-core inductor ±20% 插件,D8.5xL12mm Power Inductors ROHS
C492286 CD43YP0403-102M 33487 0.0494 140mA 15.6Ω 1mH Unshielded Inductor ±20% SMD,4.5x4mm Power Inductors ROHS
SQT0
0
SM516
2
C5455767 SM516 4994 0.1066 
C5357757 SM51625EL 772 3.41 -40℃~+85℃ 10/100/1000 Base-T 10uH 1:1 Single port SMD-24P,17.6x12.2mm Pulse Transformers(LAN) R
SST1100
1
C2762420 SST1100 10693 0.0728 -55℃~+125℃ 1A 2.5mm 300V 300V 3690 50A@300VAC 6.1mm Surface Mount Fuse 2410 Disposable fuses RO
SM4007
14
C64898 SM4007PL 2799613 0.0084 -55℃~+150℃ 1.1V@1A 10uA@1kV 1A 1kV 25A Independent SOD-123FL Diodes - General Purpose ROHS
C426570 SM4007PL A7 181600 0.0108 -50℃~+175℃ 1 Independent 1.1V@1A 1A 1kV 30A 5uA@1kV SOD-123FL Diodes - General Purpose ROHS
C3008060 SM4007PL 113974 0.0075 -55℃~+150℃ 1 Independent 10uA@1kV 1A 1V@1A 1kV SOD-123FL Diodes - General Purpose ROHS
C53664486 SM4007PL 20465 0.01 SOD-123FL Diodes - General Purpose ROHS
C2916249 SM4007PL A7 46MIL 14860 0.008 -55℃~+150℃ 1.1V@1A 10uA@1kV 1kV 25A 900mA Independent SOD-123FL Diodes - General Purpose ROHS
STTH1
86
C2971307 STTH1R06 40000 0.1268 1.7V@1A 1A 1uA 25A 45ns 600V DO-41 Fast Recovery / High Efficiency Diodes ROHS
C5563725 STTH112A-FS 23085 0.0516 
C131297 STTH112A 22393 0.2749 1 Independent 1.2kV 1.9V@1A 18A 1A 5uA@1.2kV 75ns SMA Fast Recovery / High Efficiency Diodes RO
C52532 STTH1L06U 21437 0.0691 -40℃~+175℃ 1 Independent 1.4V@1A 1A 1uA@600V 20A 45ns 600V SMB Fast Recovery / High Efficiency 
C56792 STTH112U 14269 0.2259 1 Independent 1.2kV 1.9V@1A 18A 1A 5uA@1.2kV 75ns SMB Fast Recovery / High Efficiency Diodes RO
102K%20inductor
100
C41408560 ZECD43-102K 106642 0.0404 
C2943380 AL0512-102K-LF 38325 0.0697 0.6mm 1mH 250mA 50@0.252MHz 7.5Ω Color Band Inductor ±10% 插件,D5xL12mm Color Ring Inductors / Th
C71586 LGA0510-102KP52E 26516 0.0402 100mA 14Ω 1mH Color Band Inductor ±10% 插件,D5xL10.5mm Color Ring Inductors / Through Hole Induct
C2681897 AL0510-102K LSBD 22545 0.04 
C967672 AL0510-102K 15038 0.04 0.1mm 10Ω 1mH 30@0.796MHz Color Band Inductor ±10% 插件 Color Ring Inductors / Through Hole Induc
```

</details>

### 21. agent

I’ve selected a high-side buck with an optocoupler sensing the 5 V output directly. That keeps neutral tied to 0 V and avoids relying on matching diode drops for regulation. I’m checking the surge path, fuse coordination, and component ratings against supplier data.

<details>
<summary>Call: exec await eval(load(''))(`.venv/bin/python q.py '100mA%20300V%20fuse' '160mA%20250V%20fuse' '100mA%20...</summary>

`input`:

```
await eval(load(''))(`.venv/bin/python q.py '100mA%20300V%20fuse' '160mA%20250V%20fuse' '100mA%20277V' '100mA%20350V' 'fusible%20330' 'wirewound%20330' 'ULW2' 'AC03' '100mA%20250V%20fuse' 'EL357N-G' 'TL431B'`)
```

</details>

<details>
<summary>Output: exec (62 lines)</summary>

```
Script completed
Wall time 1.3 seconds
Output:

ULW2
0
EL357N-G
7
C42379244 EL357N(C)(TA)-G 622047 0.0605 
C42381015 EL357N(B)(TA)-G 609478 0.0589 
C42385002 EL357N(D)(TA)-G 95531 0.0736 
C42385003 EL357N(C)(TA)-VG 41348 0.0728 
C359074 EL357N(A)(TA)-VG 30544 0.124 -55℃~+110℃ 1 1.2V 100mV@20mA,1mA 200mW 3.75kV 3us 4us 50% 50mA 50mA 600% 6V 80V DC Phototransis
100mA%20250V%20fuse
15
C49166734 H250-100 18984 0.0766 插件,P=5.1mm Resettable Fuses ROHS
C245067 0216.100MXEP 7596 0.618 -55℃~+125℃ 0.0045 1.5kA@250VAC 100mA 21.5mm 250V 5.6mm Ceramic Tube Fuse 插件,D5.6xL21.5mm Dispos
C2680605 JK250-050U 5156 0.0404 -40℃~+85℃ 100mA 1W 250V 25Ω 2s 3A 50mA 50Ω 7.4mm 插件,P=5.1mm Resettable Fuses ROHS
C151081 0216.100MXP 5105 0.4787 -55℃~+125℃ 0.0045 1.5kA 100mA 20mm 250V 5.2mm Ceramic Tube Fuse D5.2xL20mm Disposable fuses ROH
C434888 RL250-050 2325 0.1315 1.5s 100mA 1W 20Ω 250V 3A 50mA 90Ω 插件,P=5.1mm Resettable Fuses ROHS
100mA%20277V
0
AC03
54
C7587899 LMD3526T261-OAC03 5440 0.4393 
C720473 TS-1086E-AC03526 5045 0.064 -30℃~+80℃ 1.82mm 12V 2.6N 3.5mm 4.6mm 50,000 cycles 50mA Black Rectangular Button SMD(SMT) Tab 
C53446621 LMA2718T381-OAC03 4996 0.2412 SMD-4P,2.8x1.9mm MEMS Microphones ROHS
C443519 49SAC036862020100 4500 0.1012 -40℃~+85℃ 100Ω 20pF 3.6864MHz Through Hole Crystal Oscillator ±20ppm ±30ppm HC-49S Crystals ROH
C41347996 LMA3729T381-OAC03 2811 0.2839 
fusible%20330
0
100mA%20300V%20fuse
1
C840527 TBU-CA065-100-WH 5553 1.4769 -55℃~+125℃ 0.9mm 1 100mA~200mA 13.2Ω 20V 300V 4mm 6.5mm Surface Mount SMD,6.5x4mm Surge Protect
wirewound%20330
96
C136221 NLCV32T-330K-PF 15034 0.0525 1.1Ω 240mA 33uH Wirewound Inductor ±10% 1210 Power Inductors ROHS
C250140 NLCV25T-330K-PF 8001 0.0641 120mA 33uH 4.2Ω Wirewound Inductor ±10% 1008 Power Inductors ROHS
C127811 SWRH1207B-330MT 3921 0.4918 33uH 3A 65mΩ ±20% SMD,12.5x12.5mm Power Inductors ROHS
C52268677 RXM0309-0R33J 2450 0.0179 -55℃~+275℃ 330mΩ Wirewound Resistor ±5% MELF-0309 Chip Resistor - Surface Mount ROHS
C53430498 HW2012K330LDF 2100 0.0387 0805 Power Inductors ROHS
160mA%20250V%20fuse
14
C49166732 H250-080 12889 0.0671 
C369127 JK250-080U 12527 0.053 -40℃~+85℃ 12Ω 160mA 1W 22Ω 250V 3A 500ms 7.4mm 80mA 插件,P=5.1mm Resettable Fuses ROHS
C21032 RL250-080 5174 0.1228 12Ω 160mA 1W 250V 33Ω 3A 500ms 80mA 插件,P=5.1mm Resettable Fuses ROHS
C268759 BK250-080-DZ 2435 0.1227 -40℃~+85℃ 10Ω 160mA 1W 22Ω 250V 3A 80mA 插件,P=5.1mm Resettable Fuses ROHS
C135436 A250-080 2358 0.0789 -40℃~+85℃ 12Ω 160mA 1W 250V 33Ω 3A 3s 80mA 插件,P=5.1mm Resettable Fuses ROHS
100mA%20350V
33
C183798 EL852S(TA) 18291 0.3051 -55℃~+100℃ 1 1.2V 1.2V@20mA,100mA 1000% 15000% 350V 5.8mA 5kV 9V Phototransistor SMD-4P Transis
C329178 EL452(TA)-G 7592 0.2679 -55℃~+110℃ 1 1.2V 1.2V@100mA,20mA 10us@20mA,100Ω 150mA 3.75kV 350V 80us@20mA,100Ω DC Darlington
C889720 NSD350HT1G 6002 0.0927 -55℃~+150℃@(Tj) 1.1V@100mA 12A 200mA 250mW 350V 55ns 5uA@350V Independent SOD-323 Switching Dio
C22390125 AT852-CuH-S 4864 0.2421 
C41425710 BL452 4336 0.2597 
TL431B
64
C54830630 TL431B 40352 0.0522 -20℃~+70℃@(Ta) 150mA 1uA 2.5V~36V 2.5V~36V 250uA Adjustable Parallel ±0.3% SOT-23 Voltage Refer
C190245 TL431BQDBZR 26738 0.1205 -40℃~+125℃ 100mA 1mA 2.495V~36V 2.5V~36V Adjustable Parallel ±0.5% SOT-23-3 Voltage Reference R
C78611 TL431BQDBZR,215 14880 0.1222 -40℃~+125℃@(Ta) 100mA 2.495V~36V 2.495V~36V 400uA Adjustable Parallel ±0.5% SOT-23 Voltage Refe
C2863852 TL431BIPK 11775 0.2194 -40℃~+85℃@(Ta) 100mA 2.495V~36V 2.5V~36V 400uA 4uA Adjustable Parallel ±0.5% SOT-89-3 Voltage R
C97757 TL431BMFDT,215 10611 0.3934 -40℃~+125℃@(Ta) 100mA 2.495V~36V 2.495V~36V 2uA 400uA Adjustable Parallel ±0.5% SOT-23 Voltage 
```

</details>

### 22. agent

<details>
<summary>Call: exec await eval(load(''))(`.venv/bin/python q.py RXF FRN02 '100%20fusible' 'fusible%20resistor' 'RXM03...</summary>

`input`:

```
await eval(load(''))(`.venv/bin/python q.py RXF FRN02 '100%20fusible' 'fusible%20resistor' 'RXM0309-100' '330R%202W' '1uF%20630V%202225' '1uF%20450V%20SMD' '330uF%2016V%20solid' 'LNK3202' '1.5mH%20power%20inductor' 'fuse%20277V%20250mA'`)
```

</details>

<details>
<summary>Output: exec (52 lines)</summary>

```
Script completed
Wall time 1.3 seconds
Output:

RXM0309-100
2
C52268787 RXM0309-100RJ 2585 0.0178 -55℃~+275℃ 100Ω Wirewound Resistor ±5% MELF-0309 Chip Resistor - Surface Mount ROHS
C52268784 RXM0309-30RJ 534 0.0181 -55℃~+275℃ 30Ω Wirewound Resistor ±5% MELF-0309 Chip Resistor - Surface Mount ROHS
100%20fusible
0
fusible%20resistor
0
FRN02
0
1uF%20630V%202225
1
C42395912 FS56X105K631EGG 15 0.7364 1uF 630V X7R ±10% 2225 Multilayer Ceramic Capacitors MLCC - SMD/SMT ROHS
1uF%20450V%20SMD
5
C342290 C5750X7T2W105KT000N 2038 2.1505 1uF 450V X7T ±10% 2220 Multilayer Ceramic Capacitors MLCC - SMD/SMT ROHS
C694527 CGA9P4X7T2W105KT0Y0S 296 1.0425 1uF 450V ±10% 2220 Multilayer Ceramic Capacitors MLCC - SMD/SMT ROHS
C5119323 GC355XD7LP105KX17L 100 1.4366 1uF 450V X7T ±10% 2220 Multilayer Ceramic Capacitors MLCC - SMD/SMT ROHS
C2991901 C2220X105K451T 28 1.0786 1uF 450V X7R 2220 Multilayer Ceramic Capacitors MLCC - SMD/SMT ROHS
C5718622 GR355XD7LP105KW05L 7 1.9181 
330R%202W
13
C5721140 RC2512FK-7W330RL 7467 0.0858 
C173086 MFR2WSFTE73-330R 4140 0.0691 -55℃~+155℃ 2W 330Ω Metal Film Resistor ±1% ±50ppm/℃ 插件,D4.5xL11.5mm Through Hole Resistors ROHS
C49254404 CLHP12JN330RB 3997 0.052 
C20164491 RC2512JK-7W330RL 3321 0.0771 
C7084165 SR2512JK-7W330RL 3048 0.1423 -55℃~+155℃ 2W 330Ω Thick Film Resistor ±100ppm/℃ ±5% 2512 Chip Resistor - Surface Mount ROHS
LNK3202
1
C567598 LNK3202D-TL 92 0.6524 -40℃~+125℃@(Tj) 66kHz 69% 725V 80mA Flyback、Buck、Buck-Boost Non-Isolated Over Voltage Protectio
330uF%2016V%20solid
0
RXF
69
C46656393 RXF-1WS-22R-J-0309 23237 0.0217 MELF-0309 Chip Resistor - Surface Mount ROHS
C46656383 RXF-1WX-10R-J-0207 14997 0.0166 
C2997115 RXF21SC68RJ-T72M 6040 0.0453 -55℃~+155℃ 11mm 4.5mm Resistor Fuse 插件,D4.5xL11mm Disposable fuses ROHS
C2149618 RXF-2WS-3.3R-J-T52 5988 0.0317 2W 3.3Ω Wirewound Resistor ±350ppm/℃ ±5% 插件,D5xL12mm Through Hole Resistors ROHS
C2149609 RXF-1WS-2.2R-J-T52 5631 0.0241 1W 2.2Ω Wirewound Resistor ±350ppm/℃ ±5% 插件,D4xL10mm Through Hole Resistors ROHS
1.5mH%20power%20inductor
100
C334245 MPL2012S1R5MHT 3052 0.045 1.5uH 160mΩ 900mA Multilayer inductor ±20% 0805 Power Inductors ROHS
C5374162 SNR.6045.TYD152MT00 2690 0.0806 1.5mH 200mA 240mA 8.45Ω ±20% SMD,6x6mm Power Inductors ROHS
C370040 MPL2520S1R5MHT 2469 0.085 1.5A 1.5uH 70mΩ Multilayer inductor ±20% 1008 Power Inductors ROHS
C168103 FNR6045S152MT 2178 0.0938 1.5mH 240mA 270mA 8.45Ω Magnetic Shielded Inductor ±20% SMD,6x6mm Power Inductors ROHS
C5289410 XRCD43-152K 2033 0.0441 1.5mH 15Ω 50mA Unshielded Inductor ±10% SMD,4x3.2mm Power Inductors ROHS
fuse%20277V%20250mA
0
```

</details>

### 23. agent

<details>
<summary>Call: exec await eval(load(''))(`sed -i 's/a\\[:5\\]/a[:40]/' q.py; .venv/bin/python q.py RXF 'RXF-1WS' |sor...</summary>

`input`:

```
await eval(load(''))(`sed -i 's/a\\[:5\\]/a[:40]/' q.py; .venv/bin/python q.py RXF 'RXF-1WS' |sort -u|grep 'RXF'|head -45; cat >get.py <<'PY'
import requests,sys,re,concurrent.futures,subprocess,os
def get(n):
 try:
  if os.path.exists(n+'.txt'):return
  r=requests.get('https://www.lcsc.com/product-detail/'+n+'.html')
  s=re.search(r'https://datasheet.lcsc.com/datasheet/pdf/\\w+.pdf',r.text)
  if not s:
   r=requests.get('https://www.lcsc.com/datasheet/'+n+'.pdf')
   s=re.search(r'https://datasheet.lcsc.com/datasheet/pdf/\\w+.pdf',r.text)
  url=s[0];print(n,url)
  r=requests.get(url)
  if not r.content.startswith(b'%PDF'):r=requests.get(url+'?productCode='+n)
  open(n+'.pdf','wb').write(r.content)
  subprocess.run(['pdftotext','-layout',n+'.pdf',n+'.txt'],stderr=subprocess.DEVNULL)
 except Exception as e: print(n,e)
with concurrent.futures.ThreadPoolExecutor(8) as ex:list(ex.map(get,sys.argv[1:]))
PY
.venv/bin/python get.py C46656393 C2997115 C467163 C53446704 C112479 C42379244 C190245 C412438 C131297 C2839551 C693448 C7084165; wc -c C*.txt`)
```

</details>

<details>
<summary>Output: exec (62 lines)</summary>

```
Script completed
Wall time 1.5 seconds
Output:

C19189221 RXF-1WS-22R-0309 1448 0.034 -25℃~+155℃ 1W 22Ω 250V Wirewound Resistor ±250ppm/℃ SMD,9.5x4.5mm Chip Resistor - Surface Mount
C19189222 RXF-1WS-0R-0309 2000 0.034 -25℃~+155℃ 0Ω 1W Wirewound Resistor ±5% SMD,9.5x4.5mm Chip Resistor - Surface Mount ROHS
C19189224 RXF-1WS-51R-0309 1420 0.034 -25℃~+155℃ 1W 250V 51Ω Wirewound Resistor ±250ppm/℃ SMD,9.5x4.5mm Chip Resistor - Surface Mount
C19189225 RXF-1WS-20R-0309 960 0.034 -25℃~+155℃ 1W 20Ω 250V Wirewound Resistor ±250ppm/℃ SMD,9.5x4.5mm Chip Resistor - Surface Mount
C19189226 RXF-1WS-0.22R-70mm-B-5-15 820 0.0399 -25℃~+155℃ 1W 220mΩ Fuse Resistor ±250ppm/℃ 插件,D3.5xL9mm Through Hole Resistors ROHS
C19189228 RXF-1WS-10R-34mm-B-4-10 170 0.0399 -25℃~+155℃ 10Ω 1W Fuse Resistor ±250ppm/℃ 插件,D3.5xL9mm Through Hole Resistors ROHS
C19189236 RXF-1WS-10R-70mm-TB 53 0.0399 -25℃~+155℃ 10Ω 1W Fuse Resistor ±250ppm/℃ 插件,D3.5xL9mm Through Hole Resistors ROHS
C19189248 RXF-1WS-15R-60mm-B-4-26 467 0.0399 -25℃~+155℃ 15Ω 1W Fuse Resistor ±250ppm/℃ 插件,D3.5xL9mm Through Hole Resistors ROHS
C19189250 RXF-1WS-22R-70mm-B-5.5-15 185 0.0399 -25℃~+155℃ 1W 22Ω Fuse Resistor ±250ppm/℃ 插件,D3.5xL9mm Through Hole Resistors ROHS
C19189254 RXF-1WS-2.2R-60mm-TB 1147 0.0391 -25℃~+155℃ 1W 2.2Ω Fuse Resistor ±250ppm/℃ 插件,D3.5xL9mm Through Hole Resistors ROHS
C19189264 RXF-1WS-4.7R-45mm-B-4-22 507 0.0399 -25℃~+155℃ 1W 4.7Ω Fuse Resistor ±250ppm/℃ Plugin,D3.5xL9mm Through Hole Resistors ROHS
C19189279 RXF-2WS-22R-70mm-TB-LS5.0 2733 0.0491 -25℃~+155℃ 22Ω 2W Fuse Resistor ±250ppm/℃ 插件,D4.5xL11mm Through Hole Resistors ROHS
C19189297 RXF-0.5W-10R-70mm-TB-LS5.0 2245 0.0399 -25℃~+155℃ 10Ω 500mW Fuse Resistor ±250ppm/℃ 插件,D3.5xL9mm Through Hole Resistors ROHS
C2149596 RXF-1/4W-3.9R-J-T52 3000 0.0241 250mW 3.9Ω Wirewound Resistor ±350ppm/℃ ±5% 插件,D3xL7mm Through Hole Resistors ROHS
C2149598 RXF-1/2WS-3.9R-J-T52 1040 0.0255 3.9Ω 500mW Wirewound Resistor ±350ppm/℃ ±5% 插件,D3xL7mm Through Hole Resistors ROHS
C2149601 RXF-1/2W-5.1R-J-T52 1000 0.0241 5.1Ω 500mW Wirewound Resistor ±350ppm/℃ ±5% 插件,D4xL10mm Through Hole Resistors ROHS
C2149604 RXF-1/2W-22R-J-T52 935 0.0241 22Ω 500mW Wirewound Resistor ±350ppm/℃ ±5% 插件,D4xL10mm Through Hole Resistors ROHS
C2149605 RXF-1WS-10R-J-T52 4277 0.0279 10Ω 1W Wirewound Resistor ±350ppm/℃ ±5% 插件,D4xL10mm Through Hole Resistors ROHS
C2149606 RXF-1WS-3.3R-J-T52 1075 0.0258 1W 3.3Ω Wirewound Resistor ±350ppm/℃ ±5% 插件,D4xL10mm Through Hole Resistors ROHS
C2149607 RXF-1WS-5.1R-J-T52 191 0.0268 1W 5.1Ω Wirewound Resistor ±350ppm/℃ ±5% 插件,D4xL10mm Through Hole Resistors ROHS
C2149608 RXF-1WS-4.7R-J-T52 1304 0.0255 1W 4.7Ω Wirewound Resistor ±350ppm/℃ ±5% 插件,D4xL10mm Through Hole Resistors ROHS
C2149609 RXF-1WS-2.2R-J-T52 5631 0.0241 1W 2.2Ω Wirewound Resistor ±350ppm/℃ ±5% 插件,D4xL10mm Through Hole Resistors ROHS
C2149610 RXF-1WS-22R-J-T52 1861 0.0258 1W 22Ω Wirewound Resistor ±350ppm/℃ ±5% 插件,D4xL10mm Through Hole Resistors ROHS
C2149611 RXF-1W-10R-J-T52 908 0.0284 10Ω 1W Wirewound Resistor ±350ppm/℃ ±5% 插件,D5xL12mm Through Hole Resistors ROHS
C2149615 RXF-1W-2.2R-J-T52 980 0.0314 1W 2.2Ω Wirewound Resistor ±350ppm/℃ ±5% 插件,D5xL12mm Through Hole Resistors ROHS
C2149616 RXF-1W-22R-J-T52 3354 0.0315 1W 22Ω Wirewound Resistor ±350ppm/℃ ±5% 插件,D5xL12mm Through Hole Resistors ROHS
C2149617 RXF-2WS-10R-J-T52 1415 0.0323 10Ω 2W Wirewound Resistor ±350ppm/℃ ±5% 插件,D5xL12mm Through Hole Resistors ROHS
C2149618 RXF-2WS-3.3R-J-T52 5988 0.0317 2W 3.3Ω Wirewound Resistor ±350ppm/℃ ±5% 插件,D5xL12mm Through Hole Resistors ROHS
C2149619 RXF-2WS-5.1R-J-T52 2047 0.0335 2W 5.1Ω Wirewound Resistor ±350ppm/℃ ±5% 插件,D5xL12mm Through Hole Resistors ROHS
C2149620 RXF-2WS-4.7R-J-T52 1535 0.03 2W 4.7Ω Wirewound Resistor ±350ppm/℃ ±5% 插件,D5xL12mm Through Hole Resistors ROHS
C2149622 RXF-2WS-22R-J-T52 890 0.03 22Ω 2W Wirewound Resistor ±350ppm/℃ ±5% 插件,D5xL12mm Through Hole Resistors ROHS
C2149623 RXF-2W-10R-J-T72 4819 0.0446 10Ω 2W Wirewound Resistor ±350ppm/℃ ±5% 插件,D6xL16mm Through Hole Resistors ROHS
C2149625 RXF-2W-5.10R-J-T63 1001 0.0414 2W 5.1Ω Wirewound Resistor ±350ppm/℃ ±5% 插件,D6xL16mm Through Hole Resistors ROHS
C2149627 RXF-2W-2.2R-J-T52 940 0.0358 2.2Ω 2W Wirewound Resistor ±350ppm/℃ ±5% 插件,D6xL16mm Through Hole Resistors ROHS
C2149628 RXF-2W-22R-J-T63 1011 0.0361 22Ω 2W Wirewound Resistor ±350ppm/℃ ±5% 插件,D6xL16mm Through Hole Resistors ROHS
C2997115 RXF21SC68RJ-T72M 6040 0.0453 -55℃~+155℃ 11mm 4.5mm Resistor Fuse 插件,D4.5xL11mm Disposable fuses ROHS
C46656377 RXF-1WX-1R-J-0207 2304 0.0147 -55℃~+155℃ 1W 1Ω Wirewound Resistor ±5% MELF-0207 Chip Resistor - Surface Mount ROHS
C46656383 RXF-1WX-10R-J-0207 14997 0.0166 
C46656384 RXF-1WS-1R-J-0309 2442 0.0197 
C46656385 RXF-1WS-2.2R-J-0309 394 0.0197 
C46656388 RXF-1WS-5.1R-J-0309 2472 0.0202 MELF-0309 Chip Resistor - Surface Mount ROHS
C46656389 RXF-1WS-6.8R-J-0309 300 0.0204 MELF-0309 Chip Resistor - Surface Mount ROHS
C46656390 RXF-1WS-10R-J-0309 2539 0.0202 
C46656391 RXF-1WS-15R-J-0309 2511 0.0202 
C46656392 RXF-1WS-20R-J-0309 4829 0.0207 MELF-0309 Chip Resistor - Surface Mount ROHS
C190245 'NoneType' object is not subscriptable
C112479 'NoneType' object is not subscriptable
C53446704 'NoneType' object is not subscriptable
C42379244 'NoneType' object is not subscriptable
C2997115 'NoneType' object is not subscriptable
C412438 'NoneType' object is not subscriptable
C467163 'NoneType' object is not subscriptable
C131297 'NoneType' object is not subscriptable
C7084165 'NoneType' object is not subscriptable
C2839551 'NoneType' object is not subscriptable
C693448 'NoneType' object is not subscriptable
C46656393 'NoneType' object is not subscriptable
wc: 'C*.txt': No such file or directory
```

</details>

### 24. agent

<details>
<summary>Call: exec await eval(load(''))(`for n in C2997115 C467163 C42379244 C412438; do for url in "https://www.lcs...</summary>

`input`:

```
await eval(load(''))(`for n in C2997115 C467163 C42379244 C412438; do for url in "https://www.lcsc.com/product-detail/$n.html" "https://www.lcsc.com/datasheet/$n.pdf" "https://datasheet.lcsc.com/lcsc/$n.pdf" "https://wmsc.lcsc.com/ftps/wm/product/detail?productCode=$n"; do curl -Ls "$url" >/tmp/$n;echo $url $(wc -c </tmp/$n) $(head -c20 /tmp/$n); grep -oE 'https[^ "<>]+\\.pdf' /tmp/$n|head -1;done;done`)
```

</details>

<details>
<summary>Output: exec (32 lines)</summary>

```
Script completed
Wall time 3.3 seconds
Output:

https://www.lcsc.com/product-detail/C2997115.html 400766 <!DOCTYPE html><html
https://datasheet.lcsc.com/datasheet/pdf/79641990af213348741e15918b361c86.pdf
https://www.lcsc.com/datasheet/C2997115.pdf 10139 <!DOCTYPE html><html
https://www.lcsc.com/datasheet/C2997115.pdf
https://datasheet.lcsc.com/lcsc/C2997115.pdf 328 <?xml version="1.0"
https://wmsc.lcsc.com/ftps/wm/product/detail?productCode=C2997115 6581 {"code":200,"msg":nu
https://datasheet.lcsc.com/datasheet/pdf/79641990af213348741e15918b361c86.pdf
https://www.lcsc.com/product-detail/C467163.html 401313 <!DOCTYPE html><html
https://datasheet.lcsc.com/datasheet/pdf/41ba124e66b0dc1609661a818d52ef02.pdf
https://www.lcsc.com/datasheet/C467163.pdf 10063 <!DOCTYPE html><html
https://www.lcsc.com/datasheet/C467163.pdf
https://datasheet.lcsc.com/lcsc/C467163.pdf 328 <?xml version="1.0"
https://wmsc.lcsc.com/ftps/wm/product/detail?productCode=C467163 17567 {"code":200,"msg":nu
https://datasheet.lcsc.com/datasheet/pdf/41ba124e66b0dc1609661a818d52ef02.pdf
https://www.lcsc.com/product-detail/C42379244.html 464404 <!DOCTYPE html><html
https://www.everlighteurope.com/custom/files/datasheets/DPC-0000014.pdf
https://www.lcsc.com/datasheet/C42379244.pdf 9273 <!DOCTYPE html><html
https://www.lcsc.com/datasheet/C42379244.pdf
https://datasheet.lcsc.com/lcsc/C42379244.pdf 328 <?xml version="1.0"
https://wmsc.lcsc.com/ftps/wm/product/detail?productCode=C42379244 47327 {"code":200,"msg":nu
https://www.everlighteurope.com/custom/files/datasheets/DPC-0000014.pdf
https://www.lcsc.com/product-detail/C412438.html 435019 <!DOCTYPE html><html
https://datasheet.lcsc.com/datasheet/pdf/63b3c73a9c8070f6468d9d3fc88dbfb9.pdf
https://www.lcsc.com/datasheet/C412438.pdf 10113 <!DOCTYPE html><html
https://www.lcsc.com/datasheet/C412438.pdf
https://datasheet.lcsc.com/lcsc/C412438.pdf 328 <?xml version="1.0"
https://wmsc.lcsc.com/ftps/wm/product/detail?productCode=C412438 40776 {"code":200,"msg":nu
https://datasheet.lcsc.com/datasheet/pdf/63b3c73a9c8070f6468d9d3fc88dbfb9.pdf
```

</details>

### 25. agent

<details>
<summary>Call: exec await eval(load(''))(`cat get.py; .venv/bin/python -c "import requests;r=requests.get('https://ww...</summary>

`input`:

```
await eval(load(''))(`cat get.py; .venv/bin/python -c "import requests;r=requests.get('https://www.lcsc.com/product-detail/C2997115.html');print(r.status_code,len(r.content),r.text[:100])"; head -c500 /tmp/C2997115`)
```

</details>

<details>
<summary>Output: exec (27 lines)</summary>

```
Script completed
Wall time 0.2 seconds
Output:

import requests,sys,re,concurrent.futures,subprocess,os
def get(n):
 try:
  if os.path.exists(n+'.txt'):return
  r=requests.get('https://www.lcsc.com/product-detail/'+n+'.html')
  s=re.search(r'https://datasheet.lcsc.com/datasheet/pdf/\w+.pdf',r.text)
  if not s:
   r=requests.get('https://www.lcsc.com/datasheet/'+n+'.pdf')
   s=re.search(r'https://datasheet.lcsc.com/datasheet/pdf/\w+.pdf',r.text)
  url=s[0];print(n,url)
  r=requests.get(url)
  if not r.content.startswith(b'%PDF'):r=requests.get(url+'?productCode='+n)
  open(n+'.pdf','wb').write(r.content)
  subprocess.run(['pdftotext','-layout',n+'.pdf',n+'.txt'],stderr=subprocess.DEVNULL)
 except Exception as e: print(n,e)
with concurrent.futures.ThreadPoolExecutor(8) as ex:list(ex.map(get,sys.argv[1:]))
403 404 <HTML><HEAD>
<TITLE>Access Denied</TITLE>
</HEAD><BODY>
<H1>Access Denied</H1>
 
You don't have perm
{"code":200,"msg":null,"result":{"parentCatalogList":[{"catalogId":8,"catalogNameEn":"Circuit Protection"}],"isCableCategory":false,"productId":3466097,"productCode":"C2997115","productModel":"RXF21SC68RJ-T72M","productNameEn":null,"productKeyAttributes":null,"parentCatalogId":395,"parentCatalogName":"Circuit Protection","catalogId":124,"catalogName":"Fuses","brandId":13309,"brandNameEn":"SETsafe  |  SETfuse","encapStandard":"Through Hole,D4.5xL11mm","split":10,"productUnit":"Piece","minPacketUn
```

</details>

### 26. agent

<details>
<summary>Call: exec await eval(load(''))(`sed -i "1a def fetch(url):return subprocess.check_output(['curl','-Ls',url]...</summary>

`input`:

```
await eval(load(''))(`sed -i "1a def fetch(url):return subprocess.check_output(['curl','-Ls',url])" get.py; sed -i "s/requests.get/fetch/g;s/r.text/r.decode(errors='ignore')/g;s/r.content/r/g" get.py; .venv/bin/python get.py C46656393 C2997115 C467163 C53446704 C112479 C42379244 C190245 C412438 C131297 C2839551 C693448 C7084165 C52268787; wc -c C*.txt; head -65 C2997115.txt; head -35 C467163.txt`)
```

</details>

<details>
<summary>Output: exec (133 lines)</summary>

```
Script completed
Wall time 1.6 seconds
Output:

C42379244 https://datasheet.lcsc.com/datasheet/pdf/19537dc919c84021962b2f5e5f031337.pdf
C2997115 https://datasheet.lcsc.com/datasheet/pdf/79641990af213348741e15918b361c86.pdf
C412438 https://datasheet.lcsc.com/datasheet/pdf/63b3c73a9c8070f6468d9d3fc88dbfb9.pdf
C467163 https://datasheet.lcsc.com/datasheet/pdf/41ba124e66b0dc1609661a818d52ef02.pdf
C53446704 https://datasheet.lcsc.com/datasheet/pdf/54d00b9f392a2ae2e2fb97c15eaabc5f.pdf
C112479 https://datasheet.lcsc.com/datasheet/pdf/3de9c28edf8e3b8166dc7c7d874479d8.pdf
C190245 https://datasheet.lcsc.com/datasheet/pdf/9f99faf631b6d3dd72dd0d49ecb50b3b.pdf
C46656393 https://datasheet.lcsc.com/datasheet/pdf/d45e4a72c8fb9eca5108d58ed8ccd994.pdf
C131297 https://datasheet.lcsc.com/datasheet/pdf/b1b6313c74928d4c1b82530f55422028.pdf
C2839551 https://datasheet.lcsc.com/datasheet/pdf/06389c7d97d7069c934400ca88ae73e8.pdf
C693448 https://datasheet.lcsc.com/datasheet/pdf/771cc6a71135aeea23b9839e593e58d4.pdf
C52268787 https://datasheet.lcsc.com/datasheet/pdf/006b2900f0dd87405e7d4d2c488a4b42.pdf
C7084165 https://datasheet.lcsc.com/datasheet/pdf/621f51fb3bcccb79a4b0a14f88737b23.pdf
129291 C112479.txt
 26020 C131297.txt
329879 C190245.txt
 18693 C2839551.txt
 48492 C2997115.txt
 21133 C412438.txt
 33216 C42379244.txt
 29087 C46656393.txt
 65083 C467163.txt
 16240 C52268787.txt
 16956 C53446704.txt
 25126 C693448.txt
 37257 C7084165.txt
796473 total
      线绕熔断电阻器
      Fusible Wirewound Resistor (RXF)
RXF




                                                                                                                                                                                RXF
                                  特征 Features

                                  ●    过流保护                                                   Over Current Protection

                                  ●    抗雷击                                                    Surge Protection

                                  ●    开机浪涌保护                                                 Inrush Current Protection

                                  ●    小型化产品                                                  Miniaturized Product

                                  ●    环保型产品                                                  RoHS & REACH Complaint




                                                                                                                                            厦门赛尔特电子有限公司版权所有
      +86 592-571-5838   www.SETsafe.com   www.SETfuse.com   E-mail : [email]                All Rights Reserved by Xiamen SET Electronics Co., Ltd. 2021-2023 V2.0

                                                                                          1

      线绕熔断电阻器
      Fusible Wirewound Resistor (RXF)
                             P12
                             P12
RXF




                                                                                                                                                                       RXF
                             P8
                             P8
                                                                                                                                   厦门赛尔特电子有限公司版权所有
      +86 592-571-5838   www.SETsafe.com   www.SETfuse.com   E-mail : [email]       All Rights Reserved by Xiamen SET Electronics Co., Ltd. 2021-2023 V2.0
                                                                                          2

      线绕熔断电阻器
      Fusible Wirewound Resistor (RXF)



      产品描述 Description
      线绕熔断电阻器（RXF）是将电阻丝绕在瓷基体上再经过绝缘封装处理而成的功率型电阻器。正常工作时起固定电阻器作用，当电
      路出现明显过载时可以在规定时间内断开，作为电路保护元件使用。赛尔特公司（SETsafe | SETfuse）线绕熔断电阻器体积小，
      性能优异，已取得UL、cUL、CQC、VDE认证，并满足RoHS、REACH环保要求。

      Fusible Wirewound Resistor (RXF) is a power resistor, which is made by winding a resistive element on a ceramic core, and
      the core is coated by insulation coating. As a Protective Component, RXF works as a fixed resistor in normal operation, and is
      designed to open the circuit under the overload condition. SETsafe | SETfuse RXF is attractive owing to its Miniaturized Size
      and Superior Properties and it has already been approved by UL, cUL, CQC, VDE. It also complies with RoHS, REACH.



      应用 Applications
      ●   电源                                       Power Supply
      ●   通用照明                                     General Lighting
      ●   插座                                       Power Strip
      ●   个人护理电器                                   Personal Care Application
      ●   智能家居                                     Smart Home
Magnetic Resin Shielded SMD Power Inductors
SMNR series, an automatic assembly constructed
power inductor, is shielded with magnetic resin




◆特征：                                                    Features:
● 磁性胶水涂敷结构极大减少了蜂鸣声                                      ● Magnetic-resin shielded construction reduces buzz
                                                          Noise to ultra-low levels
● 大电流低直流阻抗                                              ● Large Current and Low DCR
● 直接在磁芯上金属化电极,抗跌落冲击强                                    ● Metallization on Ferrite Core results in excellent shock
  经久耐用                                                    Resistance and damage-free durability
● 闭合磁路结构设计,漏磁少,抗 EMI 能力强                                ● Closed magnetic circuit design reduces leakage
                                                          Flux and Electro Magnetic Interference (EMI)
● 省空间,更省电                                               ● Takes up less PCB real estate and save more power
                                                          Small parasitic capacitance
● 符合 RoHS,无卤和 REACH                                     ● RoHS, Halogen Free and REACH Compliance
◆用途：                                                    Applications:
● 广泛应用于 LED 背光板、平板电视、                                   ● LED backlight、Flat-screen TVs, blue-ray disc
 蓝光 DVD 机顶盒、笔记本电脑、台式电脑、                                   Set top box、Notebooks, desktop computers, servers,
 服务器、显卡、便携式游戏机、个人导航系统、                                    Graphic cards、Portable gaming devices, personal
 多媒体、汽车产品 、通信设备、直流转换.                                     Navigation systems, personal multimedia devices,
                                                          Automotive systemsTelecomm base station、DC-DC
                                                          Converter
◆环境：                                                    Environmental Data:
● 工作温度：-40℃ 至+125℃                                      ● Operating Temperature: -40℃ to +125℃
（包括线圈自身温升）                                                (Including coils self-temperature rise)
◆试验设备：                                                  Test Equipment：
● 电感值:HP4284A, HP4285A 或同等仪器                            ● L:HP4284A or HP4285A LCR meter or equivalent
● 电流:HP4284+42841A                                      ● Isat & Irms: HP4284+42841A
● 直流电阻: Chroma 16502 或同等仪器                              ● DCR:Chroma 16502 or equivalent
◆产品型号：                                                  Product Identification：
   SMNR                    8040                   470               M             T
    ①                       ②                      ③                ④             ⑤
```

</details>

### 27. agent

<details>
<summary>Call: exec await eval(load(''))(`grep -iE 'RXF21S|surge|fusing|voltage|flame|68R' C2997115.txt|cut -c1-190; ...</summary>

`input`:

```
await eval(load(''))(`grep -iE 'RXF21S|surge|fusing|voltage|flame|68R' C2997115.txt|cut -c1-190; grep -iE '8040|voltage' C467163.txt|head -10; head -55 C53446704.txt; grep -iE '450|2R2' C53446704.txt |head; grep -E '431K|07D' C693448.txt|head`)
```

</details>

<details>
<summary>Output: exec (112 lines)</summary>

```
Script completed
Wall time 0.0 seconds
Output:

                                  ●    抗雷击                                                    Surge Protection
          RXF21S              C                4R7                  J         -        T           60                           M
       UL1412                     Fusing Resistors and Temperature-Limited Resistors for Radio- and Television-Type Appliances
                                  Electromagnetic Compatibility-Testing and Measurement Techniques-Surge Immunity Test
                           额定电压 Rated Voltage
                           The d.c. or a.c. r.m.s. voltage calculated from the square root of the product of the rated resistance and the
                                      Rated Voltage 1.5 hours ON, 0.5 hours OFF at 25 °C ± 2 °C,
              Voltage Proof                                                                                       No Breakdown or Flashover
                                           Apply specified test current to the resistor (constant current         Fusing Time ≤ 60 s
               Fusing Test                 source)
                Surge Test                 Combination Wave Generator (1.2/50 μs, 8/20 μs, 2 Ω), apply            test
                                           open-circuit voltage 1.0 kV (R ≤ 10 Ω) or 2.0 kV (R > 10 Ω) to
      Fusible Wirewound Resistor (RXF)                                                                                               RXF21SC 系列 Series
        额定电压 Rated Voltage ( UN)                                                  UN = P × R
        浪涌（仅供参考）Surge（For Reference Only）
      Fusible Wirewound Resistor (RXF)                                                                                          RXF21SC 系列 Series
       RXF21SC                 2                             ± 5, ± 10         - 55 ~ 155
              0.68                 R68                 6.8                6R8                     68                 68R                    680                   680R
       Fusible Wirewound Resistor (RXF)                                                                                                                  RXF21SC 系列 Series
      熔断曲线图（仅供参考）Fusing Time Curve (For Reference Only)
      Power & Time curve, showing fusing time at multi-times rated power (ambient temp.: 25 °C ± 2 °C).
      Fusing Time (s)
      Fusible Wirewound Resistor (RXF)                                                                                RXF21SC 系列 Series
   SMNR                    8040                   470               M             T
           Power Inductors                        8040           8.0×8.0×4.0
    SMNR8040     Fig.2   8.0±0.3   8.0±0.3        4.0 Max   4.0±0.3   6.3±0.3     2.2 Typ   3.8 Typ   7.5 Typ
● SMNR8040 Series Electrical Characteristics (Electrical specifications at 25℃)
  SMNR8040 -1R0N          1.0       ±30%        0.008              0.010            9.85               6.30
  SMNR8040 -1R5N          1.4       ±30%        0.010              0.013            8.15               5.65
  SMNR8040 -2R2N          2.2       ±30%        0.012              0.015            7.10               5.15
  SMNR8040 -3R3N          3.3       ±30%        0.017              0.022            6.50               4.40
  SMNR8040 -4R7N          4.7       ±30%        0.019              0.024             5.9               4.10
  SMNR8040 -6R8N          6.8       ±30%        0.024              0.031            4.55               3.60
贴片铝电解电容器                   ALUMINUM ELECTROLYTIC CAPACITORS




JVL series
      特性 Features
      105℃2000-3000H
      适用于高密度表面安装 Suitable for High-Density Surface Mounting
      高电压，高纹波电流 High voltage, high ripple current


      仕样 Specifications

         项目 Item                   条件 Condition                                             性能 Performance

使用温度范围 Operating
                                           -                                  -40℃~+105℃                           -25℃~+105℃
    Temperature Range

       额定电压范围
                                           -                                  160~400VDC                              450~VDC
    Rated Voltage Range
额定静电容量范围 Rated
                                           -                                                       1.0~22μF
    Capacitance Range
    额定静电容量容许差
                                       120Hz，20℃                                                     ±20%
Capacitance Tolerance
          漏电流             施加额定电压 2 分钟后 After applying
                                                                                               0.02CV+10μA
      Leakage current        rated voltage for 2 minutes
         额定电压
                                           -                          160        200          250           350        400      450
     Rated Voltage(V)

                                                   tan δ              0.15       0.15         0.15          0.20       0.20     0.20
       损失角正切值              120Hz,20℃
     Dissipation Factor       (Max.)                      对于超过 1000μF 的产品，每增加 1000μF，其值便随之增加 0.02
                                               For products exceeding 1000μF, the value increases by 0.02 per additional 1000μF

         温度特性                 阻抗率
                                                Z(-25℃)/Z(+20℃)           2       2            2              3         3        3
       Temperature         Impedance
      Characteristics      Ratio(Max.)          Z(-40℃)/Z(+20℃)           6       6            6            10          10       -

                           在 105℃下，连续施加额定电压 3000 小时后(φ6.3 为 2000H)，满足以下项目 Under 105℃, apply rated
                             voltage for 3000 hours (φ6.3：2000H), The capacitors shall meet the following requirements.
                                   静电容量变化率                                                  初始值的±30%以内
          耐久性                   Capacitance Change                                      ≤±30% of the initial value.
        Endurance                      损失角正切值                                                规格值 300%以下
                                 Dissipation Factor                                ≤300% of initial specified value.
                                         漏电流                                                    规格值以下
                                  Leakage Current                                        ≤ Initial specified value.
                                       在 105℃条件下不施加额定电压 1000 小时后，电容器应满足与上表耐久性相同标准
                                           -                                  160~400VDC                              450~VDC
                                           -                          160        200          250           350        400      450
                  2.2                6.3X10.5              105             0.15    JVL250V2R2M6X10
                        2.2                6.3X10.5                   105           0.20    JVL400V2R2M6X10
                         1                 6.3X10.5                   80            0.20     JVL450V1M6X10
                        1.5                6.3X10.5                   90            0.20    JVL450V1R5M6X10
                        2.2                6.3X10.5                   100           0.20    JVL450V2R2M6X10
                        2.7                 8X10.5                    115           0.20    JVL450V2R7M8X10
                        3.3                 8X10.5                    120           0.20    JVL450V3R3M8X10
     450
FTR07D180K       FTR07D180KJ      11        14       18(15~21.6)      2.5       36       250           500       0.9            2       0.02       5.0
FTR07D220K       FTR07D220KJ      14        18       22(19.5~26)      2.5       43       250           500       1.1           2.4      0.02       5.0
FTR07D270K       FTR07D270KJ      17        22        27(24~31)       2.5       53       250           500       1.4            3       0.02       5.0
FTR07D330K       FTR07D330KJ      20        26      33(29.5~36.5)     2.5       65       250           500       1.7           3.5      0.02       5.0
FTR07D390K       FTR07D390KJ      25        31        39(35~43)       2.5       77       250           500       2.1            4       0.02       5.0
FTR07D470K       FTR07D470KJ      30        38        47(42~52)       2.5       93       250           500       2.5            5       0.02       5.0
FTR07D560K       FTR07D560KJ      35        45        56(50~62)       2.5     110        250           500       3.1            6       0.02       5.0
FTR07D680K       FTR07D680KJ      40        56        68(61~75)       2.5     135        250           500       3.6            7       0.02       5.0
FTR07D820K       FTR07D820KJ      50        65        82(74~90)       10      135       1200           1750       5            10       0.25       5.0
FTR07D101K       FTR07D101KJ      60        85       100(90~110)      10      165       1200           1750      6.5           12       0.25       3.8
```

</details>

### 28. agent

<details>
<summary>Call: exec await eval(load(''))(`.venv/bin/python q.py RXF21 'RXF%20100R' 'RXF%20470R' 'FRM%20470R' 'MOF%204...</summary>

`input`:

```
await eval(load(''))(`.venv/bin/python q.py RXF21 'RXF%20100R' 'RXF%20470R' 'FRM%20470R' 'MOF%20470R'; sed -n '346,405p' C2997115.txt; grep -in '431K' C693448.txt; grep -i '8040 -102' C467163.txt; grep '6.3' C53446704.txt|head -9`)
```

</details>

<details>
<summary>Output: exec (106 lines)</summary>

```
Script completed
Wall time 0.7 seconds
Output:

RXF21
1
C2997115 RXF21SC68RJ-T72M 6040 0.0453 -55℃~+155℃ 11mm 4.5mm Resistor Fuse 插件,D4.5xL11mm Disposable fuses ROHS
RXF%20100R
3
C46656396 RXF-1WS-100R-J-0309 5104 0.0205 
C19189274 RXF-2WS-100R-70mm-TB 345 0.0499 -25℃~+155℃ 100Ω 2W Fuse Resistor ±250ppm/℃ 插件,D4.5xL11mm Through Hole Resistors ROHS
C53114791 RXF-2WS-100R-J-0411 233 0.031 MELF-0411 Chip Resistor - Surface Mount ROHS
FRM%20470R
15
C7256548 PA1206FRM470R005L 11038 0.5491 -55℃~+170℃ 1W 5mΩ ±1% ±75ppm/℃ 1206 Chip Resistor - Surface Mount ROHS
C723643 PE0805FRM470R1L 8234 0.062 100mΩ 500mW Metal Film Resistor ±1% ±75ppm/℃ 0805 Current Sense Resistors / Shunt Resistors ROH
C875668 PE1206FRM470R01L 7819 0.0781 10mΩ 1W Metal Film Resistor ±1% ±75ppm/℃ 1206 Current Sense Resistors / Shunt Resistors ROHS
C1720279 PE1206FRM470R005L 4010 0.0676 1W 5mΩ Metal Film Resistor ±1% ±75ppm/℃ 1206 Current Sense Resistors / Shunt Resistors ROHS
C875667 PE1206FRM470R015L 3764 0.113 15mΩ 1W Metal Film Resistor ±1% ±75ppm/℃ 1206 Current Sense Resistors / Shunt Resistors ROHS
C326583 PE1206FRM470R05L 3747 0.0668 1W 50mΩ Metal Film Resistor ±1% ±75ppm/℃ 1206 Current Sense Resistors / Shunt Resistors ROHS
C2084388 PE1206FRM470R007L 3570 0.1692 1W 7mΩ Metal Film Resistor ±1% ±75ppm/℃ 1206 Current Sense Resistors / Shunt Resistors ROHS
C1720254 PE1206FRM470R006L 3325 0.081 1W 6mΩ Metal Film Resistor ±1% ±75ppm/℃ 1206 Current Sense Resistors / Shunt Resistors ROHS
C875666 PE1206FRM470R012L 2971 0.1492 12mΩ 1W Metal Film Resistor ±1% ±75ppm/℃ 1206 Current Sense Resistors / Shunt Resistors ROHS
C1719084 PE0805FRM470R015L 2942 0.0827 15mΩ 500mW Metal Film Resistor ±1% ±75ppm/℃ 0805 Current Sense Resistors / Shunt Resistors ROHS
C858631 PE0805FRM470R04L 2495 0.0827 
C6627435 PE1206FRM470R043L 2376 0.0754 43mΩ Metal Film Resistor ±1% ±75ppm/℃ 1206 Current Sense Resistors / Shunt Resistors ROHS
C1720323 PE1206FRM470R008L 1643 0.0768 1W 8mΩ Metal Film Resistor ±1% ±75ppm/℃ 1206 Current Sense Resistors / Shunt Resistors ROHS
C326576 PE1206FRM470R025L 4 0.0723 1W 25mΩ Metal Film Resistor ±1% ±75ppm/℃ 1206 Current Sense Resistors / Shunt Resistors ROHS
C875670 PE1206FRM470R02L 4 0.1128 1W 20mΩ Metal Film Resistor ±1% ±75ppm/℃ 1206 Current Sense Resistors / Shunt Resistors ROHS
MOF%20470R
0
RXF%20470R
0


                                                                注意
                                                               ATTENTION
RXF




                                                                                                                                                                       RXF
      冷电阻测试 Cold Resistance Test
      1. 当产品电阻温度系数≥350 (10-6/°C)，对产品进行电阻测试时，需要用电阻温度系数将阻值修正至基准温度25 °C所对应的电阻值。
         If product TCR is not less than 350 (10-6/°C), the measured resistance value shall be corrected as the relative resistance value
         under 25 °C according to TCR formula.
      2. 采用四端测试法。
         Resistance Measurement (4-terminal test).



      使用方法 Usage
      1. 通电情况下请勿用人体直接触碰电阻器本体或引脚，防止烫伤或触电。
         Do not touch the resistor body or pins directly when power is on, to avoid burn or electric shock.
      2. 气压在80 kPa 到 106 kPa，对应海拔为2000 m 到 -500 m。
         When air pressure is from 80 kPa to 106 kPa, the relative altitude shall be 2000 m to - 500 m.



      更换 Replacement
      线绕熔断电阻器是不可修复的产品，基于安全原因，替换时应使用同类别同型号的产品。
      As RXF is a non-resettable product, for safety sake, please use the same type of RXF for replacement.



      贮存 Storage
      1. 将线绕熔断电阻器放置在温度10 °C 至 30 °C ，相对湿度30% 至 75%的条件下保存。
         Please store RXF with ambient temp. 10 °C to 30 °C and relative humidity 30% to 75%.
      2. 线绕熔断电阻器的贮存应避免高温、高湿、日光直射及腐蚀性气体的场合，避免影响引脚的可焊性，产品购入后请于1年内使用完
         毕。
         Do not store the RXF at the high temp., high humidity or corrosive gas environment, avoid influencing the solderability of the
         pins, please use them up within 1 year after receiving the goods.

                                                                                                                                   厦门赛尔特电子有限公司版权所有
      +86 592-571-5838   www.SETsafe.com   www.SETfuse.com   E-mail : [email]       All Rights Reserved by Xiamen SET Electronics Co., Ltd. 2021-2023 V2.0

                                                                                          7

      线绕熔断电阻器
      Fusible Wirewound Resistor (RXF)                                                                                               RXF21SC 系列 Series

      涂覆型 Coating                                                      尺寸 Dimensions (mm)



                                                                                                   d      D                     L
                                                                                                                                L1


                                                                                   L                            L1                        D                           d
                                                                             11.0 ± 1.0                60.0 / 72.0 ± 2.0             Φ4.5 ± 0.5         Φ0.70 / Φ0.55 ± 0.05

      套管型 With Tube
117:FTR07D431K       FTR07D431KJ      275      350      430(387~473)      10      710       1200           1750      28            40       0.25       4.8
490:                                 335 Max.                     (431K~821K)
  SMNR8040 -102M         1000       ±20%        2.800              3.640            0.40               0.35
                           在 105℃下，连续施加额定电压 3000 小时后(φ6.3 为 2000H)，满足以下项目 Under 105℃, apply rated
                             voltage for 3000 hours (φ6.3：2000H), The capacitors shall meet the following requirements.
                                                                                    6.3    5.7    6.6      6.6    7.3    2.0   ±0.5      0.5-0.8
                                                                                    6.3    7.7    6.6      6.6    7.3    2.0   ±0.5      0.5-0.8
                  5.6                6.3X10.5              110             0.15    JVL160V5R6M6X10
                  6.8                6.3X10.5              125             0.15    JVL160V6R8M6X10
                  4.7                6.3X10.5              125             0.15    JVL200V4R7M6X10
                  5.6                6.3X10.5              125             0.15    JVL200V5R6M6X10
                  2.2                6.3X10.5              105             0.15    JVL250V2R2M6X10
```

</details>

### 29. agent

<details>
<summary>Call: exec await eval(load(''))(`.venv/bin/python get.py C46656396 C53114791; grep -inE '浪涌|熔断|surge|0309|vo...</summary>

`input`:

```
await eval(load(''))(`.venv/bin/python get.py C46656396 C53114791; grep -inE '浪涌|熔断|surge|0309|voltage|阻燃|fusing|pulse' C46656396.txt|head -48; sed -n '65,94p' C53446704.txt; grep -iE 'Dmax|Hmax|7.5|9.0|11.0' C693448.txt |tail -8; grep -i 'pin functions' -A21 C190245.txt|head -27; sed -n '836,852p' pi.txt`)
```

</details>

<details>
<summary>Output: exec (136 lines)</summary>

```
Script completed
Wall time 0.8 seconds
Output:

C46656396 https://datasheet.lcsc.com/datasheet/pdf/affe00956ee080e21b20ae9172b45b7d.pdf
C53114791 https://datasheet.lcsc.com/datasheet/pdf/f306b63310ffba2ed35e83a2af6ee6c1.pdf
13:产 品 描 述：                             RXF-1WS-100R-J-0309(双帽）
16:型 号/ 规 格：                             RXF-1WS-100R-J-0309(双帽）
50:     该产品抗浪涌性能好，熔断一致性好，体积小，便于安装，安全可靠，广泛用
52:It is a fusing resistor with good performance of anti-surge impact, excellent consistency in
53:fusing, small size for easy installation, high safety and reliability, and international
54:certifications. The fusing resistor is widely used in electric light source, switching power
78:    RXF-0309                1 W-S            3.3±0.3            9.0±0.5           1.60
104:                   3                            阻燃性涂料 Flame retardant paint
115:  规格 Type          W（70℃）                             InsulationVoltage    Voltage
128:     0309               1 W-S      0.22～300                 250              250
134:                                                                                            泓达熔断电阻器
179:                                                                                                                泓达熔断电阻器
206:                                                                                                   泓达熔断电阻器
247:9、熔断特性 Fusing characteristic
249:到最初实验电流的 1/50 以下时称为熔断。电阻器从加上规定的过负荷时到发生熔断
250:对所需的时间称为熔断时间。这种性能称为熔断特性。
251:  要求：在规定的额定电流倍率过负荷条件下，熔断时间应符合下表规定；
253:Definition: When we impose specified overload on fusing resistor, its resistance will
255:tested current, which is called fusing. The time, from specified overload to fusing, is
263:fusing time. Those performances are called fusing characteristics.
265:current, fusing time should comply with figure 3.
271:                                                               熔断时间 Fusing time（S）
278:      注：熔断时间可根据用户要求制做 Note: Fusing characteristic can be made according
279:      to customer’s requirements.；要求雷击产品不做熔断考核 It is required that the
299:  11、雷击浪涌冲击（Surge）特性
308:   行，施加浪涌电压，波形：1.2/50us；耦合方式：L-N、L N-PE、L-PE、N-PE 根
309:   据要求选择；极性分别为：正 负；相位角为： 0°、90°、180°、270°，浪涌次数各 5
313:11. Lightning surge characteristics
315:IEC61000-4-5 test standard, apply the surge voltage, waveform: 1.2 / 50us; Coupling mode: L-N, L
317:negative; The phase angles are: 0 °, 90 °, 180 °, 270 °, the number of surges is 5 times each,
343:                            voltage and lasts 5 seconds, then the
345:                            voltage restores to the normal for 1-2h,
372:          High voltage                                             No breakdown, arcing
374:                          voltage to the position between pigtails
395:            耐久性           （ 70±3 ） ℃. Input rated AC voltage, △R≤±（5%R+0.1Ω）
403:                                                                    熔断时间符合规定
405:                          标称阻值计算出施加在被试电阻器上                            The fusing time
406:            熔断特性          的试验电压和电流值，试验时先在试                          should be conform
407:   7         Fusing       验电路中接入与被试电阻器阻值相同                           the requirements.
419:                        电流表，计算熔断时间
423:                        voltage and current value of the first
427:                        test voltage to adjust current, make the
449:          雷击浪涌冲         0°、90°、180°、270°，浪涌次数
451:          击（Surge）      各 5 次，间隔时间为 60S。
457:             surge      accordance with IEC61000-4-5 test
459:            features    standard, apply the surge voltage,
471:                             180 °, 270 °, the number of surges
495:       0309        330±1.5        100.0+1.0    13.0±0.5       17.0±0.5    19.0±0.5   2,500(13”)

贴片铝电解电容器                          ALUMINUM ELECTROLYTIC CAPACITORS




JVL series
     尺寸图 Dimensions                                                                                                                   (Unit：mm)

                                                                                     D      L      A        B      C     P       α         W

                                                                                     4     5.7    4.3      4.3    5.0    1.0   ±0.5      0.5-0.8

                                                                                     5     5.7    5.3      5.3    6.0    1.5   ±0.5      0.5-0.8

                                                                                    6.3    5.7    6.6      6.6    7.3    2.0   ±0.5      0.5-0.8

                                                                                    6.3    7.7    6.6      6.6    7.3    2.0   ±0.5      0.5-0.8

                                                                                    8.0    10.5   8.3      8.3    9.0    3.1   ±0.5      0.7-1.2

                                                                                    10.0   10.5   10.3     10.3   11.0   4.7   ±1.0      0.7-1.2

                                                                                    12.5   13.5   13        13    14     4.7   ±1.0      1.0-1.4

                                                                                    16     16.5   17        17    18     6.4   ±1.0      1.0-1.4




     纹波电流速查表 Ripple Current Quick Reference Table:
FTR07D560K       FTR07D560KJ      35        45        56(50~62)       2.5     110        250           500       3.1            6       0.02       5.0
FTR07D471K       FTR07D471KJ      300      385      470(423~517)      10      775       1200           1750      29            42       0.25       5.0
FTR07D511K       FTR07D511KJ      320      415      510(459~561)      10      845       1200           1750      31            45       0.25       5.2
FTR07D561K       FTR07D561KJ      350      460      560(504~616)      10      925       1200           1750      35            49       0.25       5.4
FTR07D681K       FTR07D681KJ      420      560      680(612~748)      10     1120       1200           1750      42            60       0.25       6.0
                                                  W1        9.0±0.5
                                                                           Table 5-1. Pin Functions
                                                              PIN
                                                   TL431x                                    TL432x
                                                                                                              TYPE                                  DESCRIPTION
    NAME                                                       P, PS
                DBZ      DBV           PK             D                   LP    DCK    DBZ    DBV       PK
                                                                PW
    CATHODE      1        3            3              1             1     1      1      2      4         1      I/O           Shunt Current/Voltage input
    REF          2        4            1              8             8     3      3      1      5         3       I            Threshold relative to common anode
                                                   2, 3, 6,
    ANODE        3        5            2                            6     2      6      3      2         2      O             Common pin, normally connected to ground
                                                      7



4         Submit Document Feedback                                                                                              Copyright © 2024 Texas Instruments Incorporated

                                                                          Product Folder Links: TL431 TL432

                                                                                                                                      TL431, TL432
www.ti.com                                                                                              SLVS543S – AUGUST 2004 – REVISED MAY 2024


--
• Corrected the device names in the Pin Functions table..................................................................................... 4



                                                                               510    580    650
                                               TJ = 25 °C

                                           di/dt = 28 mA/ms
                                                                               70     80     90
                                               TJ = 25 °C
                                                                     LNK3202
                                           di/dt = 170 mA/ms
                                                                               104    119    134
                                               TJ = 25 °C

                                           di/dt = 65 mA/ms
                                                                               180    205    230
                                               TJ = 25 °C
                                                                     LNK3204
                                           di/dt = 415 mA/ms
 Reduced Current Limit                                                         227    258    289
```

</details>

### 30. agent

<details>
<summary>Call: exec await eval(load(''))(`sed -n '267,325p' C46656396.txt; sed -n '410,475p' C2997115.txt; grep -n -E...</summary>

`input`:

```
await eval(load(''))(`sed -n '267,325p' C46656396.txt; sed -n '410,475p' C2997115.txt; grep -n -E 'H |D |Max.|max.' C693448.txt |head -26; .venv/bin/python q.py '450V%204.7uF' 'SMD%20varistor%20275V' 'SMD%20330uF%2016V' |grep -Ei '4R7|275V|330uF' |head -20`)
```

</details>

<details>
<summary>Output: exec (177 lines)</summary>

```
Script completed
Wall time 0.7 seconds
Output:


                                          表 3Figure3

      额定电流倍率 multiplying power of Rated Current
                                                               熔断时间 Fusing time（S）
                              (倍 times)

          0.25W                R＜1Ω：6         R≥1Ω：7                       ≤60

        0.5～2W                 R＜1Ω：6         R≥1Ω：7                       ≤60

      注：熔断时间可根据用户要求制做 Note: Fusing characteristic can be made according
      to customer’s requirements.；要求雷击产品不做熔断考核 It is required that the
      lightning strike products do not undergo fuse assessment。
10．抗冲击性能 Impact Resistance
     按图闭合开关 K，打开开关 K2,按 2S 通 2S 断的要求，将 K1 反复通断 100 次，
试验电阻应不开路。
     According to the map below,closed switch K,cut K2,repeat K1 on-off 100
times,resistor doesn't meltdown。(2 second on and 2 second off)




                                              图3
    注 remarks：
   1、电容 C 容量的选择依据客户要求选择，无特殊要求取 C＝10uf。
   2、电阻 R 阻值选择根据使用电路，折算成内阻而得，电阻功率取 20W，功率
因数取 0.8，10W 以下电阻器一般取 20W，5.1KΩ(±5%)。
      1、The choice of capacitor C capacity based on customer demands,without demands C=10uF。
      2、Choice of resistance value R in accordance with the use of lines,derived from converted into

      resistance,resistance   power 20W,power factor 0.8,the appliance below 10W take 20W,5
  11、雷击浪涌冲击（Surge）特性
          试验方法：将试验电阻接入适用的电器中，按照 IEC61000-4-5 测试标准进

                                                                                                -6-
地址：东莞市厚街镇厚街村大塘工业区                           电话：0769-85929800                                   -6-
网址：www.hongdafuse.com                       邮箱：[email]

       东莞市泓达电子科技有限公司
        DONGGUAN HONGDA ELECTRONIC TECHNOLOGY CO.,LTD                     贴片系列规格书

   行，施加浪涌电压，波形：1.2/50us；耦合方式：L-N、L N-PE、L-PE、N-PE 根
   据要求选择；极性分别为：正 负；相位角为： 0°、90°、180°、270°，浪涌次数各 5
   次，间隔时间为 60S。

   试验标准：试验结束后，试验电阻应不开路。
11. Lightning surge characteristics
Test method: the test resistance into the applicable electrical appliances, in accordance with
IEC61000-4-5 test standard, apply the surge voltage, waveform: 1.2 / 50us; Coupling mode: L-N, L
N-PE, L-PE, N-PE can be selected according to requirements; The polarities were: positive and
negative; The phase angles are: 0 °, 90 °, 180 °, 270 °, the number of surges is 5 times each,
and the interval time is 60 S.
Test standard: After the test, the test resistance should not be open.
12、主要试验项目、试验方法及性能要求（如无特殊说明，则均在标准试验大气条
件 下 进 行 ） The main test items, test methods and performance requirements (test
should be carried out at standard atmosphere)
                                        表 4 Figure 4
                                                                               性能要求
 序号          试验项目                           试验方法

                                                                                  L                            L1                         D                           d
                                                                             12.0 ± 1.0                60.0 / 72.0 ± 2.0             Φ4.8 ± 0.5         Φ0.70 / Φ0.55 ± 0.05

                                                                         蓝色字体为赛尔特常规长度
                                                                         Blue font is SETsafe | SETfuse common length

      引脚成型类型 Leads Forming Types
RXF




                                                                                                                                                                                         RXF
                      Type A                             Type B                                    Type C                                           Type D
                                                                                                                             L
                                                                                  H




                                                                                                                                                   F
            H




                                                                                                         F
                                                  H




                           F                                 F

          H (mm)               F (mm)         H (mm)              F (mm)              H (mm)                  F (mm)                  L (mm)                      F (mm)

          3.5 ± 0.5      5.0 / 7.5 ± 0.5     3.5 ± 0.5       5.0 / 7.5 ± 0.5        3.5 ± 0.5          (14.0 ~ 18.0) ± 0.5           3.0 ± 0.5                    13 ± 1

       引脚成型方式及尺寸可根据客户需求定制 The forming modes and length of lead wires can be customized


      电性能参数 Electrical Characteristics
                                    项目 Item                                                                            参数 Parameter
        功率类型 Rated Power (P)                                                      2W

        标称阻值 Rated Resistance (R)                                                 (0.27 ~ 1000) Ω

        阻值公差 Resistance Tolerance                                                 5% (E24) , 10% (E12)

        额定电流 Rated Current ( IＮ)                                                  IＮ = P / R

        额定电压 Rated Voltage ( UN)                                                  UN = P × R

                                                                                  2.0 kV (R > 10 Ω)
        浪涌（仅供参考）Surge（For Reference Only）
                                                                                  1.0 kV (R ≤ 10 Ω)

                                                                                                                                                     厦门赛尔特电子有限公司版权所有
      +86 592-571-5838   www.SETsafe.com   www.SETfuse.com   E-mail : [email]                         All Rights Reserved by Xiamen SET Electronics Co., Ltd. 2021-2023 V2.0

                                                                                          12

      线绕熔断电阻器
      Fusible Wirewound Resistor (RXF)                                                                                          RXF21SC 系列 Series

      技术参数 Specifications
33:        F    T    R     0    7     D       2   7   1      K     J         W1
63:                                    Maximum                            Maximum           Withstanding             Maximum
149:                D                        D                     T                        D                    T
181:    Symbol      H(max.)       H1(Max.)   L(min.)        L1(min.)   D（max.） F(±0.8)     d(±0.05)              Tmax
221:  Maximum Allowable    The recommended maximum sine wave voltage (RMS) or the
222:       Voltage         Maximum DC voltage can be applied continuously.
224:                       The maximum voltage between two terminals with the specification
235:  Maximum Clamping
246:                       The maximum average power that can be applied within the
250:                       The maximum energy within the varistor voltage change of ±10%
254:  Withstanding Surge   The maximum current within the varistor voltage change of ±10%
336:                                Load: Max. Allowable Voltage In AC eara.
341:                                      Load: Max. Allowable Voltage
355:                                                          Preheating            Maximum Wave 265℃
380:                                               Dipping Time                         10 seconds(max.)
391:                                        Temperature of Soldering Iron-tip                360℃(max.)
392:                                                 Soldering Time                        3 seconds(max.)
401:Maximum Leakage Current and Maximum Clamping Voltage Curve
409:Maximum Leakage Current and Maximum Clamping Voltage Curve
417:Maximum Leakage Current and Maximum Clamping Voltage Curve
425:Maximum Surge Current Derating Curve
444:                                                   H        18±2.0
462:                     Max.
465:                                 250 Max.
476:                  66 Max.
478:                                 252 Max.
SMD%20varistor%20275V
C211138 B72660M0271K072 2060 1.1048 1.2kA 21J 275V 350V 430V 95pF@1kHz SMD,10.2x8mm Varistors ROHS
C187740 V430CH8T 1928 0.9376 250A 275V 369V 430V 50pF@1MHz 710V 8J SMD Varistors ROHS
C600605 VP3225K401R275 800 0.8409 100mW 13J 275V 350V 400A 430V 710V 75pF@1kHz SMD Varistors ROHS
C211106 B72650M0271K072 722 0.536 100mW 275V 350V 400A 430V 50pF@1kHz 710V 8.6J SMD,3.2x2.5mm Varistors ROHS
C50396504 SMDMOV3225K431KL 370 0.0279 1.2kA 250mW 275V 350V 40J 430V 710V 3225 Varistors ROHS
C50396515 SMDMOV4032K331KL 77 0.0704 2.5kA 210V 275V 330V 400mW 550V 58J 4032 Varistors ROHS
C50396501 SMDMOV3225K331KL 50 0.0507 1.2kA 210V 250mW 275V 28J 330V 550V 3225 Varistors ROHS
C1869449 PV275K4032R2 31 1.0212 1.2kA 160pF@1kHz 250mW 275V 29J 350V 430V 710V SMD Varistors ROHS
C50396518 SMDMOV4032K431KL 5 0.0699 2.5kA 275V 350V 400mW 430V 710V 80J 4032 Varistors ROHS
C147858 EGM2WM4R7F12OT 74872 0.065 12mm 3.5mm 3000hrs@105℃ 4.7uF 450V 8mm ±20% 插件,D8xL12mm Aluminum Electrolytic Capacitors - Lead
C338212 450BXC4R7MEFC10X16 26691 0.2477 -25℃~+105℃ 10000hrs@105℃ 10mm 16mm 4.7uF 450V 5mm ±20% 插件,D10xL16mm Aluminum Electrolytic Capac
C721086 EGW2WM4R7F12C35T 25250 0.0633 -40℃~+130℃ 12mm 3.5mm 4.7uF 450V 8mm ±20% 插件,D8xL12mm Aluminum Electrolytic Capacitors - Leaded
C711923 ECG2WM4R7F13OTBO 4377 0.0676 13mm 3.5mm 4.7uF 450V 8000hrs@105℃ 8mm ±20% 插件,D8xL13mm Aluminum Electrolytic Capacitors - Lead
C882075 ECH2WM4R7G12OTZO 2393 0.0851 -40℃~+105℃ 10mm 12000hrs@105℃ 12mm 4.7uF 450V ±20% 插件,D10xL12mm Aluminum Electrolytic Capacitor
C2988882 EGW2WM4R7G16OT 1636 0.075 10000hrs@105℃ 10mm 130mA@100kHz 16mm 4.7uF 450V 5mm ±20% 插件,D10xL16mm Aluminum Electrolytic Cap
C445088 UVZ2W4R7MPD 1400 0.3462 -25℃~+105℃ 10mm 20mm 4.7uF 450V ±20% 插件,D10xL20mm Aluminum Electrolytic Capacitors - Leaded ROH
C250884 UVR2W4R7MPD 1320 0.3041 -25℃~+85℃ 10mm 2000hrs@85℃ 20mm 4.7uF 450V 55mA@120Hz 5mm ±20% 插件,D10xL20mm Aluminum Electrolyt
C53446705 JVL450V4R7M10X10 1038 0.1989 SMD,D10xL10.5mm Aluminum Electrolytic Capacitors - SMD ROHS
C525420 ECG2WM4R7G12OTBO 935 0.0805 10mm 12mm 4.7uF 450V 5mm 8000hrs@105℃ 95mA@100kHz ±20% 插件,D10xL12mm Aluminum Electrolytic Capac
```

</details>

### 31. agent

<details>
<summary>Call: exec await eval(load(''))(`.venv/bin/python q.py '350V%20fuses' '300V%20fuses' '277V%20fuses' '500V%20...</summary>

`input`:

```
await eval(load(''))(`.venv/bin/python q.py '350V%20fuses' '300V%20fuses' '277V%20fuses' '500V%20fuse' '250mA%20300V' '200mA%20fuse'|grep -Ei '(100mA|125mA|160mA|200mA|250mA|315mA|375mA|0.2A|0.25A)'|head -30; .venv/bin/python get.py C211106 C50396504 C187740; grep -iE '0271|275|710|dimensions' C211106.txt | head -10; grep -iE '431|dimension' C50396504.txt|head`)
```

</details>

<details>
<summary>Output: exec (49 lines)</summary>

```
Script completed
Wall time 1.7 seconds
Output:

C2840858 2010T315mA250V 21722 0.0768 -55℃~+125℃ 130A@250VAC 300V 315mA 4mm 5.08mm 8.5mm 8.5mm Square Fuse 插件,P=5.08mm Disposable fus
250mA%20300V
C130414 BAS521,115 76549 0.1677 16ns 1V@100mA 250mA 300V 30nA@250V 4.5A 500mW Independent SOD-523 Switching Diodes ROHS
C7507541 BAS521-QX 51003 0.1097 1 Independent 1.1V@100mA 150nA@250V 250mA 300V 500mW SC-79 Switching Diodes ROHS
C110231 BAS21J,115 36583 0.0523 1.1V@100mA 150nA@250V 250mA 300V 3A 50ns 550mW Independent SOD-323F Switching Diodes ROHS
C51886195 BAS521WT(TP) 3313 0.0238 -65℃~+150℃ 1 Independent 1.1V@100mA 150nA@250V 250mA 300V 4.5A SOD-523 Schottky Diodes ROHS
C549321 BAW101S,115 3003 0.1705 1.1V@100mA 150nA@250V 2 Independent 250mA 300V 4.5A SOT-363 Diodes - General Purpose ROHS
C39862097 WBC8-1LC 752 5.8664 0.25W 1 1 1:8 22uH 250mA 300V SMD-6P,4.5x4.2mm Power Transformers ROHS
C626652 TN2130K1-G 89 1.0852 -55℃~+150℃ 1 N-channel 2.4V 250mA 25Ω@4.5V 300V 360mW 50pF SOT-23-3 MOSFETs ROHS
C480242 TIP150 52 1.3523 -65℃~+150℃ 150 2.3V 2V@5A,250mA 300V 7A 80W 8V NPN TO-220C Darlington Transistors ROHS
C6285486 TLP3412SRHA4(TPE 5 37.06 -40℃~+125℃ 1 Set Normally Open: 1A (SPST NO) 1Ω 220us 250mA 3.5mA 300V 50us S-VSON-16T(2x6.3) S
C50132491 PWB1040L 1 5.7189 0.25W 1 1 1:4 250mA 25uH 300V SMD-6P,6.8x6.5mm Power Transformers ROHS
200mA%20fuse
C516070 JK-SMD0805-020-30V 430653 0.0312 -40℃~+85℃ 1.2mm 1.5mm 2.2mm 200mA 20ms 30V 4.5Ω 40A 500mA 500mW 500mΩ 0805 Resettable Fuses ROH
C69680 nSMD020-30V 297992 0.045 -40℃~+85℃ 0.9mm 1.8mm 100A 2.7Ω 200mA 3.5mm 30V 350mΩ 460mA 600mW 1206 Resettable Fuses ROHS
C70046 SMD0603-005-24V 172315 0.0405 -40℃~+85℃ 0.8mm 1.6mm 1s 200mA 24V 25Ω 2Ω 40A 500mW 50mA 0603 Resettable Fuses ROHS
C70107 mSMD020 164110 0.0414 -40℃~+85℃ 100A 200mA 30V 350mΩ 400mA 5Ω 800mW 8s 1812 Resettable Fuses ROHS
C7542932 1206L020/30NR 101929 0.031 -40℃~+85℃ 1.9mm 100ms 1mm 2.7Ω 200mA 3.6mm 30V 350mΩ 40A 460mA 800mW 1206 Resettable Fuses ROHS
C20984 SMD1206P020TF 97826 0.092 -40℃~+85℃ 1.9mm 10A 1mm 2.7Ω 200mA 24V 3.6mm 350mΩ 460mA 600mW 80ms 1206 Resettable Fuses ROHS
C2686250 JK-MSMD020-60V 88372 0.0353 -40℃~+85℃ 100A 1mm 200mA 20ms 3.41mm 350mΩ 4.73mm 400mA 5Ω 60V 800mW 1812 Resettable Fuses ROHS
C269125 SMD1812B020TF-J 74054 0.0422 -40℃~+85℃ 1.25mm 200mA 2s 3.41mm 4.73mm 400mA 40A 5Ω 60V 700mΩ 800mW 1812 Resettable Fuses ROHS
C561573 JK-NSMD020-30V 67699 0.0294 1.6mm 200mA 3.2mm 30V 40A 460mA 600mW 80ms 1206 Resettable Fuses ROHS
C883092 BSMD0603-020-16V 57908 0.0625 -40℃~+85℃ 1.05mm 1.85mm 16V 1mm 200mA 3.5Ω 40A 500mA 500mW 550mΩ 600ms 0603 Resettable Fuses RO
C883105 BSMD0805-020-30V 54841 0.0573 -40℃~+85℃ 0.9mm 1.5mm 2.2mm 200mA 20ms 3.5Ω 30V 40A 500mA 500mW 500mΩ 0805 Resettable Fuses ROH
C220145 FSMD020-1206-R 54620 0.0692 -40℃~+85℃ 0.75mm 1.8mm 100A 100ms 2.5Ω 200mA 3.5mm 30V 400mA 400mW 600mΩ 1206 Resettable Fuses 
C7472559 0805L020/24XR 53390 0.0438 -40℃~+85℃ 0.9mm 1.5mm 2.2mm 200mA 20ms 24V 3.5Ω 40A 500mA 500mW 500mΩ 0805 Resettable Fuses ROH
C7472560 0805L020/30XR 51359 0.0451 -40℃~+85℃ 0.9mm 1.5mm 2.2mm 200mA 20ms 3.5Ω 30V 40A 500mA 500mW 500mΩ 0805 Resettable Fuses ROH
C7472525 0603L020/12XR 49948 0.034 -40℃~+85℃ 1.05mm 1.85mm 12V 1mm 200mA 3.5Ω 40A 500mA 500mW 550mΩ 600ms 0603 Resettable Fuses RO
C7472523 0603L020/6XR 49202 0.0469 -40℃~+85℃ 1.05mm 1.85mm 1W 1mm 200mA 3.5Ω 40A 500mA 550mΩ 600ms 6V 0603 Resettable Fuses ROHS
C7472581 1206L020/30NRT 45493 0.1992 -40℃~+125℃ 1.9mm 100ms 10A 1mm 200mA 3.6mm 30V 350mΩ 4.5Ω 500mA 900mW 1206 Resettable Fuses ROH
C50396504 https://datasheet.lcsc.com/datasheet/pdf/41744cd78549de184afc058840b5efc2.pdf
C187740 https://datasheet.lcsc.com/datasheet/pdf/cf0bfef1c02033613cd74932acc07ad0.pdf
C211106 https://datasheet.lcsc.com/datasheet/pdf/9e182e64e40376041c89ec0403499fea.pdf
 CU                                            4032        K     275   G2
  275  275 V
CU4032K11G2                                18      ±10        36        2.5       2750
CU3225K275G2         B72650M0271K072         275      350        400        150            8600 100
CU4032K275G2         B72660M0271K072         275      350      1200         500           21000 250
CU3225K275G2                              430      ±10       710        5.0             50
CU4032K275G2                              430      ±10       710      10.0              95
                                               Dimensions in mm
                                               Dimensions in mm
3225                 Blister           330       1000         CU3225K275G2   B72650M0271K072
     SMDMOV3225K431KL   430(387-473)   275   350   710      10                             40           0.25
     SMDMOV4032K431KL   430(387-473)   275   350   710      25                             80            0.4
```

</details>

### 32. agent

<details>
<summary>Call: exec await eval(load(''))(`head -70 C50396504.txt; grep -inE 'surge|fusing|power' C2997115.txt|tail -1...</summary>

`input`:

```
await eval(load(''))(`head -70 C50396504.txt; grep -inE 'surge|fusing|power' C2997115.txt|tail -12; .venv/bin/python q.py '330uF%2016V' '100nF%20630V%201210' 'SMBJ6.0A' '470uF%2010V' |grep -E '(Solid|Polymer|固态|SMD,D6|SMBJ6.0A |100nF )' |head -24`)
```

</details>

<details>
<summary>Output: exec (111 lines)</summary>

```
Script completed
Wall time 0.7 seconds
Output:

                                                                   塑封贴片压敏电阻器（标准品）




                       塑封贴片压敏电阻器
                         规格承认书
                  客户名称：

                  客户料号：

                  松田料号：

                  日        期：




                       制   作                                  客户确认（签署）
                       李光钦
                       审   核


                       批   准
                                                                               （签认后，敬请惠还一份）
                       胡勇



                                汕头保税区松田电子科技有限公司
                                SHANTOU FREE TRADE ZONE SONGTIAN ELECTRONIC TECHNOLOGY CO.,LTD


     地址:汕头保税区松田科技园东区、松田科技园西区
     电话: 86-754-88266532 传真: 86-754-88266546
     E-mail:[email] 邮编：515071




Revision: 2025-05-19                                     1               Email:[email]    Website:www.songtian.cn

                                              塑封贴片压敏电阻器（标准品）

                                     变更履历表

        序号             日 期     版 本   变更原因                    描        述



           1       2025.5.19   A版     /                    第一次承认




           2




           3




           4




           5
331:                Surge Test                 Combination Wave Generator (1.2/50 μs, 8/20 μs, 2 Ω), apply            test
367:         Do not touch the resistor body or pins directly when power is on, to avoid burn or electric shock.
454:        功率类型 Rated Power (P)                                                      2W
465:        浪涌（仅供参考）Surge（For Reference Only）
477:         Series          Rated Power       Resistance Resistance Operating                             Agency Approvals                      Environmental Status
555:      熔断曲线图（仅供参考）Fusing Time Curve (For Reference Only)
557:      Power & Time curve, showing fusing time at multi-times rated power (ambient temp.: 25 °C ± 2 °C).
564:      Fusing Time (s)
587:                                                                                                      Power (W)
589:      降额曲线（仅供参考）Rated Power Derating Curve (For Reference Only)
592:       When the ambient temp. exceeds 25 ºC, the rated power value declines as the following curve.
598:      Percentage of Rated Power (%)
C19077560 SMBJ6.0A 137595 0.0577 -55℃~+150℃ 10.3V 58.25A@10/1000us 600W@10/1000us 6V 7.37V 800uA IEC 61000-4-2 TVS Unidirectiona
C113976 SMBJ6.0A 27542 0.0599 -65℃~+150℃ 10.3V 58.3A@10/1000us 600W@10/1000us 6V 7.37V 800uA TVS Unidirectional DO-214AA(SMB)
C2759863 SMBJ6.0A 19197 0.0797 10.3V 100uA 58.3A 6.67V 600W@10/1000us 6V TVS Unidirectional DO-214AA(SMB) ESD and Surge Protec
C511906 SMBJ6.0A 18121 0.0653 -55℃~+150℃ 10.3V 58.3A 58.3uA 6.67V 6V TVS Unidirectional DO-214AA(SMB) ESD and Surge Protectio
C353348 SMBJ6.0A 10056 0.0397 -65℃~+150℃ 10.3V 390pF 58.3A@10/1000us 600W@10/1000us 6V 7.37V 800uA TVS SMB ESD and Surge Prot
C2987966 SMBJ6.0A 8253 0.0797 -55℃~+150℃ 10.3V 58.3A@10/1000us 600W@10/1000us 6V 7.67V 800uA TVS DO-214AA(SMB) ESD and Surge 
C908784 SMBJ6.0A 7731 0.0433 -55℃~+150℃ 10.3V 58.3A 6.67V 600W 6V 800uA TVS Unidirectional DO-214AA(SMB) ESD and Surge Prote
C5261751 SMBJ6.0A 3723 0.0415 10.3V 58.25A 6.67V 600W 6V 800uA TVS SMB ESD and Surge Protection (TVS/ESD) ROHS
C3031463 SMBJ6.0A 3554 0.0676 -55℃~+150℃ 10.3V 58.3A 600W 6V 7.67V 800uA TVS Unidirectional SMB(DO-214AA) ESD and Surge Prote
C3001967 SMBJ6.0A 3514 0.0377 10.3V 58.3A 6.67V 600W 6V 800uA Bidirectional IEC 61000-4-2、IEC 61000-4-4 TVS SMB(DO-214AA) ESD
C7473311 SMBJ6.0A 3397 0.0332 10.3V 58.3A 6.67V、7.37V 600W 6V 800uA TVS Unidirectional SMB(DO-214AA) ESD and Surge Protection
C284027 SMBJ6.0A 3349 0.0391 -55℃~+150℃ 10.3V 58.25A 6.67V 600W@10/1000us 6V 800uA TVS Unidirectional SMB(DO-214AA) ESD and 
C2925477 SMBJ6.0A 2997 0.0484 10.3V 58.3A 6.67V 600W 6V 800uA IEC 61000-4-2 TVS Unidirectional SMB(DO-214AA) ESD and Surge Pr
C86364 SMBJ6.0A 2987 0.0822 -55℃~+150℃ 10.3V 58.3A 600W 6V 7.67V 800uA TVS Unidirectional SMB(DO-214AA) ESD and Surge Prote
C50087811 SMBJ6.0A 2979 0.0555 -55℃~+150℃ 10.3V 120uA 58.3A 600W@10/1000us 6V 7.37V TVS SMB ESD and Surge Protection (TVS/ESD)
C5353249 SMBJ6.0A 2897 0.0393 
C47345820 SMBJ6.0A 2896 0.0502 
C52176618 SMBJ6.0A 70MIL KG-TD 2880 0.0386 SMB ESD and Surge Protection (TVS/ESD) ROHS
C726812 SMBJ6.0A 2864 0.0397 -65℃~+150℃ 10.3V 390pF 58.3A@10/1000us 600W@10/1000us 6V 7.37V 800uA TVS Unidirectional DO-214A
C140903 SMBJ6.0A 2774 0.0677 -55℃~+150℃ 10.3V 58.3A 600W@1ms 6V 7.37V 800uA Bidirectional TVS SMB-FL ESD and Surge Protectio
C53058597 SMBJ6.0A 2651 0.0504 -55℃~+150℃ 10.3V 58.3A 600W@10/1000us 6V 7.37V 800uA TVS Unidirectional SMBG ESD and Surge Prot
C3012489 SMBJ6.0A 2452 0.0427 10.3V 500uA 58.3A@10/1000us 600W@10/1000us 6V 7.37V TVS Unidirectional SMB(DO-214AA) ESD and Su
C699023 SMBJ6.0A 2312 0.094 -55℃~+150℃ 10.3V 58.3A 600W 6V 7.37V 800uA TVS Unidirectional DO-214AA(SMB) ESD and Surge Prote
C83270 SMBJ6.0A 2292 0.1703 -65℃~+150℃ 10.3V 46nA 58.3A 6.67V 600W 6V IEC 61000-4-2 TVS Unidirectional DO-214AA ESD and Sur
```

</details>

### 33. agent

<details>
<summary>Call: exec await eval(load(''))(`.venv/bin/python q.py '330uF%2016V' '100nF%20630V%201210' '470uF%2010V' |gr...</summary>

`input`:

```
await eval(load(''))(`.venv/bin/python q.py '330uF%2016V' '100nF%20630V%201210' '470uF%2010V' |grep -E '(Solid|Polymer|固态|SMD,D6|100nF )' |head -16; sed -n '555,590p' C2997115.txt; grep -n '3225' C50396504.txt|head -10; grep -A4 '023' C42379244.txt|head; grep -i 'auto.restart' pi.txt|tail -10`)
```

</details>

<details>
<summary>Output: exec (76 lines)</summary>

```
Script completed
Wall time 0.2 seconds
Output:

C692295 FM32X104K631EGG 11816 0.123 100nF 630V X7R ±10% 1210 Multilayer Ceramic Capacitors MLCC - SMD/SMT ROHS
C2905788 FM32X104K631EFG 6900 0.0954 100nF 630V X7R ±10% 1210 Multilayer Ceramic Capacitors MLCC - SMD/SMT ROHS
C1322392 1210B104K631NT 5832 0.1967 100nF 630V X7R ±10% 1210 Multilayer Ceramic Capacitors MLCC - SMD/SMT ROHS
C342668 C3225X7T2J104KT000N 4717 0.3916 100nF 630V X7T ±10% 1210 Multilayer Ceramic Capacitors MLCC - SMD/SMT ROHS
C2902776 C1210X104K631T 2025 0.1721 100nF 630V X7R ±10% 1210 Multilayer Ceramic Capacitors MLCC - SMD/SMT ROHS
C22374890 CGA1210X7R104K631QT 1612 0.1318 100nF 630V X7R ±10% 1210 Multilayer Ceramic Capacitors MLCC - SMD/SMT ROHS
C2179385 C1210X104KBRAC7800 207 0.3313 100nF 630V X7R ±10% 1210 Multilayer Ceramic Capacitors MLCC - SMD/SMT ROHS
C2991390 1210B104K631CT 91 0.1036 100nF 630V X7R ±10% 1210 Multilayer Ceramic Capacitors MLCC - SMD/SMT ROHS
C2182036 C1210X104KBRACAUTO 15 0.3508 100nF 630V X7R ±10% 1210 Multilayer Ceramic Capacitors MLCC - SMD/SMT ROHS
C2181199 C1210C104KBRACAUTO 10 0.2228 100nF 630V X7R ±10% 1210 Multilayer Ceramic Capacitors MLCC - SMD/SMT ROHS
C784432 NM1210B104K631CEMN 5 0.1069 100nF 630V ±10% 1210 Multilayer Ceramic Capacitors MLCC - SMD/SMT ROHS
C3849984 C1210C104KBRAC7800 2 0.378 100nF 630V X7R ±10% 1210 Multilayer Ceramic Capacitors MLCC - SMD/SMT ROHS
C6565120 GCJ32DR7LV104KW01L 2 0.3106 100nF 630V X7R ±10% 1210 Multilayer Ceramic Capacitors MLCC - SMD/SMT ROHS
C556219 SPT1CM331E09OR 16750 0.1031 -55℃~+105℃ 16V 2.5mm 2000hrs@105℃ 330uF 6.3mm 9mm ±20% 插件,D6.3xL9mm Polymer Aluminum Capacitors
C7461238 126RV0107 11742 0.0638 -55℃~+105℃ 16V 170mA 2000hrs@105℃ 330uF 6.3mm 7.7mm ±20% SMD,D6.3xL7.7mm Aluminum Electrolytic 
C106467 SPT1CM331E09O00R 11233 0.1397 -55℃~+125℃ 16V 2.5mm 2000hrs@125℃ 330uF 6.3mm 9mm ±20% 插件,D6.3xL9mm Polymer Aluminum Capacitors
      熔断曲线图（仅供参考）Fusing Time Curve (For Reference Only)
      线绕熔断电阻在不同功率倍数下熔断时间曲线如下所示。
      Power & Time curve, showing fusing time at multi-times rated power (ambient temp.: 25 °C ± 2 °C).

                                      70

                                      60

                                      50
      Fusing Time (s)
          熔断时间




                                       40

                                       30

                                      20

                                       10

                                       0
                                        32              36                 40               44               48             52               56                 60                64
                                                                                                        功率
RXF




                                                                                                                                                                                                              RXF
                                                                                                      Power (W)

      降额曲线（仅供参考）Rated Power Derating Curve (For Reference Only)
       当元器件周围的环境温度超过25 °C时，额定功率随着环境温度的上升而下降情况如下图所示。
113:             SMD       MOV       3225       K       511        K           L
126:                             3225≈8.0*6.3mm
143:                 产品储存             3225                          4032
161:                                     2       3225        本体尺寸                8.0*6.3mm
173:                                                                              3225:CQC25001467314
198:                           3225 产品尺寸(mm)               4032 产品尺寸(mm)
219:                           3225 焊盘尺寸(mm)               4032 焊盘尺寸(mm)
242:     SMDMOV3225K201KL   200(180-220)   130   170   340      10                             17           0.25
245:     SMDMOV3225K221KL   220(198-242)   140   180   360      10                             20           0.25
248:     SMDMOV3225K241KL   240(216-264)   150   200   395      10                             21           0.25
and enters auto-restart when a current ≥IBPSD is delivered into the
uses auto-restart that is triggered by a current >IBPSD into the BYPASS               overvoltage condition during the power MOSFET on-time by monitor­
ing a Zener diode from the output supply to the BYPASS pin. The                       will go into auto- auto-restart mode if the FEEDBACK pin current
will trigger the auto-restart and protect the power supply from
non-isolated supply is acceptable.                                               50 ms period, LinkSwitch-TN2 will enter auto-restart, limiting the
   to auto-restart) and highest ambient temperature.
Auto-Restart                                            TJ = 25 °C
Auto-Restart                               TJ = 25 °C
Auto-Restart
G. Auto-restart on time has the same temperature characteristics as the oscillator (inversely proportional to frequency).
```

</details>

### 34. agent

<details>
<summary>Call: exec await eval(load(''))(`.venv/bin/python q.py '250mA%20fuses' '125mA%20fuses' '160mA%20fuses' '0461...</summary>

`input`:

```
await eval(load(''))(`.venv/bin/python q.py '250mA%20fuses' '125mA%20fuses' '160mA%20fuses' '0461.' '0679' 'fuse%20315mA' 'fuse%20250mA%20250V' |grep -Ei 'Disposable|2410|SMD.*fuse'|grep -ivE 'resettable|0V 125V'|head -30; sed -n '196,235p' C50396504.txt; .venv/bin/python q.py '470uF%2010V' '330uF%2010V' |grep -iE 'polymer|固态'|head -10`)
```

</details>

<details>
<summary>Output: exec (80 lines)</summary>

```
Script completed
Wall time 1.6 seconds
Output:

C206983 0466.125NRHF 47036 0.084 -55℃~+90℃ 0.00064 1.6mm 125V 125V 125mA 3.2mm 50A Surface Mount Fuse 1206 Disposable fuses ROHS
C178921 0251.125NRT1L 11116 0.3272 -55℃~+125℃ 0.00174 125V 125mA 2.8mm 50A、300A 7.1mm Resistor Fuse 插件,D2.8xL7.1mm Disposable fuse
C187553 0451.125MRL 3711 0.659 -55℃~+125℃ 0.00286 125V 125V 125mA 2.5mm 50A 6.1mm Surface Mount Fuse 2410 Disposable fuses ROH
C597642 F0603G0R12FNTR 1074 0.7442 -55℃~+125℃ 125mA 0603 Disposable fuses ROHS
C151082 0216.125MXP 210 0.5852 -55℃~+125℃ 0.00546 1.5kA 125mA 20mm 250V 5.2mm Ceramic Tube Fuse D5.2xL20mm Disposable fuses RO
C3161935 0217.125MXP 197 0.4311 -55℃~+125℃ 0.005 125mA 20mm 250V 35A 5mm Glass Tube Fuse 插件,D5.6xL21.5mm Disposable fuses ROHS
C3670641 0242.125UR 75 2.2489 -40℃~+125℃ 0.001026 125mA 250V 250V 3.02mm 4kA 8.4mm Surface Mount Fuse D3.02xL8.4mm Disposable
C3158362 0251.125NAT1L 20 2.0243 -55℃~+125℃ 125V 125V 125mA 50A、300A 插件,D2.8xL7.1mm Disposable fuses ROHS
C178820 39601250000 2 0.3454 -40℃~+85℃ 0.05 100A 125V 125mA 4mm 5.08mm 8.5mm 8mm Square Fuse 插件,P=5.08mm Disposable fuses RO
C2840858 2010T315mA250V 21722 0.0768 -55℃~+125℃ 130A@250VAC 300V 315mA 4mm 5.08mm 8.5mm 8.5mm Square Fuse 插件,P=5.08mm Disposable fus
C2995763 SPT478T315mA250V 1999 0.0586 -55℃~+125℃ 0.5 0.6mm 125V 150A@250VAC 250V 315mA 8.4mm Square Fuse 插件,P=5.08mm Disposable fuses
C529781 2009T315mA250V 1494 0.094 -25℃~+125℃ 0.345 250V 315mA 35A 4mm 5.08mm 8.3mm 8.5mm Square Fuse 插件,P=5.08mm Disposable fuses
C178876 0218.315MXP 478 0.2053 -55℃~+125℃ 1.11 20mm 250V 315mA 35A 5.2mm Glass Tube Fuse D5.2xL20mm Disposable fuses ROHS
C187554 0451.315MRL 64 0.5688 -55℃~+125℃ 0.0311 125V 125V 2.5mm 315mA 50A 6.1mm Surface Mount Fuse 2410 Disposable fuses ROHS
C142736 0217.315MXP 26 0.162 -55℃~+125℃ 0.11 21.5mm 250V 315mA 35A@250VAC 5.2mm Glass Tube Fuse D5.2xL20mm Disposable fuses 
C142668 0618.315MXP 4 0.0882 -55℃~+125℃ 1.11 20mm 250V 315mA 35A@250VAC 5.2mm Glass Tube Fuse D5.2xL20mm Disposable fuses RO
C178875 0218.250MXP 825 0.2569 -55℃~+125℃ 0.5405 20mm 250V 250mA 35A@250VAC 5.2mm Glass Tube Fuse D5.2xL20mm Disposable fuses 
C529780 2009T250mA250V 512 0.1289 -25℃~+125℃ 0.129 250V 250mA 35A 4mm 5.08mm 8.3mm 8.5mm Square Fuse 插件,P=5.08mm Disposable fuses
C3157864 0034.6008 509 1.6441 -40℃~+85℃ 250V 250mA 35A 插件 Disposable fuses ROHS
C456217 0216.250MXEP 274 0.8098 -55℃~+125℃ 0.0135 1.5kA 21.5mm 250V 250mA 5.6mm Ceramic Tube Fuse 插件,D5.6xL21.5mm Disposable fu
C178916 0242.250UR 184 1.926 -40℃~+125℃ 0.00579 250V 250mA 3mm 4kA 8.4mm Surface Mount Fuse D3xL8.4mm Disposable fuses ROHS
C178846 0216.250MXP 34 0.6967 -55℃~+125℃ 0.0135 1.5kA 20mm 250V 250mA 5.2mm Ceramic Tube Fuse D5.2xL20mm Disposable fuses ROH
C151137 0467.250NRHF 65031 0.0763 -55℃~+90℃ 0.0014 0.8mm 1.6mm 250mA 32V 32V 50A Surface Mount Fuse 0603 Disposable fuses ROHS
C136325 JFC0603-0250FS 29352 0.0595 -55℃~+125℃ 0.00042 0.8mm 1.6mm 250mA 32V 32V 50A Surface Mount Fuse 0603 Disposable fuses ROHS
C83557 0466.250NRHF 22881 0.11 -55℃~+90℃ 0.0022 1.6mm 125V 125V 250mA 3.2mm 50A Surface Mount Fuse 1206 Disposable fuses ROHS
   七、 外观尺寸
       产品尺寸
                           3225 产品尺寸(mm)               4032 产品尺寸(mm)

                           L        8.0±0.2            L        10.75±0.2

                           W        6.3±0.2            W         8.2±0.2

                           H        4.6±0.2            H         4.6±0.2

                           W1       3.0±0.3            W1        3.0±0.3

                           L1       8.5±0.2            L1       11.25±0.2

                           L2       5.5±0.2            L2        8.05±0.2

                           L3       1.5±0.2            L3        1.6±0.2




       焊盘尺寸

                           3225 焊盘尺寸(mm)               4032 焊盘尺寸(mm)

                           尺寸        8.0*6.3       尺寸            10.75*8.2

                           a        4.5±0.2            a          6.5±0.2

                           b        3.5±0.2            b          3.5±0.2

                           c        4.5±0.2            c          4.5±0.2




Revision: 2025-05-19   5        Email:[email]        Website:www.songtian.cn

                                                             塑封贴片压敏电阻器（标准品）

   八、 电气特性
C698160 SPT1AM471E08OR 18491 0.0836 -55℃~+105℃ 10V 2.5mm 2000hrs@105℃ 470uF 6.3mm 8mm ±20% 插件,D6.3xL8mm Polymer Aluminum Capacitors
C5246516 HV1A477M0607PZ 6277 0.1827 -55℃~+105℃ 10V 2.2mm 2000hrs 470uF 6.3mm 7.7mm ±20% SMD,D6.3xL7.7mm Polymer Aluminum Capacitors
C250114 OVZ471M1ATR-1008 5539 0.3234 -55℃~+105℃ 10V 10mm 2000hrs@105℃ 3.8A@100kHz 470uF 7.7mm ±20% SMD,D10xL7.7mm Polymer Aluminum C
C53237865 R6RL010471C077MH0XX 5475 0.1087 SMD,D6.3xL7.7mm Polymer Aluminum Capacitors ROHS
C2920645 ORZ331M1ABK-0608 5531 0.1238 -55℃~+105℃ 10V 2.5mm 2000hrs@105℃ 330uF 6.3mm 8mm ±20% 插件,D6.3xL8mm Polymer Aluminum Capacitors
C5246612 3310100612R00 5001 0.0679 -55℃~+105℃ 10V 12mm 2.5mm 2000hrs@105℃ 330uF 6.3mm ±20% 插件,D6.3xL12mm Polymer Aluminum Capacito
C697724 SPT1AM331E07OR 3203 0.1009 -55℃~+105℃ 10V 2.5mm 2000hrs@105℃ 330uF 6.3mm 7mm ±20% 插件,D6.3xL7mm Polymer Aluminum Capacitors
C433208 PCG1A331MCL1GS 1798 1.1294 -55℃~+105℃ 10V 2000hrs@105℃ 23mΩ 3.1A@100kHz 330uF 7mm 8mm Polymer ±20% SMD,D8xL7mm Polymer Alu
C556208 SPT1AM331E08OR 1562 0.1107 -55℃~+105℃ 10V 2.5mm 2000hrs@105℃ 330uF 6.3mm 8mm ±20% 插件,D6.3xL8mm Polymer Aluminum Capacitors
C697725 SPE1AM331E08OL 1000 0.0995 -55℃~+105℃ 10V 2.5mm 330uF 5000hrs@105℃ 6.3mm 8mm ±20% 插件,D6.3xL8mm Polymer Aluminum Capacitors
```

</details>

### 35. agent

<details>
<summary>Call: exec await eval(load(''))(`.venv/bin/python get.py C53446705 C5246516 C692295 C511906 C19189224 C46656...</summary>

`input`:

```
await eval(load(''))(`.venv/bin/python get.py C53446705 C5246516 C692295 C511906 C19189224 C46656393; grep -nE '7.7|HV1A477|470' C5246516.txt|head -15; grep -inE '熔断|fusing|倍|surge' C19189224.txt|head; grep -iE '10.5|4R7' C53446705.txt|tail -12; grep -A5 'Auto-Restart *TJ' pi.txt; grep -A3 -i 'Minimal Capacitor' pi.txt; grep -E 'VREF|Vref' C190245.txt |grep '2.49'|head`)
```

</details>

<details>
<summary>Output: exec (52 lines)</summary>

```
Script completed
Wall time 1.8 seconds
Output:

C5246516 https://datasheet.lcsc.com/datasheet/pdf/7a39fadd0d7c98fa8441bce301416512.pdf
C692295 https://datasheet.lcsc.com/datasheet/pdf/8aced6bf19551db75d1c722c291966af.pdf
C53446705 https://datasheet.lcsc.com/datasheet/pdf/54d00b9f392a2ae2e2fb97c15eaabc5f.pdf
C511906 https://datasheet.lcsc.com/datasheet/pdf/e4acf0486a70b499d9d23d8260a3186f.pdf
C19189224 'NoneType' object is not subscriptable
62:                                                             6.3×5.8 6.3×7.7        8×10.5        10×10.5
67:                                                       L          5.8     7.7        10.5        10.5
89:             330    6.3*7.7        0.10         500                25                    2550             HV0E337M0607PZ
91:     2.5V    390    6.3*7.7        0.10         500                25                    2650             HV0E397M0607PZ
93:             470    6.3*7.7        0.10         500                22                    2750             HV0E477M0607PZ
105:             470    6.3X7.7        0.12         592                25                    2750             HV0J477M0605PZ
107:             560    6.3X7.7        0.12         705                25                    3100             HV0J567M0607PZ
109:     6.3     680    6.3X7.7        0.12         857                25                    3500             HV0J687M0607PZ
111:                    6.3X7.7                                        22                    3750             HV0J827M0607PZ
127:                    6.3X7.7                                        35                    2150             HV1A227M0607PZ
129:                    6.3X7.7                                        32                    2350             HV1A337M0607PZ
133:                    6.3X7.7                                        32                    2600             HV1A477M0607PZ
134:     10V     470                   0.12         940
135:                    8X10.5                                         28                    3100             HV1A477M0810PZ
174:             6.3X7.7         0.12         500                38                   2100            HV1C157M0607PZ
grep: C19189224.txt: No such file or directory
                        5.6                 10X10.5                   220           0.20    JVL400V5R6M10X10
                        6.8                 10X10.5                   230           0.20    JVL400V6R8M10X10
                        8.2                 10X10.5                   240           0.20    JVL400V8R2M10X10
                         1                 6.3X10.5                   80            0.20     JVL450V1M6X10
                        1.5                6.3X10.5                   90            0.20    JVL450V1R5M6X10
                        2.2                6.3X10.5                   100           0.20    JVL450V2R2M6X10
                        2.7                 8X10.5                    115           0.20    JVL450V2R7M8X10
                        3.3                 8X10.5                    120           0.20    JVL450V3R3M8X10
                        3.9                 8X10.5                    135           0.20    JVL450V3R9M8X10
                        4.7                 10X10.5                   160           0.20    JVL450V4R7M10X10
                        5.6                 10X10.5                   190           0.20    JVL450V5R6M10X10
                        6.8                 10X10.5                   215           0.20    JVL450V6R8M10X10
Auto-Restart                                            TJ = 25 °C
                              t AR(ON)                                                       50            ms
ON-Time                                                 See Note G

                                                                  First Off Period          150
Auto-Restart                               TJ = 25 °C
                              t AR(OFF)                                                                    ms
OFF-Time                                   See Note G           Subsequent Periods          1500

Auto-Restart
                              DC AR               Subsequent Periods                         3             %
                                       Nominal BP/M Pin                   Minimal Capacitor Value
                                        Capacitor Value
                                                                          Min                 Max
                                              0.1 mF                  -60%                  +100%
```

</details>

### 36. agent

<details>
<summary>Call: exec await eval(load('w'))(['site:schurter.com 250V fuse 253V 230 V rated voltage 10% IEC 60127','site...</summary>

`input`:

```
await eval(load('w'))(['site:schurter.com 250V fuse 253V 230 V rated voltage 10% IEC 60127','site:littelfuse.com 250V fuse 230V +10% rated voltage 253 fuse selection IEC'])
```

</details>

<details>
<summary>Output: exec (5 lines)</summary>

```
Script completed
Wall time 2.0 seconds
Output:

"®\nPOWR-SPEED   FUSES\nAPPLICATION GUIDE (https://www.littelfuse.com/~/media/electrical/application-notes/littelfuse-powr-speed-technical-applications-guide.pdf#page=22)\nciteturn2search12 [wordlim: 200] Published: 2.3 years ago; specifications such as rated voltage, rated current, interrupting rating, and melting and total clearing l2t ratings, ...\nRated voltage of a fuse is the maximum ac or dc voltage at which the fuse is designed to operate. ...\nThe ac voltage rating on the fuse label is the maximum open circuit rms voltage for which the fuse can be safely ...\nBut it’s also important to note that fuses used in dc circuits must be specifically rated for dc applications. ...\nThe ac voltage rating of a fuse is determined by testing at a frequency between 45 Hz and 62 Hz per UL and IEC\nPOWR-SPEED® Fuses\n4.0 SIZING GUIDELINES\nThe proper selection of high-speed fuses involves greater understanding and consideration of its product \nspecifications such as rated voltage, rated current, interrupting rating, and melting and total clearing l2t ratings, \nand then sizing them appropriately to various application conditions. In this section, general industrial guidelines \nare discussed for sizing high-speed fuse specifications based on these influencing application conditions.\n4.1 Rated Voltage\nRated voltage of a fuse is the maximum ac or dc voltage at which the fuse is designed to operate. Fuses may be \nrated for ac only, dc only, or both ac and dc. A fuse’s voltage rating must equal or exceed the application voltage \nwhere the fuse will be installed.\nThe ac voltage rating on the fuse label is the maximum open circuit rms voltage for which the fuse can be safely \napplied. But it’s also important to note that fuses used in dc circuits must be specifically rated for dc applications. \nThe dc voltage rating on the fuse label is the maximum dc voltage where the fuse can be safely applied.\n----------------------------------------------------------------------- [... 1800 more characters]
```

</details>

### 37. agent

<details>
<summary>Call: exec await eval(load(''))(`.venv/bin/python q.py 'RXF-1WS'|grep 0309; .venv/bin/python get.py C4665639...</summary>

`input`:

```
await eval(load(''))(`.venv/bin/python q.py 'RXF-1WS'|grep 0309; .venv/bin/python get.py C46656394 C46656395; grep '描 述' C4665639?.txt; sed -n '55,80p' C5246516.txt; sed -n '977,990p' pi.txt; grep -i 'peak current' pi.txt|tail`)
```

</details>

<details>
<summary>Output: exec (65 lines)</summary>

```
Script completed
Wall time 1.0 seconds
Output:

C46656393 RXF-1WS-22R-J-0309 23237 0.0217 MELF-0309 Chip Resistor - Surface Mount ROHS
C46656396 RXF-1WS-100R-J-0309 5104 0.0205 
C46656392 RXF-1WS-20R-J-0309 4829 0.0207 MELF-0309 Chip Resistor - Surface Mount ROHS
C46656390 RXF-1WS-10R-J-0309 2539 0.0202 
C46656391 RXF-1WS-15R-J-0309 2511 0.0202 
C46656388 RXF-1WS-5.1R-J-0309 2472 0.0202 MELF-0309 Chip Resistor - Surface Mount ROHS
C46656384 RXF-1WS-1R-J-0309 2442 0.0197 
C19189222 RXF-1WS-0R-0309 2000 0.034 -25℃~+155℃ 0Ω 1W Wirewound Resistor ±5% SMD,9.5x4.5mm Chip Resistor - Surface Mount ROHS
C19189221 RXF-1WS-22R-0309 1448 0.034 -25℃~+155℃ 1W 22Ω 250V Wirewound Resistor ±250ppm/℃ SMD,9.5x4.5mm Chip Resistor - Surface Mount
C19189224 RXF-1WS-51R-0309 1420 0.034 -25℃~+155℃ 1W 250V 51Ω Wirewound Resistor ±250ppm/℃ SMD,9.5x4.5mm Chip Resistor - Surface Mount
C19189225 RXF-1WS-20R-0309 960 0.034 -25℃~+155℃ 1W 20Ω 250V Wirewound Resistor ±250ppm/℃ SMD,9.5x4.5mm Chip Resistor - Surface Mount
C46656385 RXF-1WS-2.2R-J-0309 394 0.0197 
C46656389 RXF-1WS-6.8R-J-0309 300 0.0204 MELF-0309 Chip Resistor - Surface Mount ROHS
C46656394 https://datasheet.lcsc.com/datasheet/pdf/485ae829a4aeb66ae8477568afe768e1.pdf
C46656395 https://datasheet.lcsc.com/datasheet/pdf/ba24b6b8adf1788bd3ef1e9b3e4bb853.pdf
C46656393.txt:产 品 描 述：                             RXF-1WS-22R-J-0309(双帽）
C46656394.txt:产 品 描 述：                             RXF-1WS-33R-J-0309(双帽）
C46656395.txt:产 品 描 述：                             RXF-1WS-47R-J-0309(双帽）
C46656396.txt:产 品 描 述：                             RXF-1WS-100R-J-0309(双帽）
                                                      Dissipation Factor                        specified
                                                                                            不超过指定值的150%

Srequency Coefficient For Ripple Current （纹波电流的频率系数）
 Frequency    120Hz≤freq.<10KHz 1KHz≤freq.<10KHz   10KHz≤freq.<100KHz       100KHz≤freq.<300KHz
Coefficient         0.05               0.3                 0.7                          1
                                                   ▲尺寸图 D                                    MM
                                                             6.3×5.8 6.3×7.7        8×10.5        10×10.5
                                                       A          6.6     6.6        8.3         10.3
                                                       B          6.6     6.6        8.3         10.3
                                                       C          2.4     2.4        2.9         3.2
                                                       P          2.2     2.2        3.1         4.5
                                                       L          5.8     7.7        10.5        10.5
                                                       W            0.5-0.8              0.8-1.1
                                                                                                                  1

                                 贴片式导电高分子固态电容器
                                Chip conductive polymer solid state capacitor
                                                                                                         CDHV


HV 系列 HV series
.105℃、2,000 小时寿命保证 105℃, 2,000 hours life guarantee
.‧   极低等效串联电阻(ESR) Very low equivalent Series Resistance (ESR)

 符合 RoHS 和 REACH 指令 Comply with the RoHS and REACH directives
◆特性参数表 Characteristic parameter list
     VRISE = 40 V (VDR = 50 V), for LNK3206/05/04 and as the time from VFALL = 32 V to VRISE = 30 V on rising edge (VDR = 35 V), for LNK3202.


                                                                           Tolerance Relative to
                                       Nominal BP/M Pin                   Minimal Capacitor Value
                                        Capacitor Value
                                                                          Min                 Max
                                              0.1 mF                  -60%                  +100%
                                               1 mF                   -50%                  +100%




   14
DRAIN Pin Peak Current: LNK3202...................................... 200 mA(2)
```

</details>

### 38. agent

<details>
<summary>Call: exec await eval(load(''))(`.venv/bin/python - &lt;&lt;'PY' for a,b in [(94,44),(94,20),(94,94),(94,61)]: for...</summary>

`input`:

```
await eval(load(''))(`.venv/bin/python - <<'PY'
for a,b in [(94,44),(94,20),(94,94),(94,61)]:
 for u in (3.76,5.44,6.56):
  import math
  v=358
  for i in range(5000):
   w=358+1000*math.exp(-i*.1/73)
   v+=max(0,min((710-v)/b,(w-v)/(a+b+2)))*.1/u
  print(a,b,u,v)
PY
.venv/bin/python q.py 'JVL450V' 'RXF-1WS-47R' 'RXF-1WS-33R' '100uH%20power%20inductor' | head -20; grep -n 'ESR\\|impedance' C53446705.txt`)
```

</details>

<details>
<summary>Output: exec (36 lines)</summary>

```
Script completed
Wall time 0.8 seconds
Output:

94 44 3.76 458.97067873426033
94 44 5.44 432.8089911498695
94 44 6.56 421.9217994871441
94 20 3.76 474.9395751097127
94 20 5.44 445.3076851816159
94 20 6.56 432.8612763619013
94 94 3.76 432.8031164345658
94 94 5.44 412.8978301358751
94 94 6.56 404.70229010591635
94 61 3.76 449.61795600229385
94 61 5.44 425.60715899305376
94 61 6.56 415.6613616007026
RXF-1WS-47R
0
RXF-1WS-33R
0
JVL450V
2
C53446704 JVL450V2R2M6X10 7358 0.111 SMD,D6.3xL10.5mm Aluminum Electrolytic Capacitors - SMD ROHS
C53446705 JVL450V4R7M10X10 1038 0.1989 SMD,D10xL10.5mm Aluminum Electrolytic Capacitors - SMD ROHS
100uH%20power%20inductor
100
C2894722 SMMS0650-101M 96683 0.1762 1.5A 100uH 2A 720mΩ Molded Inductor ±20% SMD,7.1x6.6mm Power Inductors ROHS
C341060 YNR6028-101M 96548 0.081 100uH 500mΩ 650mA 650mA Magnetic Shielded Inductor ±20% SMD,6x6mm Power Inductors ROHS
C41408553 ZECD43-101K 71452 0.031 1.19Ω 100uH 440mA Unshielded Inductor ±10% SMD,4.5x4mm Power Inductors ROHS
C10150 SMDRI127-101MT 65246 0.2279 1.7A 100uH 220mΩ 3.5A Magnetic Shielded Inductor ±20% SMD,12.3x12.3mm Power Inductors ROHS
C341083 YNR8040-101M 51177 0.1572 1.15A 100uH 1A 290mΩ Magnetic Shielded Inductor ±20% SMD,8x8mm Power Inductors ROHS
C76836 NLV32T-101J-PF 46920 0.0623 100uH 10Ω 40mA Magnetic Shielded Inductor ±5% 1210 Power Inductors ROHS
C2962892 PSPMAA0805-101M-ANP 38850 0.3208 100uH 2.5A 272mΩ 3A ±20% SMD,8.5x8mm Power Inductors ROHS
C168095 FNR6045S101MT 32783 0.071 100uH 1A 563mΩ 880mA Magnetic Shielded Inductor ±20% SMD,6x6mm Power Inductors ROHS
C54620280 ANR6028T101M 26496 0.0815 SMD,6x6mm Power Inductors ROHS
C341070 YNR6045-101M 22459 0.0795 100uH 433mΩ 800mA 950mA Magnetic Shielded Inductor ±20% SMD,6x6mm Power Inductors ROHS
```

</details>

### 39. agent

The input design now uses fusible wirewound resistors, a 275 VAC varistor, and two series rectifiers. The second rectifier protects the reservoir from reverse charging if one diode shorts. I’m checking the capacitor’s surge headroom and the filter response before placing the parts.

<details>
<summary>Call: exec await eval(load(''))(`date; sed -n '60,85p' C467163.txt; grep -n 'Isat\\|Irms\\|102M' C467163.txt...</summary>

`input`:

```
await eval(load(''))(`date; sed -n '60,85p' C467163.txt; grep -n 'Isat\\|Irms\\|102M' C467163.txt|tail -10; grep -i 'isol\\|capacitance\\|turn.on\\|rise\\|fall\\|response' C42379244.txt |head -21; grep -E 'RDS|DSS|time|Time' pi.txt|grep -E 'DSS|RDS|ns'|head -22; .venv/bin/python q.py '1uF%2025V%200805%20X7R' '1k%200603%201%' |head -10`)
```

</details>

<details>
<summary>Output: exec (71 lines)</summary>

```
Script completed
Wall time 0.7 seconds
Output:

Tue Dec 29 03:27:13 UTC 2026
◆外观尺寸：                                                Shape and Dimensions(dimensions are in mm)：

  Fig.1




  Fig.2




                                                                                Recommended
                                                                                Land Pattern
                                                            ITEM
     Part No
                 Shap        A       B                C       D         E           F          G        H
                  e                                         0.8±0.2   1.0±0.2
   SMNR201610    Fig.1   2.0±0.3   1.6±0.3       1.08 Max                         0.7 Typ   0.7 Typ   1.7 Typ
   SMNR252012    Fig.1   2.5±0.2   2.0±0.2        1.2 Max   0.8±0.2   1.5±0.2    0.85 Typ   0.8 Typ   2.0 Typ
    SMNR3010     Fig.2   3.0±0.3   3.0±0.3        1.0 Max   1.5±0.2   2.5±0.2     0.8 Typ   1.5 Typ   2.7 Typ
    SMNR3012     Fig.2   3.0±0.3   3.0±0.3        1.2 Max   1.5±0.2   2.5±0.2     0.8 Typ   1.5 Typ   2.7 Typ
    SMNR3015     Fig.2   3.0±0.3   3.0±0.3        1.5 Max   1.5±0.2   2.5±0.2     0.8 Typ   1.5 Typ   2.7 Typ
    SMNR4010     Fig.2   4.0±0.3   4.0±0.3        1.0 Max   2.1±0.2   3.3±0.2     1.1 Typ   1.9 Typ   3.7 Typ
    SMNR4012     Fig.2   4.0±0.3   4.0±0.3        1.2 Max   2.1±0.2   3.3±0.2     1.1 Typ   1.9 Typ   3.7 Typ
    SMNR4018     Fig.2   4.0±0.3   4.0±0.3        1.8 Max   2.1±0.2   3.3±0.2     1.1 Typ   1.9 Typ   3.7 Typ
31:● 电流:HP4284+42841A                                      ● Isat & Irms: HP4284+42841A
524:  SMNR6045-102M          1000      ±20%        4.500               5.850           0.30            0.30
564:  SMNR8040 -102M         1000       ±20%        2.800              3.640            0.40               0.35
596:  SMNR8060 -102M           1000       ±20%          2.71              3.870            0.60           0.37
599:● Rated DC Current：The less value which is Isat or Irms.
      * High input-output isolation voltage
      *1 Isolation Voltage                                      Viso           3,750          Vrms
         Isolation voltage shall be measured using the following method.
         (2) The isolation voltage tester with zero-cross circuit shall be used.
                       Terminal Capacitance        Ct        —      30      250   pF   V=0, f=1KHz
  CHARACTERISTICS      Isolation Resistance       Riso      51010 11011   —     
                       Floating Capacitance        Cf        —      0.6      1    pF   V=0, f=1MHz
                       Response Time (Rise)         tr       —       4      18    s
                       Response Time (Fall)         tf       —       3      18    s
        Fig.9 Collector Dark Current vs.                                                                   Fig.10 Response Time vs. Load
                                                                                                                               Response time ( s)
        Fig.11 Frequency Response                                                                          Test Circuit for Response Time
                                                                                                           Test Circuit for Frequency Response
diode with a reverse recovery time (tRR) of approximately 75 ns,                 device under the following assumed conditions:
time tRR ≤75 ns should be used at a temperature of 70 °C or below.          higher than the current values stated below.
For CCM an ultrafast diode with reverse recovery time tRR ≤35 ns                          LNK3205                             269 mA
be verified for proper functionality on the bench. The following         This ensures adequate margin due to variations in RDS(ON) from
   recovery time of 75 ns or better are recommended only for             Alternatively, the ambient temperature may be raised to indicate
Minimum On-Time               tON(MIN)                                                                     ns
                              RDS(ON)                                                                       W
                                IDSS                                    LNK3205                    70      mA
Breakdown Voltage             BVDSS                                                  725                    V
A. Total current consumption is the sum of IS1 and IDSS when FEEDBACK pin voltage is = 2.1 V (MOSFET not switching) and the sum of IS2 and
     IDSS when FEEDBACK pin is shorted to SOURCE (MOSFET switching).
Power Integrations reserves the right to make changes to its products at any time to improve reliability or manufacturability. Power Integrations
1k%200603%201%
0
1uF%2025V%200805%20X7R
57
C116352 CL21B105KAFNNNE 222793 0.0407 1uF 25V X7R ±10% 0805 Multilayer Ceramic Capacitors MLCC - SMD/SMT ROHS
C89190 0805B105K250NT 198695 0.0205 1uF 25V X7R ±10% 0805 Multilayer Ceramic Capacitors MLCC - SMD/SMT ROHS
C91186 CC0805KKX7R8BB105 176726 0.051 1uF 25V X7R ±10% 0805 Multilayer Ceramic Capacitors MLCC - SMD/SMT ROHS
C45359957 CGA0805X7R105K250KT 83986 0.0294 1uF 25V X7R ±10% 0805 Multilayer Ceramic Capacitors MLCC - SMD/SMT ROHS
C5137482 FCC0805B105K250DT 73765 0.0349 1uF 25V X7R ±10% 0805 Multilayer Ceramic Capacitors MLCC - SMD/SMT ROHS
C344171 TCC0805X7R105K250DTS 45601 0.0294 1uF 25V X7R ±10% 0805 Multilayer Ceramic Capacitors MLCC - SMD/SMT ROHS
```

</details>

### 40. agent

<details>
<summary>Call: exec await eval(load(''))(`sed -n '853,940p' pi.txt; sed -n '599,607p' C467163.txt; grep -nE 'Dimensio...</summary>

`input`:

```
await eval(load(''))(`sed -n '853,940p' pi.txt; sed -n '599,607p' C467163.txt; grep -nE 'Dimension|[0-9]±|[0-9] ±' C42379244.txt|head -25; head -50 C692295.txt; grep -E '631|[0-9]\\.[0-9]' C692295.txt|head -15; grep -n 'Toler\\|Dimension\\|A1' C131297.txt|tail -10`)
```

</details>

<details>
<summary>Output: exec (178 lines)</summary>

```
Script completed
Wall time 0.0 seconds
Output:

                                               TJ = 25 °C
 (CBP = 1 mF,                ILIMIT(RED)                                                                  mA
 See Note D, H)                            di/dt = 75 mA/ms
                                                                               227    259    291
                                               TJ = 25 °C
                                                                     LNK3205
                                           di/dt = 500 mA/ms
                                                                               292    332    372
                                               TJ = 25 °C

                                           di/dt = 95 mA/ms
                                                                               325    370    415
                                               TJ = 25 °C
                                                                     LNK3206
                                           di/dt = 610 mA/ms
                                                                               408    464    520
                                               TJ = 25 °C




   12
Rev. E 11/16                                                                                        www.power.com

                                                                                           LNK3202/3204-6


                                                    Conditions
                                          SOURCE = 0 V; TJ = -40 to 125 °C
       Parameter             Symbol                See Figure 10                     Min    Typ    Max    Units
                                            (Unless Otherwise Specified)
Circuit Protection (cont.)
                                                          LNK3202
                                                                                     373    534    687
                                                         See Note I

                                                          LNK3204
                                                                                     356    475    594
                                                         See Note I
Minimum On-Time               tON(MIN)                                                                     ns
                                                          LNK3205
                                                                                     412    531    650
                                                         See Note I

                                                          LNK3206
                                                                                     442    591    734
                                                         See Note I

Leading Edge                                             TJ = 25 °C
                                tLEB                                                 300    450            ns
Blanking Time                                            See Note E

Thermal Shutdown
                                TSD                                                  135    142    150     °C
Temperature

Thermal Shutdown
                               TSDH                                                          75            °C
Hysteresis
Output
                                                                       TJ = 25 °C           48     55.2
                                             LNK3202
                                            ID = 13 mA                 TJ = 100 °C           76    88.4

                                                                       TJ = 25 °C            24    27.6
                                             LNK3204
                                            ID = 25 mA                 TJ = 100 °C          38     44.2
ON-State
                              RDS(ON)                                                                       W
Resistance                                                             TJ = 25 °C            12    13.8
                                             LNK3205
                                            ID = 35 mA                 TJ = 100 °C           19    22.1

                                                                       TJ = 25 °C            7     8.1
                                             LNK3206
                                            ID = 45 mA                 TJ = 100 °C           11    12.9

                                           VBP = 5.4 V,               LNK3202/3204                 50
OFF-State Drain                             VFB ≥2.1 V,
                                IDSS                                    LNK3205                    70      mA
Leakage Current                            VDS = 560 V,
                                            TJ = 25 °C                  LNK3206                    90

                                                VBP = 5.4 V, VFB ≥2.1 V,
Breakdown Voltage             BVDSS                                                  725                    V
                                                      TJ = 25 °C

DRAIN Pin
                                                                                     50                     V
● Rated DC Current：The less value which is Isat or Irms.
● Special remind:Circuit design, component, PCB trace size and thickness, airflow and other cooling provisions
  all affect the part temperature. Part temperature should be verified in the end application.
● Saturation current VS temperature rise current curve




SHENZHEN SHUNXIANGNUO ELECTRONICS CO., LTD.                                   http:// www.sxndz.com          19
66:                      Description                    Symbol    Dimensions in mm ( inches )
475:                                           - Time (min to max) (ts)                90±30 sec
                         信昌電子陶瓷股份有限公司
                    Prosperity Dielectrics Co., Ltd.
               No.566-1, Kaoshi Rd., Yangmei, Taoyuan 32668, Taiwan (R.O.C.)
                      Tel : 886-3-4753355        Fax : 886-3-4854959



Messrs. :                一般共用
Date :        2018/08/17



                 APPROVAL SHEET
Product Name : Medium Voltage Multilayer Ceramic Chip Capacitors

Part No. : FM Series

Description : Size 0402~2225, C0G/X7R/Y5V, 100Vdc~630Vdc


              PREPARED BY                                APPROVED BY




信昌電子陶瓷股份有限公司

PROSPERITY DIELECTRICS CO., LTD.

桃園市楊梅區高獅路 566-1 號                 http://www.pdc.com.tw

Tel : 03-4753355 ext :         Fax : 03-4854959

Contactor :                      Mobile :




                                                                       DCM-003-8.1   Rev 2

                  信昌電子陶瓷股份有限公司
                Prosperity Dielectrics Co., Ltd.
           No.566-1, Kaoshi Rd., Yangmei, Taoyuan 32668, Taiwan (R.O.C.)
                  Tel : 886-3-4753355        Fax : 886-3-4854959




                 SPECIFICATION
                                      FOR

                                                                       DCM-003-8.1   Rev 2
                                                                   DCM-003-8.2      Rev 2
                                                                                                  201           200Vdc                401            400Vdc                 631               630Vdc
  R47                   0.47pF                   102            102=10x102=1000pF                 A            0.60 ± 0.10 mm         I           1.25 ± 0.20 mm            Q        0.50 +0.02/-0.05 mm
  0R5                 0.5pF                      104            104=10x104=100nF                  B          0.8 + 0.15/-0.10 mm      J           1.15 ± 0.15 mm            R          3.10 ± 0.30 mm
  100            100=10x100=10pF                 106            106=10x106=10µF                   C            1.25 ± 0.10 mm         K           0.50 ± 0.20 mm            S          0.80 ± 0.07 mm
                                                                                                  D            1.40 ± 0.15 mm         L           0.30 ± 0.03 mm            T          0.85 ± 0.10 mm
  Table 5                                       Tolerance                                         E            1.60 ± 0.20 mm         M           0.95 ± 0.10 mm            U          0.50 ± 0.10 mm
 Code         Description       Code          Description        Code         Description         F            2.00 ± 0.20 mm         N           0.50 ± 0.05 mm            V          0.20 ± 0.02 mm
  A           ±0.05 pF            J             ±5 %              X        +10%~+20%              G            2.50 ± 0.30 mm         O           3.50 ± 0.20 mm            X          0.80 ± 0.10 mm
  B           ±0.10 pF            K            ±10 %                                              H            2.80 ± 0.30 mm         P          1.60 +0.3/-0.10 mm         Z          0.25 ± 0.03 mm
  C           ±0.25 pF            L         0% ~ +10%
  D           ±0.50 pF           M             ±20 %                                            Table 9                                     Special Control Code
  G             ±2 %             P            ±0.02 pF                                                G                                      RoHS Compliant
  H             ±3 %             Q            ±0.03 pF                                                Q                              Surface Coating (Size 1206~2225)
232:                                                                               Dimensions
239:                                                               A1    1.90     2.45         0.075    0.094
245:                                           A1                  D     2.25     2.90         0.089    0.114
273:                                                                             Dimensions
281:                                    D                        A1   1.90      2.45   0.075       0.096
286:                                         A1                  D    3.30      3.95   0.130       0.156
307:                                                                             Dimensions
346:                                        Dimensions A1 E and D updated in Table 4.
```

</details>

### 41. agent

<details>
<summary>Call: exec await eval(load(''))(`sed -n '216,283p' pi.txt; grep -A13 -B3 'peak drain\\|Peak Drain\\|peak cur...</summary>

`input`:

```
await eval(load(''))(`sed -n '216,283p' pi.txt; grep -A13 -B3 'peak drain\\|Peak Drain\\|peak current' pi.txt|head -40; .venv/bin/python q.py 'SMNR8040-152' 'SMNR8060-152' 'SMNR8040-681' '1.5mH%20power%20inductor' |grep -i '1.5mH'|head -15`)
```

</details>

<details>
<summary>Output: exec (107 lines)</summary>

```
Script completed
Wall time 0.7 seconds
Output:

The sampling is done only at the beginning of each cycle. Subse-
                                                                            The current limit circuit senses the current in the power MOSFET.
quent changes in the FEEDBACK pin voltage or current during the
                                                                            When this current exceeds the internal threshold (ILIMIT), the power
remainder of the cycle do not impact the MOSFET enable/disable
                                                                            MOSFET is turned off for the remainder of that cycle. The leading
status. If a current greater than IFBSD is injected into the feedback pin
                                                                            edge blanking circuit inhibits the current limit comparator for a short
while the MOSFET is enabled for at least two consecutive cycles the
                                                                            time (tLEB) after the power MOSFET is turned on. This leading edge
part will stop switching and enter auto-restart off-time. Normal
                                                                            blanking time has been set so that current spikes caused by capaci-
switching resumes after the auto-restart off-time expires. This
                                                                            tance and rectifier reverse recovery time will not cause premature
shutdown function allows implementing line overvoltage protection in
                                                                            termination of the switching pulse. Current limit can be selected using
flyback converters (see Figure 6). The current into the FEEDBACK pin
                                                                            the BYPASS pin capacitor (0.1 µF for normal current limit / 1 µF for
should be limited to less than 1.2 mA.
                                                                            reduced current limit). LinkSwitch-TN2 selects between normal and
5.0 V Regulator and 5.2 V Shunt Voltage Clamp                               reduced current limit at power-up prior to switching.
The 5.0 V regulator charges the bypass capacitor connected to the
                                                                            Auto-Restart
BYPASS pin to VBP by drawing a current from the voltage on the
                                                                            In the event of a fault condition such as output overload, output
DRAIN, whenever the MOSFET is off. The BYPASS pin is the internal
                                                                            short, or an open-loop condition, LinkSwitch-TN2 enters into
supply voltage node for the LinkSwitch-TN2. When the MOSFET is
                                                                            auto-restart operation. An internal counter clocked by the oscillator
on, the LinkSwitch-TN2 runs off of the energy stored in the bypass
                                                                            gets reset every time the FEEDBACK pin is pulled high. If the
capacitor. Extremely low power consumption of the internal circuitry
                                                                            FEEDBACK pin is not pulled high for t AR(ON) (50 ms), the power
allows the LinkSwitch-TN2 to operate continuously from the current
                                                                            MOSFET switching is disabled for a time equal to the auto-restart
drawn from the DRAIN pin. A bypass capacitor value of 0.1 µF is
                                                                            off-time. The first time a fault is asserted the off-time is 150 ms
sufficient for both high frequency decoupling and energy storage.
                                                                            (t AR(OFF) First Off Period). If the fault condition persists, subsequent
In addition, there is a shunt regulator clamping the BYPASS pin at          off-times are 1500 ms long (t AR(OFF) Subsequent Periods). The
VBP(SHUNT) (5.2 V) when current is provided to the BYPASS pin through       auto-restart alternately enables and disables the switching of the
an external resistor. This facilitates powering of LinkSwitch-TN2           power MOSFET until the fault condition is removed. The auto-restart
externally through a bias winding to decrease the no-load consump-          counter is gated by the switch oscillator.
tion to about 10 mW (flyback). The device stops switching instantly
and enters auto-restart when a current ≥IBPSD is delivered into the
BYPASS pin. Adding an external Zener diode from the output voltage
to the BYPASS pin allows implementing an hysteretic OVP function in
a flyback converter (see Figure 6). The current into the BYPASS pin
should be limited to less than 16 mA.



                                                                                                                                                3
www.power.com                                                                                                                               Rev. E 11/16

          LNK3202/3204-6

Hysteretic Output Overvoltage Protection                                              Line Overvoltage Protection
The output overvoltage protection provided by the LinkSwitch-TN2 IC                   In a flyback converter LinkSwitch-TN2 can sense indirectly the DC bus
uses auto-restart that is triggered by a current >IBPSD into the BYPASS               overvoltage condition during the power MOSFET on-time by monitor­
pin. In addition to an internal filter, the BYPASS pin capacitor forms                ing the current flowing into the FEEDBACK pin depending on circuit
an external filter providing noise immunity from inadvertent triggering.              configuration. Figure 7 shows one possible circuit implementation.
For the bypass capacitor to be effective as a high frequency filter, the              During the MOSFET on-time, the voltage across the secondary
capacitor should be located as close as possible to the SOURCE and                    winding is proportional to the voltage across the primary winding.
BYPASS pins of the device.                                                            The current flowing through emitter and base of transistor Q3 is
                                                                                      therefore representing VBUS. Indirect line sensing minimizes power
The OVP function can be realized in a flyback converter by connect-                   dissipation and is used for line OV protection. The LinkSwitch-TN2
ing a Zener diode from the output supply to the BYPASS pin. The                       will go into auto- auto-restart mode if the FEEDBACK pin current
circuit example shown in Figure 6 describes a simple method for                       exceeds the line overvoltage threshold current IFBSD for at least 2
   For designs operating in continuous conduction mode (CCM) and/     In a LinkSwitch-TN2 design using a buck or buck-boost converter
   or higher ambients, then a diode with a reverse recovery time of   topology, the SOURCE pin is a switching node. Oscilloscope measure-
   35 ns or better, such as the BYV26C, is recommended.               ments should therefore be made with probe grounded to a DC voltage,
3. Maximum drain current – Verify that the peak drain current is      such as primary return or DC input rail, and not to the SOURCE pins.
   below the data sheet peak drain specification under worst-case     The power supply input must always be supplied from an isolated
   conditions of highest line voltage, maximum overload (just prior   source when doing measurements (e.g. via an isolation transformer).
   to auto-restart) and highest ambient temperature.




   10
Rev. E 11/16                                                                                                                www.power.com

                                                                                                                                 LNK3202/3204-6

Absolute Maximum Ratings(1,5)
                                                                                             Notes:
DRAIN Pin Voltage......................................................-0.3 V to 725 V
1.5mH%20power%20inductor
C334245 MPL2012S1R5MHT 3052 0.045 1.5uH 160mΩ 900mA Multilayer inductor ±20% 0805 Power Inductors ROHS
C5374162 SNR.6045.TYD152MT00 2690 0.0806 1.5mH 200mA 240mA 8.45Ω ±20% SMD,6x6mm Power Inductors ROHS
C370040 MPL2520S1R5MHT 2469 0.085 1.5A 1.5uH 70mΩ Multilayer inductor ±20% 1008 Power Inductors ROHS
C168103 FNR6045S152MT 2178 0.0938 1.5mH 240mA 270mA 8.45Ω Magnetic Shielded Inductor ±20% SMD,6x6mm Power Inductors ROHS
C5289410 XRCD43-152K 2033 0.0441 1.5mH 15Ω 50mA Unshielded Inductor ±10% SMD,4x3.2mm Power Inductors ROHS
C5374240 SCD.4532.DYF152KT00 1993 0.056 1.5mH 100mA 16.8Ω Unshielded Inductor ±10% SMD,4.5x4mm Power Inductors ROHS
C22395830 YDPK0608-152K 1623 0.0972 1.5mH 120mA 5Ω Drum-core inductor ±10% 插件 Power Inductors ROHS
C961368 CMLF0504-152KTT 1497 0.0361 1.5mH 220mA 9Ω Unshielded Inductor ±10% SMD,5.8x5.2mm Power Inductors ROHS
C5122829 SNR.5040.TYD152MT00 1469 0.0804 1.5mH 13.3Ω 160mA 200mA ±20% SMD,5x5mm Power Inductors ROHS
C396420 MSA54-152M 1431 0.1048 1.1Ω 1.5mH 250mA 250mA ±20% SMD,5.8x5.2mm Power Inductors ROHS
C724295 YNR5040-152M 1084 0.1102 1.5mH 190mA 200mA 8.14Ω Magnetic Shielded Inductor ±20% SMD,5x5mm Power Inductors ROHS
C7588801 CR6045K-152M 1005 0.0646 1.5mH 210mA 240mA 6.5Ω ±20% SMD,6x6mm Power Inductors ROHS
C168153 FNR8040S152MT 984 0.1349 1.5mH 270mA 380mA 6.5Ω Magnetic Shielded Inductor ±20% SMD,8x8mm Power Inductors ROHS
C703768 LQH43MN152K03L 925 0.2407 1.5mH 37Ω 40mA Unshielded Inductor ±10% 1812 Power Inductors ROHS
```

</details>

### 42. agent

<details>
<summary>Call: exec await eval(load(''))(`grep -in -A20 'runaway\\|run away\\|run-away' ti.txt|tail -54; grep -iE 'fe...</summary>

`input`:

```
await eval(load(''))(`grep -in -A20 'runaway\\|run away\\|run-away' ti.txt|tail -54; grep -iE 'feedback|VFB|supply current|drain peak' ti.txt |head -17; grep -in 'limit\\|CCM' pi.txt |grep -E 'cycle|current limit|CCM'|head -20; .venv/bin/python q.py UCC28880`)
```

</details>

<details>
<summary>Output: exec (100 lines)</summary>

```
Script completed
Wall time 0.7 seconds
Output:

940-The value of Equation 1 can be found by characterization graph of Figure 10. Pick the value at the desired
941-maximum junction temperature
942-If the inductance value is too low, such that the MOSFET on-time is always less than tON_TO timeout and the
943-device progressively increases the MOSFET off-time up to tOFF(ovl), the output power is reduced and the
944-converter fails to supply the load.
945-
946-7.4.6 Thermal Shutdown
947-If the junction temperature rises above TJ(stop), the thermal shutdown is triggered. This disables the power
948-MOSFET switching. To re-enable the switching of the MOSFET the junction temperature has to fall by TJ(hyst)
949-below the TJ(stop) where the device moves out of over temperature.
950-According to the electrical specs, the thermal shutdown threshold can be beyond the device's rated absolute
951:maximum junction temperature. Thermal shutdown is designed to prevent thermal run away that could result in
952-catastrophic failure. Prolonged operation above the recommended maximum junction temperature can impact
953-device lifetime.
954-
955-
956-
957-
958-Copyright © 2014–2016, Texas Instruments Incorporated                                                  Submit Documentation Feedback                 17
959-                                                            Product Folder Links: UCC28880
960-
UCC28880
961-SLUSC05D – JULY 2014 – REVISED MAY 2016                                                                                                   www.ti.com
962-
963-
964-8 Application and Implementation
965-8.1 Application Information
966-The UCC28880 can be used in various application topologies with direct or isolated feedback. The device can be
967-used in low-side buck, where the output voltage is negative, or as a low-side buck-boost configuration, where the
968-output voltage is positive. In both configurations the common reference node is the positive input node (VIN+).
969-The device can also be configured as a LED driver in either of the above mentioned configurations. If the
970-application requires the AC-to-DC power supply output to be referenced to the negative input node (VIN-), the
971-UCC28880 can also be configured as a traditional high-side buck as shown in Figure 19. In this configuration,
--
1188:frequency is reduced by current runaway protection and the maximum average switching frequency is lower than
1189-fSW(max), the converter can't support full load.
1190-
1191-The minimum inductance value satisfies both the following conditions:
1192-             VOUT Vd
1193-    L1 !                      2mH
1194-         'IL u FSW _ VIN(max)                                                                                                    (13)
1195-           ª§ L   ·º                                PH
1196-      L ! «¨ MIN ¸ » TJ TJ(max) u VIN(max)   2.65      u 375 V # 1 mH
1197-          ¬«© VIN ¹ ¼»                               V                                                                           (14)
1198-In the application example, 2.2 mH is selected as the minimum standard value that satisfy Equation 13 and
1199-Equation 14. The value of Equation 14 can be found by characterization graph of Figure 10. Pick the value at the
1200-desired maximum junction temperature.
1201-
1202-
1203-
1204-
1205-22     Submit Documentation Feedback                                             Copyright © 2014–2016, Texas Instruments Incorporated
1206-
1207-                                                Product Folder Links: UCC28880
1208-
                                                                                                                      UCC28880
2       Submit Documentation Feedback                                                                         Copyright © 2014–2016, Texas Instruments Incorporated
Copyright © 2014–2016, Texas Instruments Incorporated                                                                               Submit Documentation Feedback                          3
4        Submit Documentation Feedback                                                                               Copyright © 2014–2016, Texas Instruments Incorporated
FB                      3                I        Feedback terminal
Copyright © 2014–2016, Texas Instruments Incorporated                                              Submit Documentation Feedback        5
6         Submit Documentation Feedback                                                     Copyright © 2014–2016, Texas Instruments Incorporated
VFB                Voltage on FB pin                                               –0.2                                 5       V
Copyright © 2014–2016, Texas Instruments Incorporated                                             Submit Documentation Feedback          7
INL                   Internal supply current, no load FB = 1.25 V (> VFB_TH)                                      58          100       µA
                      Internal supply current, full
IFL                                                      FB = 0.75 V (> VFB_TH)                                    72          120       µA
ICH1                  Charging VDD Cap current           VVDD = 4.4V, VFB = 1.25 V                 –3.4          –1.3        –0.25       mA
VFB_TH                FB pin reference threshold                                                   0.94          1.02           1.1       V
8           Submit Documentation Feedback                                                    Copyright © 2014–2016, Texas Instruments Incorporated
Copyright © 2014–2016, Texas Instruments Incorporated                                                                                                                                                                                Submit Documentation Feedback                        9
                                                                                                                                                   Feedback Voltage (V)
                                                   Figure 7. Maximum Switching Frequency vs Temperature                                                                                    Figure 8. VFB_TH vs Temperature
11:• Selectable device current limit                                                               D         S
13:  • High current limit extends peak power and maximizes continuous                              LinkSwitch-TN2
16:  • Low current limit allows the use of lowest-cost surface mount             DC Input
18:• 66 kHz operation with accurate current limit
41:                                                                                                                        CCM   3
42:                                                                                                                                     MDCM2          CCM3
52:•   IOT, home and building automation                                          at default current limit and adequate heat sinking. Output power capability
61:The device family supports buck, buck-boost and flyback converter           BYPASS pin capacitor value. The high current limit level provides
65:(cycle-by-cycle) current limit, hysteretic thermal shutdown, and output     the device and the system against input and output overvoltage faults,
70:worldwide. MOSFET current limit modes can be selected through the           SO-8C, and SMD-8C.
144:• It is a mode selector for the current limit value, depending on the
146:  in the standard current limit value. Use of a 1 μF capacitor results          BP/M          1                   8   S          1                       8
148:  in the current limit being reduced, allowing design with lowest cost                                                           2                       7
187:current limit circuit, leading edge blanking and a 725 V power
217:                                                                            The current limit circuit senses the current in the power MOSFET.
223:                                                                            edge blanking circuit inhibits the current limit comparator for a short
233:                                                                            the BYPASS pin capacitor (0.1 µF for normal current limit / 1 µF for
235:                                                                            reduced current limit). LinkSwitch-TN2 selects between normal and
236:5.0 V Regulator and 5.2 V Shunt Voltage Clamp                               reduced current limit at power-up prior to switching.
406:A. Inrush current limitation to safe levels for rectifiers D3 and D4;            required, then this value should be reduced to 2.4 kΩ.
UCC28880
1
C181486 UCC28880DR 2394 1.8063 -40℃~+105℃@(Ta) 3.6V~5V 55% 62kHz 700V CCM、DCM Flyback、Buck、Buck-Boost Non-Isolated Under Volta
```

</details>

### 43. agent

<details>
<summary>Call: exec await eval(load(''))(`sed -n '232,273p;303,370p;835,918p' ti.txt; grep -i 'VDD cap\\|VDD.*load\\|...</summary>

`input`:

```
await eval(load(''))(`sed -n '232,273p;303,370p;835,918p' ti.txt; grep -i 'VDD cap\\|VDD.*load\\|external load\\|optocoupler' ti.txt|tail -20`)
```

</details>

<details>
<summary>Output: exec (204 lines)</summary>

```
Script completed
Wall time 0.0 seconds
Output:

SLUSC05D – JULY 2014 – REVISED MAY 2016                                                                                             www.ti.com


6 Specifications
6.1 Absolute Maximum Ratings
over operating free-air temperature range (unless otherwise noted) (1) (2) (3)
                                                                                                   MIN                 MAX           UNIT
HVIN                                                                                                     –0.3           700 (4)        V
DRAIN                                                                                              Internally
                                                                                                                         700 (4)       V
                                                                                                    clamped
IDRAIN            Positive drain current single pulse, pulse max duration 25 μs                                          320 (5)      mA
IDRAIN            Negative drain current                                                                –320                          mA
FB                                                                                                       –0.3                  6       V
VDD               VDD is supplied from low impedance source                                              –0.3                  6       V
IVDD              VDD is supplied from high impedance source                                                                 400      µA
TJ (6)            Junction temperature                                                                                       150      °C
                  Lead temperature 1.6 mm (1/16 inch) from case 10 seconds                                                   260      °C
Tstg              Storage temperature range                                                              –65                 150      °C

(1)    Stresses beyond those listed under Absolute Maximum Ratings may cause permanent damage to the device. These are stress ratings
       only, which do not imply functional operation of the device at these or any other conditions beyond those indicated under Recommended
       Operating Conditions. Exposure to absolute-maximum-rated conditions for extended periods may affect device reliability.
(2)    All voltages are with respect to GND. Currents are positive into, negative out of the specified terminal. These ratings apply over the
       operating ambient temperature ranges unless otherwise noted.
(3)    The device is not rated to withstand operating conditions when multiple parameters are at or near, absolute maximum ratings.
(4)    TA = 25°C
(5)    The MOSFET drain to source voltage is less than 400V
(6)    The thermal shutdown threshold can be beyond the absolute maximum rating of the junction temperature. Thermal shut down is
       designed to prevent thermal run away that could result in catastrophic failure. Prolonged operation above recommended maximum
       junction temperature can impact device life time

6.2 ESD Ratings
                                                                                                                                       UNIT
                                           Human Body Model (HBM), per ANSI/ESDA/JEDEC JS-001, all pins
                                                                                                                         ±2000             V
                                           except HVIN pin (1)
                                                                                                                 (1)
V(ESD)      Electrostatic discharge        Human Body Model (HBM) per ANSI/ESDA/JEDEC JS-001, HVIN pin                   ±1500             V
                                           Charged device model (CDM), per JEDEC specification JESD22-C101,
                                                                                                                          ±500             V
                                           all pins (2)
RθJC(top)         Junction-to-case (top) thermal resistance                                                  42.6              °C/W
RθJB              Junction-to-board thermal resistance                                                        85               °C/W
ψJT               Junction-to-top characterization parameter                                                  6.4              °C/W
ψJB               Junction-to-board characterization parameter                                                76               °C/W

(1)   For more information about traditional and new thermal metrics, see the Semiconductor and IC Package Thermal Metrics application
      report, SPRA953.




Copyright © 2014–2016, Texas Instruments Incorporated                                             Submit Documentation Feedback          7
                                                         Product Folder Links: UCC28880

UCC28880
SLUSC05D – JULY 2014 – REVISED MAY 2016                                                                                               www.ti.com


6.5 Electrical Characteristics
VHVIN = 30 V, TA = TJ = –40°C to +125°C (unless otherwise noted)
                     PARAMETER                                   TEST CONDITIONS               MIN           TYP          MAX           UNIT
VHVIN(min)            Minimum Voltage to startup                                                                                30        V
INL                   Internal supply current, no load FB = 1.25 V (> VFB_TH)                                      58          100       µA
                      Internal supply current, full
IFL                                                      FB = 0.75 V (> VFB_TH)                                    72          120       µA
                      load
ICH0                  Charging VDD Cap current           VVDD = 0 V,                               –3.8          –1.6         –0.4       mA
ICH1                  Charging VDD Cap current           VVDD = 4.4V, VFB = 1.25 V                 –3.4          –1.3        –0.25       mA
                      Internally regulated low
VVDD                  Voltage supply (supplied from                                                  4.5            5           5.5       V
                      HVIN pin)
VFB_TH                FB pin reference threshold                                                   0.94          1.02           1.1       V
VVDD(on)              VDD turn-on threshold              VDD low-to-high                           3.55          3.92         4.28        V
                      VDDON - VDD turn-off
ΔVVDD(uvlo)                                              VDD high-to-low                           0.28          0.33         0.38        V
                      threshold
DMAX                  Maximum Duty Cycle                 FB = 0.75 V                               45%                        55%
                                                         Static, TA = –40°C                                                    300       mA
ILIMIT                Current Limit                      Static, TA = 25°C                          170          210           260       mA
                                                         Static, TA = 125°C                         140                                  mA
                      Thermal Shutdown
TJ(stop)                                                 Internal junction temperature                           150                     °C
                      Temperature
TJ(hyst)              Thermal Shutdown Hysteresis        Internal junction temperature                             50                    °C
                      Power MOSFET Breakdown
BV                                                       TJ = 25°C                                  700                                   V
                      Voltage
                      Power MOSFET On-                   ID = 30 mA, TJ = 25°C                                     32           40        Ω
RDS(on)               Resistance (includes internal
                      sense-resistor)                    ID = 30 mA, TJ = 125°C                                    55           68        Ω

                      Power MOSFET off state             VDRAIN = 700V, TJ = 25°C                                                 5      µA
DRAIN_ILEAKAGE
                      leakage current                    VDRAIN = 400 V, TJ = 125°C                                             20       µA
[... 4 lines omitted ...]
                                                         VHVIN = 400 V, TJ = 125°C, VVDD =
                                                                                                                                20       µA
                                                         5.8 V
VVDD(clamp)           VDD clamp voltage                  IVDD = 250 µA                                6            6.7          7.5       V


6.6 Switching Characteristics
over operating free-air temperature range (unless otherwise noted)
                                                                                                   MIN           TYP          MAX       UNIT
fSW(max)        Maximum switching frequency                                                          52            62           75       kHz
tON_MAX         Maximum switch on time (current limiter not triggered), FB = 0.75 V                  6.5           8.1          9.7      µs
The current limit circuit senses the current through the power MOSFET. The sensing circuit is located between
the source of the power MOSFET and the GND pin. When the current in the power MOSFET exceeds the
threshold ILIMIT, the internal current limit signal goes high, which sets the internal RSTN signal low. This disables
the power MOSFET by driving its gate low. The current limit signal is set back low after the falling edge of the
PWM signal. After the rising edge of the GATE signal, there is a blanking time. During this blanking time, the
current limit signal cannot go high. This blanking time and the internal propagation delay result in minimum on
time, tMIN.

7.4.5 Inductor Current Runaway Protection
To protect the device from overload conditions, including a short circuit at the output, the PWM controller
incorporates a protection feature which prevents the inductor current from runaway. When the output is shorted
the inductor demagnetization is very slow, low di/dt, and when the next switching cycle starts energy stored in
the inductance is still high. After the MOSFET switches on, the current starts to rise from pre-existing DC value
and reaches the current-limit value in a short duration of time. Because of the intrinsic minimum on-time of the
device the MOSFET on-time cannot be lower than tMIN, in an overload or output short circuit the energy
inductance is not discharged sufficiently during MOSFET off-time, it is possible to lose control of the current
leading to a runaway of the inductor current. To avoid this, if the on-time is less than tON_TO (tON_TO is a device
internal time out), the controller increases the MOSFET off-time (tOFF). If the MOSFET on-time is longer than
tON_TO then tOFF is decreased. The controller increases tOFF, cycle-by-cycle, through discrete steps until the on-
time continues to stay below tON_TO. The tOFF is increased up to tOFF(ovl) after that, if the on-time is still below
tON_TO the off-time is kept equal to tOFF(ovl). The controller decreases tOFF cycle-by-cycle until the on-time
continues to stay above tON_TO up to tOFF(min). This mechanism prevents control loss of the inductor current and
prevents over stress of the MOSFET (see typical waveforms in Figure 14 and Figure 15). At start up, the tOFF is
set to tOFF(ovl) and reduced cycle-by-cycle (if the on-time is longer than tON_TO) up to tOFF(min) providing a soft start
for the power stage.


             I LIMIT
Inductor Current


     Drain Current
                                                 tON_ MAX                                                                            t
                                                                             tOFF


            PWM
                                                                                                                                     t


     Current Limit
                                                                                                                                    t
               LEB



                                                ~200 ns                                               ~200 ns                        t
           tON_TO
                                                tON_TO                               tON_TO

                                                                                                                                     t
                                                  Increase tOFF                                         Decrease tOFF
                                                ( Decrease fSW )                                        (Increase fSW )
          CNT_IN
                                                                                                                                     t


            Gate
                                          tON                                                  tON                                  t


                           Figure 14. Current Runaway Protection Logic Timing Diagram
16       Submit Documentation Feedback                                               Copyright © 2014–2016, Texas Instruments Incorporated

                                                    Product Folder Links: UCC28880

                                                                                                                                 UCC28880
www.ti.com                                                                                             SLUSC05D – JULY 2014 – REVISED MAY 2016


Device Functional Modes (continued)


                                  Output Shorted Here
     VFB
   VFB_TH




    ILIMIT


INDUCTOR
 CURRENT
ICH0                  Charging VDD Cap current           VVDD = 0 V,                               –3.8          –1.6         –0.4       mA
ICH1                  Charging VDD Cap current           VVDD = 4.4V, VFB = 1.25 V                 –3.4          –1.3        –0.25       mA
The VDD capacitor recommended value is 100 nF to ensure high-phase margin of the internal 5-V regulator and
The VDD pin provides a regulated 5-V output but it is not intended as a supply for external load. Do not supply
```

</details>

### 44. agent

<details>
<summary>Call: exec await eval(load(''))(`grep -in 'frequency\\|runaway\\|reduce' pi.txt|head -36; grep -A6 'external...</summary>

`input`:

```
await eval(load(''))(`grep -in 'frequency\\|runaway\\|reduce' pi.txt|head -36; grep -A6 'external load' ti.txt; sed -n '204,231p;278,302p;370,381p' ti.txt`)
```

</details>

<details>
<summary>Output: exec (101 lines)</summary>

```
Script completed
Wall time 0.0 seconds
Output:

22:  • Reduces size and cost of magnetics and output capacitor
24:• Frequency jittering reduces EMI filter complexity
64:switched current source for self-biasing, frequency jittering, fast         protection features enable safe and reliable power supplies protecting
148:  in the current limit being reduced, allowing design with lowest cost                                                           2                       7
185:protection, line and output overvoltage protection, frequency jittering,
193:The typical oscillator frequency is internally set to an average of fOSC                                     68 kHz
199:small amount of frequency jitter, typically 4 kHz peak-to-peak, to                                           Time (µs)
200:minimize EMI emission. The modulation rate of the frequency jitter is       Figure 5.   Frequency Jitter.
202:peak emissions. The frequency jitter should be measured with the            BYPASS Pin Undervoltage
204:The waveform in Figure 5 illustrates the frequency jitter of the            when the BYPASS pin voltage drops below VBP–VBPH (approximately 4.5 V).
235:                                                                            reduced current limit). LinkSwitch-TN2 selects between normal and
236:5.0 V Regulator and 5.2 V Shunt Voltage Clamp                               reduced current limit at power-up prior to switching.
253:sufficient for both high frequency decoupling and energy storage.
277:For the bypass capacitor to be effective as a high frequency filter, the              During the MOSFET on-time, the voltage across the secondary
395:rice cookers, dishwashers or other white goods. This circuit may also            reduces below IFB. Thus, as the output load is reduced, more cycles
406:A. Inrush current limitation to safe levels for rectifiers D3 and D4;            required, then this value should be reduced to 2.4 kΩ.
469:tors can be used, often surface mount multi-layer ceramic capacitors        To reduce the no-load input power of the power supply, resistor R5,
732:Frequency                                                                                    Peak-Peak Jitter                         4
852: Reduced Current Limit                                                         227    258    289
973:G. Auto-restart on time has the same temperature characteristics as the oscillator (inversely proportional to frequency).
1227:       Output Frequency
1248:       Figure 20. Output Frequency vs. Junction Temperature.                                                                                     Figure 21. Default Current Limit vs. di/dt.
1279:                                                         Figure 22. Reduced Current Limit vs. di/dt.
The VDD pin provides a regulated 5-V output but it is not intended as a supply for external load. Do not supply
VDD pin with external voltage source (for example the auxiliary winding of flyback converter).
Always keep GND pin 1 and GND pin 2 connected together with the shortest possible connection.

10 Layout

10.1 Layout Guidelines

                                                        GND       1           8      DRAIN

                                                        GND       2

                                                         FB       3           6      NC

                                                        VDD       4           5      HVIN


                                                               Pin Functions
              PIN
                                       I/O                                                DESCRIPTION
NAME                  NO.
DRAIN                   8               P         Drain pin
FB                      3                I        Feedback terminal
GND                     1               G         Ground
GND                     2               G         Ground
HVIN                    5               P         Supply pin
NC                      6              N/C        Not internally connected
VDD                     4               O         Supply pin, supply is provided by internal LDO




Copyright © 2014–2016, Texas Instruments Incorporated                                              Submit Documentation Feedback        5
                                                         Product Folder Links: UCC28880

UCC28880



6         Submit Documentation Feedback                                                     Copyright © 2014–2016, Texas Instruments Incorporated

                                                        Product Folder Links: UCC28880

                                                                                                                            UCC28880
www.ti.com                                                                                        SLUSC05D – JULY 2014 – REVISED MAY 2016


6.3 Recommended Operating Conditions
over operating free-air temperature range (unless otherwise noted)
                                                                             MIN            NOM              MAX              UNIT
VVDD               Voltage On VDD pin                                                                5                          V
VFB                Voltage on FB pin                                               –0.2                                 5       V
TA                 Operating ambient temperature                                   –40                                105       °C
TJ                 Operating junction temperature                                  –40                                125       °C


6.4 Thermal Information
                                                                                                          UCC28880
                                                               (1)
                                           THERMAL METRIC                                                  D (SOIC)            UNIT
                                                                                                            7 PINS
RθJA              Junction-to-ambient thermal resistance                                                    134.4              °C/W
tON_MAX         Maximum switch on time (current limiter not triggered), FB = 0.75 V                  6.5           8.1          9.7      µs
tOFF_MIN        Minimum switch off time follows every tON time, FB = 0.75 V                          6.5           8.1          9.7      µs
tMIN            Minimum on time                                                                    0.17          0.22         0.30       µs
tOFF(ovl)       Max off time (OL condition), tOFF(ovl) = tSW – tON(max)                             130          200           270       µs
ton_TO          Inductor current run away protection time threshold                                                            500       ns




8           Submit Documentation Feedback                                                    Copyright © 2014–2016, Texas Instruments Incorporated

                                                           Product Folder Links: UCC28880
```

</details>

### 45. agent

<details>
<summary>Call: exec await eval(load('w'))(["site:power.com LNK3204 runaway current staircase protection cycle skip ov...</summary>

`input`:

```
await eval(load('w'))(["site:power.com LNK3204 runaway current staircase protection cycle skip overload high side buck 5V","site:ti.com UCC28880 VDD feedback optocoupler bias"])
```

</details>

<details>
<summary>Output: exec (5 lines)</summary>

```
Script completed
Wall time 1.2 seconds
Output:

"UCC28880 700-V, 100-mA Low Quiescent Current\t Off-Line Converter datasheet (Rev. D) (https://www.ti.com/lit/ds/symlink/ucc28880.pdf?ref_url=https%253A%252F%252Fwww.ti.com%252Fproduct%252Fko-kr%252FUCC28880&ts=1782134182709#page=31)\nciteturn3search12 [wordlim: 200] Published: 4 months ago; Crawled: last month; Circuit diagram of an isolated flyback converter using the Texas Instruments UCC28880 controller. ...\n- VIN (+): positive input supply. ...\n- VDD: UCC28880 supply pin, connected to the VIN (+) input line.\n- FB: feedback pin, connected to the feedback transistor emitter and resistor R_FB. ...\nIts optical input is on the isolated output side. ...\n- The transformer primary winding is connected between the upper high-voltage rail and the DRAIN switching node. ...\n- A Zener diode is connected in series with the optocoupler LED in this branch.\n- Capacitor C_L is connected across the output rails. ...\nThe circuit provides an isolated output with direct feedback through an optocoupler.\n--------------------------------------------------------------------------------\nUCC28880 700-V, 100-mA Low Quiescent Current\t Off-Line Converter datasheet (Rev. D) (https://www.ti.com/lit/ds/symlink/ucc28880.pdf?ts=1794127292008#page=31)\nciteturn3search13 [wordlim: 200] Published: 4 months ago; Crawled: last month; Isolated flyback converter circuit using the Texas Instruments UCC28880 controller. ...\n- VDD pin of UCC28880 connected to the positive input supply. ...\n  - Transistor collector connected to the VDD/input-positive line. ...\nHigh-voltage switching and primary-side circuit (upper center):** ...\n- Resistor R_FB2 and a capacitor are connected in parallel between the upper high-voltage rail and a common lower node.\n- A diode connects this common node to the switching node. ...\n  - An LED/optical feedback symbol with light arrows. ...\n- Output is labeled VOUT, with positive (+) at the upper rail and negative (−) at the lower rail.\n--------------------- [... 1800 more characters]
```

</details>

### 46. agent

<details>
<summary>Call: exec await eval(load(''))(`.venv/bin/python q.py 'MCR100-6' 'P0102' 'BZT52C5V6' '0.47R%201206' |grep -...</summary>

`input`:

```
await eval(load(''))(`.venv/bin/python q.py 'MCR100-6' 'P0102' 'BZT52C5V6' '0.47R%201206' |grep -E '^(C[0-9]+ (MCR|P01|BZT|12))'|head -15; grep -A6 -i 'CATHODE.*voltage' C190245.txt|head; grep -n -i 'max.*peak\\|external\\|RFB' ti.txt |tail -15; grep -i '431\\|5V' C511906.txt|head`)
```

</details>

<details>
<summary>Output: exec (45 lines)</summary>

```
Script completed
Wall time 0.7 seconds
Output:

C19077402 BZT52C5V6 2699092 0.0173 
C173406 BZT52C5V6 336097 0.016 1 Independent 1uA@2.5V 5.32V~5.88V 5.6V 500mW 80Ω SOD-123 Zener Diodes ROHS
C2932766 BZT52C5V6S 322221 0.0149 1 Independent 1uA@2V 200mW 400Ω 40Ω 5.2V~6V 5.6V SOD-323 Zener Diodes ROHS
C19077441 BZT52C5V6S 205234 0.0191 
C2903913 BZT52C5V6 98569 0.016 1 Independent 1uA@2V 400Ω 40Ω 5.2V~6V 5.6V 500mW SOD-123 Zener Diodes ROHS
C2119 BZT52C5V6 58157 0.0214 -55℃~+150℃ 1 Independent 1uA 400Ω 40Ω 5.2V~6V 5.6V 500mW SOD-123 Zener Diodes ROHS
C22612 BZT52C5V6S 44182 0.0215 1 Independent 1uA 200mW 400Ω 40Ω 5.2V~6V 5.6V SOD-323 Zener Diodes ROHS
C53373674 BZT52C5V6S 34547 0.0132 SOD-323 Zener Diodes ROHS
C397930 BZT52C5V6-7-F 30050 0.0569 -65℃~+150℃ 1 Independent 1uA 370mW 400Ω 40Ω 5.2V~6V 5.6V SOD-123 Zener Diodes ROHS
C49023549 BZT52C5V6 W9 27323 0.0144 
C2891774 BZT52C5V6 27204 0.0124 1 Independent 1uA@1V 400Ω 40Ω 5.2V~6V 5.6V 500mW SOD-123 Zener Diodes ROHS
C2891792 BZT52C5V6S 26233 0.0125 1 Independent 1uA@2V 200mW 400Ω 40Ω 5.2V~6V 5.6V SOD-323 Zener Diodes ROHS
C49023550 BZT52C5V6S W9 21314 0.0139 
C5353031 BZT52C5V6 17339 0.0115 
C173435 BZT52C5V6S 16172 0.0154 1 Independent 1uA@2.5V 200mW 5.2V~6V 5.6V 80Ω SOD-323 Zener Diodes ROHS
    CATHODE      1        3            3              1             1     1      1      2      4         1      I/O           Shunt Current/Voltage input
    REF          2        4            1              8             8     3      3      1      5         3       I            Threshold relative to common anode
                                                   2, 3, 6,
    ANODE        3        5            2                            6     2      6      3      2         2      O             Common pin, normally connected to ground
                                                      7


--
 VKA           Cathode Voltage(2)                                                                                                 37        V
 IKA           Continuos Cathode Current Range                                                                       –100        150       mA
1533:                                                                                                                                         RFB1
1548:                                    GND                                                                                                  RFB1
1585:                                                                           RFB2                     L1
1616:                                                                                                    RFB2
1646:                                                 GND                          RFB1
1650:                                                                            RFB2
1671:                                                                                     RFB2
1673:                              RFB1
1683:                              RFB2
1707:                                                                                       RFB2
1721:                                 RFB
1740:The VDD pin provides a regulated 5-V output but it is not intended as a supply for external load. Do not supply
1741:VDD pin with external voltage source (for example the auxiliary winding of flyback converter).
1750:     Q1, RFB1 should be minimized to reduce coupling to feedback path.
1784:                                                             RFB2                                RFB1
(5) For UnidirectionalOnly, VFW <3.5V for VBR ≤200V and VFM <5.0V for VBR ≥201V.
```

</details>

### 47. agent

<details>
<summary>Call: exec await eval(load(''))(`sed -i 's/a\\[:40\\]/a[:4]/' q.py; .venv/bin/python q.py 'MCR100-6' 'P0102'...</summary>

`input`:

```
await eval(load(''))(`sed -i 's/a\\[:40\\]/a[:4]/' q.py; .venv/bin/python q.py 'MCR100-6' 'P0102' '0.47R%201206' 'BT169' 'X0402' '1R%201206' '2.2mH%20power%20inductor' 'SMNR8060-222' 'BZT52C6V2'`)
```

</details>

<details>
<summary>Output: exec (54 lines)</summary>

```
Script completed
Wall time 1.1 seconds
Output:

MCR100-6
66
C5184437 MCR100-8 15330 0.0332 1.7V 100mW 5mA 600V 60uA 800mA 800mV 8A SOT-23 Thyristors (SCR)/Modules ROHS
C5184415 MCR100-6 12551 0.0327 1.7V 100mW 400V 5mA 60uA 800mA 800mV 8A SOT-23 Thyristors (SCR)/Modules ROHS
C2904835 MCR100-6 11179 0.0438 1 SCR 200uA 400V 5mA 800mA SOT-23 Thyristors (SCR)/Modules ROHS
C2831922 MCR100-8-23-3L 8979 0.0518 -40℃~+125℃ 1 SCR 100mW 1A 4mA 800V 800mV SOT-23-3L Thyristors (SCR)/Modules ROHS
0.47R%201206
59
C2933712 FRC1206F47R0TS 541673 0.0048 -55℃~+155℃ 200V 250mW 47Ω Thick Film Resistor ±1% ±100ppm/℃ 1206 Chip Resistor - Surface Mount 
C137268 RC1206FR-0747RL 529780 0.0082 -55℃~+155℃ 200V 250mW 47Ω Thick Film Resistor ±1% ±100ppm/℃ 1206 Chip Resistor - Surface Mount 
C22356796 RCA0647RJLF 369408 0.0043 -55℃~+155℃ 200V 250mW 47Ω ±100ppm/℃ ±5% 1206 Chip Resistor - Surface Mount ROHS
C351464 PTFR1206B47R0P9 47517 0.2371 -55℃~+125℃ 200V 250mW 47Ω Thin Film Resistor ±0.1% ±25ppm/℃ 1206 Chip Resistor - Surface Mount 
P0102
6
C52792 P0102BL5AA4 3285 0.3474 -40℃~+125℃ 1.7V 200uA 600V 6mA 800mA 800mV 8A SOT-23 Thyristors (SCR)/Modules ROHS
C222358 P0102DA 2AL3 1623 0.2892 -40℃~+125℃ 1.95V 200uA 400V 5mA 800mA 800mV TO-92 Thyristors (SCR)/Modules ROHS
C2965223 P0102MN 5AA4 1109 0.1755 -40℃~+125℃ 1.95V 100mW 200uA 5mA 600V 800mA 800mV 8A SOT-223 Thyristors (SCR)/Modules ROHS
C672193 P0102AL 5AA4 1015 0.293 -40℃~+125℃ 1.7V 100V 200uA 250mA 6mA 800mV SOT-23 Thyristors (SCR)/Modules ROHS
SMNR8060-222
0
2.2mH%20power%20inductor
100
C63167 MPL2012S2R2MHT 21018 0.0704 2.2uH 250mΩ 800mA Multilayer inductor ±20% 0805 Power Inductors ROHS
C168104 FNR6045S222KT 12751 0.1379 12.48Ω 2.2mH 200mA 230mA Magnetic Shielded Inductor ±10% SMD,6x6mm Power Inductors ROHS
C42428025 ZENR4030T222M-2.2mH 7385 0.0733 130mA 2.2mH 27Ω Magnetic Shielded Inductor、-、Crystal Oscillator SMD,4x4mm Power Inductors ROHS
C20613201 YDPK0912-122K 4006 0.3436 1.2mH 2.3Ω 300mA Drum-core inductor ±10% 插件,D11xL15mm Power Inductors ROHS
BT169
26
C784598 BT169D 48858 0.0556 1.5V 100mW 200uA 4mA 600V 800mA 800mV 8A@50Hz TO-92 Thyristors (SCR)/Modules ROHS
C2831919 BT169-23 8579 0.0427 -40℃~+110℃ 1 SCR 1.7V 100mW 10A 4mA 600V 800mA 800mV SOT-23 Thyristors (SCR)/Modules ROHS
C18186836 BT169D-JSM 7522 0.0207 1.5V 100mW 200uA 600V 800mA 800mV 8A One unidirectional thyristor TO-92 Thyristors (SCR)/Module
C278414 BT169DEP 6470 0.2428 1.7V 100mW 400V 5mA 800mA 800mV 9A TO-92 Thyristors (SCR)/Modules ROHS
X0402
9
C375438 E6X0402UYAC1UDA 4308 0.0214 -40℃~+90℃ 1.9V 120° 20mA 50mcd 55mW 588nm 590nm Discrete Diode Water Clear Yellow 0402 LED Indi
C375439 E6X0402QBAC1UDA 2832 0.024 -40℃~+90℃ 120° 3V 465nm 5mA 70mcd 75mW Blue Discrete Diode Water Clear 0402 LED Indication - Di
C375437 E6X0402URAC1UDA 2757 0.02 -40℃~+85℃ 120° 2.1V 55mW 5mA 60mcd 620nm Discrete Diode Red Water Clear 0402 LED Indication - D
C50229447 X0402M-TO-252 2480 0.1172 TO-252 Thyristors (SCR)/Modules ROHS
BZT52C6V2
77
C19077403 BZT52C6V2 161330 0.0179 
C173405 BZT52C6V2 128536 0.0166 1 Independent 1uA@3V 5.89V~6.51V 500mW 50Ω 6.2V SOD-123 Zener Diodes ROHS
C2932739 BZT52C6V2 26668 0.0153 1 Independent 10Ω 150Ω 3uA@4V 5.8V~6.6V 500mW 6.2V SOD-123 Zener Diodes ROHS
C727028 BZT52C6V2S 19020 0.0163 -55℃~+150℃ 1 Independent 10Ω 150Ω 200mW 3uA 5.8V~6.6V 6.2V SOD-323 Zener Diodes ROHS
1R%201206
100
C2907365 FRC1206F1R30TS 5285681 0.0051 -55℃~+155℃ 1.3Ω 200V 250mW Thick Film Resistor ±1% ±200ppm/℃ 1206 Chip Resistor - Surface Mount
C2907366 FRC1206F1R60TS 3901713 0.0052 -55℃~+155℃ 1.6Ω 200V 250mW Thick Film Resistor ±1% ±200ppm/℃ 1206 Chip Resistor - Surface Mount
C2930391 FRC1206F1R50TS 3147017 0.0055 -55℃~+155℃ 1.5Ω 200V 250mW Thick Film Resistor ±1% ±200ppm/℃ 1206 Chip Resistor - Surface Mount
C2907442 FRC1206J1R0 TS 2428622 0.0054 -55℃~+155℃ 1Ω 200V 250mW Thick Film Resistor ±200ppm/℃ ±5% 1206 Chip Resistor - Surface Mount R
```

</details>

### 48. agent

<details>
<summary>Call: exec await eval(load(''))(`.venv/bin/python q.py 'TYN' 'T410' 'BT151%20TO-252' 'T4%20SCR' 'X0402M' 'MC...</summary>

`input`:

```
await eval(load(''))(`.venv/bin/python q.py 'TYN' 'T410' 'BT151%20TO-252' 'T4%20SCR' 'X0402M' 'MCR8' ; .venv/bin/python get.py C50229447; head -65 C50229447.txt`)
```

</details>

<details>
<summary>Output: exec (105 lines)</summary>

```
Script completed
Wall time 3.2 seconds
Output:

X0402M
2
C50229447 X0402M-TO-252 2480 0.1172 TO-252 Thyristors (SCR)/Modules ROHS
C5269109 X0402MB 375 0.5272 
TYN
30
C7498983 TYN1225RG-JSM 13795 0.3803 -40℃~+125℃ 1.2kV 1.5V 1.6V 250A、260A 25A 40mA 500mW One unidirectional thyristor TO-220 Thyrist
C7498980 TYN625RG-JSM 1868 0.3934 -40℃~+125℃@(Tj) 1.5V 1.5V 1W 25A 40mA 60mA 800V 80A One unidirectional thyristor TO-220-3 Thyri
C116891 TYN1012RG 979 1.2408 -40℃~+125℃ 1 SCR 1.3V 1.6V 12A 145A 15mA 1W 1kV 40mA TO-220AB Thyristors (SCR)/Modules ROHS
C53260816 TYN825F-KY 943 0.477 TO-220F Thyristors (SCR)/Modules ROHS
MCR8
5
C3614676 MCR8SDG 45 2.5423 -40℃~+110℃ 1.8V 1V 200uA 400V 6mA 80A@60Hz 8A TO-220AB Thyristors (SCR)/Modules ROHS
C189780 MCR8SNG 12 1.0179 
C6590399 MCR8SNG 9 1.513 -40℃~110℃ 1.8V 500mW 500uA 5uA 800V 80A 8A TO-220AB Thyristors (SCR)/Modules ROHS
C17407935 MCR8SMG 6 3.7503 -40℃~+110℃ 1.8V 1V 200uA 600V 6mA 8A TO-220AB Thyristors (SCR)/Modules ROHS
T410
15
C2938669 TCMT4100 2966 1.7473 -40℃~+100℃ 1.35V 3.75kV 300mV@10mA,1mA 4 5.5us 50% 50mA 600% 60mA 6V 70V 7us DC Phototransistor
C53260817 T410-800SW-KY 2460 0.1392 TO-252 Thyristors (SCR)/Modules ROHS
C5118877 CAT4109V-GT2 2232 0.8281 -40℃~+85℃ 175mA 25V 3 3V~5.5V Built-in Over-Temperature Protection (OTP) PWM SOIC-16 LED Driver
C221462 ACST410-8BTR 1982 0.6442 -40℃~+125℃ 1.7V 10mA 1V 20mA 32A@60Hz 4A 800V TO-252(DPAK) Power Distribution Switches ROHS
T4%20SCR
100
C481447 T44001 247315 0.1625 1 4 40A 5mm 8.4mm M4 Plug-in type (with screw) Tin Top 插件 PCB Welding Terminal ROHS
C7843 SN74LVC1T45DBVR 144933 0.0838 -40℃~+85℃ 1 1 1.65V~5.5V 1.65V~5.5V 420Mbps Bidirectional Tri-State SOT-23-6 Translators, Level
C22400353 MMBT4403 55653 0.0101 
C49230377 LT4532B-351MGN T6 45316 0.1269 -40℃~+85℃ 1.5kV 1CT:1CT 350uH POE SMD-6P,4.6x3.4mm Pulse Transformers(LAN) ROHS
BT151%20TO-252
17
C2900856 BT151 24077 0.1295 -40℃~+125℃ 1 SCR 1.5V 1.75V 120A 12A 30mA 500mW 800V TO-252 Thyristors (SCR)/Modules ROHS
C967628 BT151D 18457 0.2044 -40℃~+125℃ 1.3V 1.55V 10mA 12A 1W 40mA 600V 95A@50Hz TO-252AB(DPAK) Thyristors (SCR)/Modules RO
C19630726 BT151S-500R,118 7067 0.1227 1.75V 120A@50Hz 12A 15mA 30mA 500mW 650V TO-252-4R Thyristors (SCR)/Modules ROHS
C916492 BT151S-500R 5980 0.2349 TO-252(DPAK) Thyristors (SCR)/Modules ROHS
C50229447 https://datasheet.lcsc.com/datasheet/pdf/98e218fb1eea1bdd5619e73894a12ad9.pdf
SCR                                                            X0402
DESCRIPTION
Thanks to highly sensitive triggering levels,
The X0405 SCR is suitable for all applicationswhere the
available gate current is
limited,such ascapacitive discharge ignitions,
motor control in kitchen aids, overvoltage
crowbar protection in low power supplies..

FEATURES
  Symbol             Value          Unit                               Pin assignment
                                                           Package
   IT(RMS)             4             A                                 1     2       3
    ITSM              30             A                     TO-252      K     A       G
 VDRM/VRRM        400/600/800        V                     TO-202      K     A       G
    IGT             10-200          μA
                                                           TO-126      K     A       G

SYMBOL




   ABSOLUTE MAXIMUM RATINGS
                PARAMETER                  SYMBOL           VALUE             UNIT
                                                          X0402D       400
   Repetitive Peak Off-State Voltages      VDRM, VRRM     X0402M       600       V
                                                          X0402N       800
             RMS on-State Current            IT(RMS)           4                 A
 Non-Repetitive Peak On-State Current         ITSM             30                A
               Peak gate current              IGM             1.0                A
               Peak Gate Power                PGM              1                 W
       Peak Reverse Gate Voltage             VRGM              5                 V
     Operating junction temperature            TJ           -40~+125             ℃
             Storage Temperature             TSTG           -40~+150             ℃




Shenzhen DingDeFeng Technology Co.,Ltd                     Tel：+86-755-83677999

SCR                                                                           X0402

ELECTRICAL CHARACTERISTICS (TJ=25°C)
      PARAMETER              SYMBOL   TEST CONDITIONS       MIN   TYP    MAX    UNITS
Peak Repetitive Forward or    IDRM    VAK = Rated VDRM or
                                                                          5      uA
 Reverse Blocking Current     IRRM           VRRM;
   Gate Trigger Current        IGT     VD=12V, RL=100Ω       10          200     uA

   Gate Trigger Voltage       VGT      VD=12V, RL=100Ω            0.65   0.8     V
   Peak Forward On-State
                              VTM           IT= 4A                       1.7     V
         Voltage
        Latch Current          IL          IG=1.2IGT                      6      mA

       Holding Current         IH          IT=50mA                        5      mA

 Gate Non-Trigger Voltage     VGD        VD= VDRM 12V       0.2                   v
  Critical Rate of Rise of              VD=67%VDRM,
                              dV/dt                          10                 V/μs
    Off-State Voltage                     RGK=1kΩ,




```

</details>

### 49. agent

<details>
<summary>Call: exec await eval(load(''))(`sed -n '64,84p' C46656396.txt; sed -n '67,99p' C50229447.txt; grep -i -A5 '...</summary>

`input`:

```
await eval(load(''))(`sed -n '64,84p' C46656396.txt; sed -n '67,99p' C50229447.txt; grep -i -A5 'switching frequency' ti.txt|tail -10; sed -n '232,253p' C131297.txt; grep -i -A6 'SMA\\|dimensions' C412438.txt |tail -24; head -70 C42379244.txt |tail -47; sed -n '1710,1737p' ti.txt`)
```

</details>

<details>
<summary>Output: exec (179 lines)</summary>

```
Script completed
Wall time 0.0 seconds
Output:




                          额定功率                         尺    寸 Dimension    (mm)
      规格 Type            Rated Power
                              W                 D                  L              C1min

                            0.25W
    RXF-0207                0.5W-S           2.5±0.3            6.0±0.5           1.20
                             1W-X



                            0.5W
    RXF-0309                1 W-S            3.3±0.3            9.0±0.5           1.60
                            2W-X



                             1W
    RXF-0410                2 W-S            4.0±0.3            9.8±0.5           1.80




Shenzhen DingDeFeng Technology Co.,Ltd                      Tel：+86-755-83677999

SCR                                                  X0402




Shenzhen DingDeFeng Technology Co.,Ltd   Tel：+86-755-83677999

SCR                                                  X0402




Shenzhen DingDeFeng Technology Co.,Ltd   Tel：+86-755-83677999

                    DMIN
    FSW _ VIN(max)          72kHz ! fSW(max) 61.7kHz
                   tON _ TO                                                                                                      (12)
The duty cycle does not force the MOSFET on time to go below tON_TO. If DMIN/TON_TO < fSW(max), the switching
frequency is reduced by current runaway protection and the maximum average switching frequency is lower than
fSW(max), the converter can't support full load.

The minimum inductance value satisfies both the following conditions:
             VOUT Vd
    L1 !                      2mH
                                                                               Dimensions

                                                              Ref.    Millimeters              Inches
                           E1
                                                                     Min.     Max.         Min.     Max.

                                     D
                                                               A1    1.90     2.45         0.075    0.094
                                                               A2    0.05     0.20         0.002    0.008
                                                               b     1.25     1.65         0.049    0.065
                           E
                                                               c     0.15     0.40         0.006    0.016

                                           A1                  D     2.25     2.90         0.089    0.114

              C                            A2                  E     4.80     5.35         0.189    0.211
                                L                  b
                                                               E1    3.95     4.60         0.156    0.181
                                                               L     0.75     1.50         0.030    0.059

          Figure 8.      Footprint (dimensions in mm)
                                    1.4                2.63          1.4



Maximum Ratings And Electrical Characteristics
Ratings at 25°C ambient temperature unlss otherwise specified.
--
                                                                                                           Item                  Symbol   Tolerance             SMA
    E

F                                                                                                   Carrier width                 A          0.1               2.80
                                                    W
                                                B                                                   Carrier length                B          0.1               5.33
                                                                                                    Carrier depth                 C          0.1               2.36
--
          SMA               7"             2,000           4.0       4,000     183*155*183          178           382*356*392       80,000               16.0

          SMA              11"             5,000           4.0       10,000    290*290*38           330         310*310*360         80,000               11.0
          SMA              13"             7,500           4.0       15,000    335*335*38           330         350*330*360         120,000              14.5


Suggested Pad Layout

                                                                     Symbol                Unit (mm)               Unit (inch)
                                                                           A                 1.68                     0.066


    APPLICATIONS
      * Hybrid substrates that require high density mounting.
      * Programmable controllers




Part No. : LTV-357T Series (Rev.-, August 5, 2013)                                 Page :   1 of 12
BNS-OD-C131/A4

                  LITE-ON TECHNOLOGY CORPORATION
                                Property of LITE-ON Only



    OUTLINE DIMENSIONS
          LTV-357T:




          *1. 3-digit date code.
          *2. Factory identification mark shall be marked
             (Y : Thailand, X : China-TJ, W : China-CZ).
          *3. Rank shall be or shall not be marked.




Part No. : LTV-357T Series (Rev.-, August 5, 2013)          Page :   2 of 12
BNS-OD-C131/A4

                    LITE-ON TECHNOLOGY CORPORATION
                                    Property of LITE-ON Only



    TAPING DIMENSIONS




                      Description                    Symbol    Dimensions in mm ( inches )
       Tape wide                                       W            12  0.3 ( .47 )
       Pitch of sprocket holes                         P0           4  0.1 ( .15 )
                                                       F            5.5  0.1 ( .217 )
       Distance of compartment
                                                                                                                             +
                                                                                                                      CL
                                                                                                                           VOUT
                                                        HVIN
      +                                                                                                                      -
                                            VDD                    DRAIN
    VIN
      -                                                 UCC28880

                 CVDD                       FB
                                                           GND
                                 RFB




                                                 Figure 28. Isolated Flyback Converter




Copyright © 2014–2016, Texas Instruments Incorporated                                         Submit Documentation Feedback       31
                                                           Product Folder Links: UCC28880

UCC28880
SLUSC05D – JULY 2014 – REVISED MAY 2016                                                                                      www.ti.com


9 Power Supply Recommendations
```

</details>

### 50. agent

<details>
<summary>Call: exec await eval(load(''))(`.venv/bin/python q.py '6.8uF%20450V' 'LTV-357T-C' 'EL357N(C)' 'EL357N-C' '1...</summary>

`input`:

```
await eval(load(''))(`.venv/bin/python q.py '6.8uF%20450V' 'LTV-357T-C' 'EL357N(C)' 'EL357N-C' '1R0%202510' '1R0%202512' ; curl -Ls https://www.everlighteurope.com/custom/files/datasheets/DPC-0000014.pdf >el.pdf; pdftotext -layout el.pdf el.txt; head -15 el.txt; .venv/bin/python get.py C42385003 C359074; head -5 C42385003.txt; head -5 C359074.txt`)
```

</details>

<details>
<summary>Output: exec (67 lines)</summary>

```
Script completed
Wall time 2.0 seconds
Output:

LTV-357T-C
6
C119091 LTV-357T-C 365105 0.0687 -55℃~+110℃ 1 1.2V 170mW 200mV@20mA,1mA 3.75kV 35V 3us 4us 50% 50mA 50mA 600% 6V DC Phototransis
C33068 LTV-357T-B 38452 0.0769 -55℃~+110℃ 1 1.2V 200mV@1mA,20mA 3.75kV 35V 3us 4us@2mA,100Ω 50% 50mA 50mA 600% 6V DC Phototran
C119089 LTV-357T 11293 0.1018 -55℃~+110℃ 1.2V 200mV 3.75kV 35V 3us 4us 50% 50mA 50mA 600% 6V DC SOP-4-2.54mm Transistor, Phot
C123197 LTV-357T-D 7077 0.0771 -55℃~+110℃ 1 1.2V 170mW 200mV@20mA,1mA 3.75kV 35V 3us 4us 50% 50mA 50mA 600% 6V DC Phototransis
EL357N-C
7
C42379244 EL357N(C)(TA)-G 622047 0.0605 
C42381015 EL357N(B)(TA)-G 609478 0.0589 
C42385002 EL357N(D)(TA)-G 95531 0.0736 
C42385003 EL357N(C)(TA)-VG 41348 0.0728 
6.8uF%20450V
66
C2832332 EWH2WM6R8F12OT 35412 0.0836 12mm 2000hrs@105℃ 450V 6.8uF 8mm ±20% 插件,D8xL12mm Aluminum Electrolytic Capacitors - Leaded ROH
C721140 EHF2WM6R8F12OT 13524 0.0804 -40℃~+105℃ 12mm 450V 6.8uF 8mm ±20% 插件,D8xL12mm Aluminum Electrolytic Capacitors - Leaded ROHS
C106335 EGD2WM6R8G12OTG 9728 0.0815 10mm 12mm 130mA@100kHz 450V 5mm 6.8uF 6000hrs@105℃ ±20% 插件,D10xL12mm Aluminum Electrolytic Capa
C105347 EWH2WM680M20OT 8121 0.7032 18mm 2000hrs@105℃ 20mm 450V 68uF 7.5mm ±20% 插件,D18xL20mm Aluminum Electrolytic Capacitors - Lea
EL357N(C)
7
C42379244 EL357N(C)(TA)-G 622047 0.0605 
C42381015 EL357N(B)(TA)-G 609478 0.0589 
C42385002 EL357N(D)(TA)-G 95531 0.0736 
C42385003 EL357N(C)(TA)-VG 41348 0.0728 
1R0%202510
8
C5952939 BDHE003225101R0MQ1 2909 0.1609 1uH 3.3A 4.1A 46mΩ ±20% 1210 Power Inductors ROHS
C49340427 ZBJTC322510-1R0MT 965 0.1045 1uH 25mΩ 4.9A 5.3A ±20% 1210 Power Inductors ROHS
C18724398 FTC322510S1R0MBCA 829 0.1013 1uH 30mΩ 5.4A 6A ±20% 1210 Molding Power Inductors ROHS
C2999366 2220251021R00 410 1.9194 -55℃~+105℃ 10mm 21mm 2200uF 25V 5mm ±20% 插件,D10xL21mm Polymer Aluminum Capacitors ROHS
1R0%202512
90
C2941595 RMH25FE1R00 139721 0.0505 -55℃~+155℃ 1Ω 200V 2W Thick Film Resistor ±1% ±400ppm/℃ 2512 Chip Resistor - Surface Mount ROHS
C2934078 FRC2512F51R0TS 92469 0.0351 -55℃~+155℃ 1W 200V 51Ω Thick Film Resistor ±1% ±100ppm/℃ 2512 Chip Resistor - Surface Mount ROH
C5713427 FRP2512J1R0 TS 55542 0.0472 
C2999526 FRC2512F1R00TS 55145 0.0415 -55℃~+155℃ 1W 1Ω 200V Thick Film Resistor ±1% ±200ppm/℃ 2512 Chip Resistor - Surface Mount ROHS
4 PIN SOP PHOTOTRANSISTOR PHOTOCOUPLER
EL357N-G Series
                                                                                                                       Schematic




Features:
!     !      !      !      !     !!                                                                                 Pin Configuration
    • Halogens free                                                                                                1. Anode
     (Br <900 ppm ,Cl <900 ppm , Br+Cl < 1500 ppm)                                                                 2. Cathode
    • Current transfer ratio                                                                                       3. Emitter
     (CTR: 50~600% at IF =5mA, VCE =5V)                                                                            4. Collector
    • High isolation voltage between input and output (Viso=3750 V rms )
    • Compact 4 Pin SOP with a 2.0mm profile
C359074 https://datasheet.lcsc.com/datasheet/pdf/35a35c90207bed47e98de36100a34a5d.pdf
C42385003 https://datasheet.lcsc.com/datasheet/pdf/19537dc919c84021962b2f5e5f031337.pdf
                    LITE-ON TECHNOLOGY CORPORATION
                                    Property of LITE-ON Only



                               Photocoupler
                               Product Data Sheet
                               LTV-357T
                               Spec No. :DS70-2001-012
                               Effective Date: 12/25/2018
```

</details>

### 51. agent

<details>
<summary>Call: exec await eval(load(''))(`.venv/bin/python get.py C721140 C2832332 C119091 C173405 C2941595 C181486; ...</summary>

`input`:

```
await eval(load(''))(`.venv/bin/python get.py C721140 C2832332 C119091 C173405 C2941595 C181486; grep -nE '6R8F12|8×12|8X12|8x12|450V|Surge|surge' C721140.txt|tail -12; grep -n '1.0\\|2.0\\|0.5' C721140.txt|head -10; grep -i -A6 'Supply Current' ti.txt |head; grep -in 'Trr\\|recovery' C412438.txt |head; grep -i 'RMS\\|ECG' C721140.txt|head; grep -i 'tolerance' C46656396.txt|head; grep -in 'SOT\\|TO-' C50229447.txt|head; grep -i 'C Rank\\|357T-C' C119091.txt|head`)
```

</details>

<details>
<summary>Output: exec (56 lines)</summary>

```
Script completed
Wall time 1.5 seconds
Output:

C173405 https://datasheet.lcsc.com/datasheet/pdf/61190d79e0f948958471ae8476bcd111.pdf
C2832332 https://datasheet.lcsc.com/datasheet/pdf/517470fc84284a11e65011bb30511417.pdf
C119091 https://datasheet.lcsc.com/datasheet/pdf/19537dc919c84021962b2f5e5f031337.pdf
C2941595 https://datasheet.lcsc.com/datasheet/pdf/46b748aa205c479d564414fbf46c07dc.pdf
C181486 https://datasheet.lcsc.com/datasheet/pdf/efefaa2d5577e9b82584fe582b6623c8.pdf
C721140 https://datasheet.lcsc.com/datasheet/pdf/7bb7606fc3b5f89ed42ad70b968c9516.pdf
9:AISHI P/N:   EHF2WM6R8F12OT
45:                                                   on Rated      Rated     Surge                Tanδ     Leakage         Max Ripple     Endurance        Dimensions (mm)
53:1                EHF2WM6R8F12OT         6.8        -20,+20       450       500      -40~+105    0.2        86.2             60            5000      8     12   2   0.5 3.5   /      FIG-1
72:   -40℃~+105℃             （160V.DC~450V.DC）
133:                                          在电容器两端施加额定工作电压，并串联                          160V~450V:
139:                                          测试电路如下图：                                    160V~450V:
202:                      Application of DC surge Voltage stated at TABLE-1.       Not more than 200% of the specified value in TABLE-
211:5.1.6   Surge test
578:                                                                    8x12               10x20
637:                                                                                              8x12
47:No.                Aishi Part No.                 Capacitance   Voltage   Voltage             (120Hz)     Current     Current (mArms)    at 105℃
49:                                                      (%)       (VDC)     (VDC)                (Max)    (μA)(5min.)    at105℃120Hz       (Hours)
53:1                EHF2WM6R8F12OT         6.8        -20,+20       450       500      -40~+105    0.2        86.2             60            5000      8     12   2   0.5 3.5   /      FIG-1
72:   -40℃~+105℃             （160V.DC~450V.DC）
116:                                          测试频率：120Hz(±20%)                            容量偏差 : -20%~+20%
118:                                          测试电压：0.5Vrms以下+1.5~ 2.0VDC                  -20%~+20%
119:                         电容量              Measuring frequency: 120Hz±20%
124:                                          0.5Vrms or less +1.5 to 2.0 VDC                        -20
133:                                          在电容器两端施加额定工作电压，并串联                          160V~450V:
134:                                                                                      CV≤1000 I≤0.03CV+15μA，
INL                   Internal supply current, no load FB = 1.25 V (> VFB_TH)                                      58          100       µA
                      Internal supply current, full
IFL                                                      FB = 0.75 V (> VFB_TH)                                    72          120       µA
                      load
ICH0                  Charging VDD Cap current           VVDD = 0 V,                               –3.8          –1.6         –0.4       mA
ICH1                  Charging VDD Cap current           VVDD = 4.4V, VFB = 1.25 V                 –3.4          –1.3        –0.25       mA
                      Internally regulated low
VVDD                  Voltage supply (supplied from                                                  4.5            5           5.5       V
--
the regulator. When the voltage on the HVIN pin rises, the current source is activated and starts to supply current
5:                      SURFACE MOUNT SUPER FAST RECOVERY RECTIFIER
79:Maximum reverse recovery time           (NOTE 1)            trr                                          35                                                     ns
84:Note:1.Reverse recovery condition IF=0.5A,IR=1.0A,Irr=0.25A
97:                                                  Fig.1 Reverse Recovery Time Characteristic And Test Circuit Diagram
No.                Aishi Part No.                 Capacitance   Voltage   Voltage             (120Hz)     Current     Current (mArms)    at 105℃
                                          测试电压：0.5Vrms以下+1.5~ 2.0VDC                  -20%~+20%
                                          0.5Vrms or less +1.5 to 2.0 VDC                        -20
  Temperature coefficient(Actualrmsripple / Ratedrmsmax. ripple)
    b) 阻值允许偏差 Resistance tolerance.
  Color        First digit   Second digit   Third digit                Malutiplier   Tolerance
        Standard resistance tolerance: ±5%、±10%
             Resistance       Tested by Resistance Tolerance Sorter      from            nominal
                                                                         allowable tolerance.
14:    ITSM              30             A                     TO-252      K     A       G
15: VDRM/VRRM        400/600/800        V                     TO-202      K     A       G
17:                                                           TO-126      K     A       G
```

</details>

### 52. agent

<details>
<summary>Call: exec await eval(load(''))(`sed -n '55,105p' C721140.txt; grep -nE 'C |CTR' C119091.txt |head -14; head...</summary>

`input`:

```
await eval(load(''))(`sed -n '55,105p' C721140.txt; grep -nE 'C |CTR' C119091.txt |head -14; head -45 C412438.txt; sed -n '65,103p' C46656396.txt; for pair in 'C50229447 4' 'C119091 2' 'C467163 2' 'C721140 3' 'C5246516 1' 'C50396504 5'; do set -- $pair;pdftoppm -f $2 -l $2 -scale-to 880 -png -singlefile $1.pdf /tmp/$1; done`)
```

</details>

<details>
<summary>Output: exec (329 lines)</summary>

```
Script completed
Wall time 0.8 seconds
Output:

 本承认书规定了HF系列径向引线引出铝电解电容器的技术规范，本技术规范条文解释权归本公司所有。
 This specification covers“HF series” miniature single-ended aluminium electrolytic capacitors，AISHI
 reserves the right of final interpretation for this technical specification.



2 参考标准 APPLICABLE SPECIFICATION
本承认书参考IEC 60384-1、IEC 60384-4、GB/T 2693和GB/T 5993制定。
 This specification consulted the institute of IEC 60384-1,IEC 60384-4,GB/T 2693 and GB/T 5993.




3 工作温度范围 OPERATING TEMPERATURE RANGE
 工作温度范围是电容器在施加额定工作电压条件下，可以长期可靠工作的环境温度范围。
 Operating temperature range is the range of ambient temperature at which the capacitor can be operated
 continuously at rated voltage.
   -40℃~+105℃             （160V.DC~450V.DC）




4 测试环境 CONDITION OF TEST
 如果没有其他规定，标准的测试、检验环境条件如下所示：
 环境温度：15℃~35℃
 相对湿度：45%~75%
 大气压力：86kPa~106kPa

 如果对测试结果有异议，可以在以下条件测试:
 环境温度：20±1℃
 相对湿度：60%~67%
 大气压力：86kPa~106kPa

 Unless otherwise specified, the standard range of atmospheric conditions for making
 measurements and tests are as follows:

 Ambient temperature ：15℃ to 35℃
 Relative humidity ：45% to 75%
 Air pressure：86kPa to 106kPa

 If there may be doubt on the results, measurements shall be made within the following limits:
 Ambient temperature ：20±1℃
 Relative humidity ：60% to 67%
 Air pressure ：86kPa to 106kPa




   File Description                                               Approval Sheet
   Component P/N                     HF                Version   01       Page                            1
                                                        STANDARD MANUAL
8:         ( CTR : MIN. 50% at IF = 5mA, VCE = 5V )
85:                                                                                         ( Ta = 25C )
98:                       Collector Current                         IC                50             mA
100:                       Collector Power Dissipation               PC                150            mW
116:    *1. AC For 1 Minute, R.H. = 40 ~ 60%
135:    ELECTRICAL - OPTICAL CHARACTERISTICS
136:                                                                                           ( Ta = 25C )
155:                       Collector Current           IC        2.5    —       30    mA
158:                    *1 Current Transfer Ratio    CTR         50     —       600   %
178:    *1 CTR         100%
191:    RANK TABLE OF CURRENT TRANSFER RATIO CTR
195:              MODEL NO.                   RANK MARK                  CTR ( % )
200:                 LTV-357T                        C                   200 ~ 400
203:                                    A or B or C or D or No mark       50 ~ 600
                                                                                           ES1A THRU ES1J
                                                                        Reverse Voltage - 50 to 600 Volts            Forward Current - 1.0 Ampere


                      SURFACE MOUNT SUPER FAST RECOVERY RECTIFIER

 Features                                                                                                       DO-214AC/SMA
  The plastic package carries Underwriters Laboratory
     Flammability Classification 94V-0
  For surface mounted applications
  Low reverse leakage                                                                  0.067 (1.70)
                                                                                        0.051 (1.30)
                                                                                                                                                       0.110(2.80)
                                                                                                                                                       0.090(2.30)


  Built-in strain relief,ideal for automated
  placement High forward surge current capability
                                                                                                                        0.177(4.50)
  High temperature soldering guaranteed:                                                                               0.150(3.80)
                                                                                                                                                        0.012(0.305)

   250°C/10 seconds at terminals
                                                                                                                                                        0.006(0.152)




     Glass passivated chip junction                                                             0.097(2.45)
                                                                                                0.073(1.85)

[... 129 lines omitted ...]
Syntax Error (198010): No font in show/space
Syntax Error: Missing language pack for 'Adobe-GB1' mapping
Syntax Error: Unknown font tag 'KSPF2'
Syntax Error (198010): No font in show/space
Syntax Error: Missing language pack for 'Adobe-GB1' mapping
Syntax Error: Unknown font tag 'KSPF2'
Syntax Error (198010): No font in show/space
Syntax Error: Missing language pack for 'Adobe-GB1' mapping
Syntax Error: Unknown font tag 'KSPF2'
Syntax Error (198010): No font in show/space
Syntax Error: Missing language pack for 'Adobe-GB1' mapping
Syntax Error: Unknown font tag 'KSPF2'
Syntax Error (198010): No font in show/space
Syntax Error: Missing language pack for 'Adobe-GB1' mapping
Syntax Error: Unknown font tag 'KSPF2'
Syntax Error (198010): No font in show/space
Syntax Error: Missing language pack for 'Adobe-GB1' mapping
Syntax Error: Unknown font tag 'KSPF2'
Syntax Error (198010): No font in show/space
Syntax Error: Missing language pack for 'Adobe-GB1' mapping
Syntax Error: Unknown font tag 'KSPF2'
Syntax Error (198010): No font in show/space
Syntax Error: Missing language pack for 'Adobe-GB1' mapping
Syntax Error: Unknown font tag 'KSPF2'
Syntax Error (198010): No font in show/space
Syntax Error: Missing language pack for 'Adobe-GB1' mapping
Syntax Error: Unknown font tag 'KSPF2'
Syntax Error (198010): No font in show/space
Syntax Error: Missing language pack for 'Adobe-GB1' mapping
Syntax Error: Unknown font tag 'KSPF2'
Syntax Error (198010): No font in show/space
Syntax Error: Missing language pack for 'Adobe-GB1' mapping
Syntax Error: Unknown font tag 'KSPF2'
Syntax Error (198010): No font in show/space
Syntax Error: Missing language pack for 'Adobe-GB1' mapping
Syntax Error: Unknown font tag 'KSPF2'
Syntax Error (198010): No font in show/space
Syntax Error: Missing language pack for 'Adobe-GB1' mapping
Syntax Error: Unknown font tag 'KSPF2'
Syntax Error (198010): No font in show/space
Syntax Error: Missing language pack for 'Adobe-GB1' mapping
Syntax Error: Unknown font tag 'KSPF2'
Syntax Error (198010): No font in show/space
Syntax Error: Missing language pack for 'Adobe-GB1' mapping
Syntax Error: Unknown font tag 'KSPF2'
Syntax Error (198010): No font in show/space
Syntax Error: Missing language pack for 'Adobe-GB1' mapping
Syntax Error: Unknown font tag 'KSPF2'
Syntax Error (198010): No font in show/space
Syntax Error: Missing language pack for 'Adobe-GB1' mapping
Syntax Error: Unknown font tag 'KSPF2'
Syntax Error (198010): No font in show/space
Syntax Error: Missing language pack for 'Adobe-GB1' mapping
Syntax Error: Unknown font tag 'KSPF2'
Syntax Error (198010): No font in show/space
Syntax Error: Missing language pack for 'Adobe-GB1' mapping
Syntax Error: Unknown font tag 'KSPF2'
Syntax Error (198010): No font in show/space
Syntax Error: Missing language pack for 'Adobe-GB1' mapping
Syntax Error: Unknown font tag 'KSPF2'
Syntax Error (198010): No font in show/space
Syntax Error: Missing language pack for 'Adobe-GB1' mapping
Syntax Error: Unknown font tag 'KSPF2'
Syntax Error (198010): No font in show/space
Syntax Error: Missing language pack for 'Adobe-GB1' mapping
Syntax Error: Unknown font tag 'KSPF2'
Syntax Error (198010): No font in show/space
Syntax Error: Missing language pack for 'Adobe-GB1' mapping
Syntax Error: Unknown font tag 'KSPF2'
Syntax Error (198010): No font in show/space
Syntax Error: Missing language pack for 'Adobe-GB1' mapping
Syntax Error: Unknown font tag 'KSPF2'
Syntax Error (198010): No font in show/space
Syntax Error: Missing language pack for 'Adobe-GB1' mapping
Syntax Error: Unknown font tag 'KSPF2'
Syntax Error (198010): No font in show/space
Syntax Error: Missing language pack for 'Adobe-GB1' mapping
Syntax Error: Unknown font tag 'KSPF2'
Syntax Error (198010): No font in show/space
Syntax Error: Missing language pack for 'Adobe-GB1' mapping
Syntax Error: Unknown font tag 'KSPF2'
Syntax Error (198010): No font in show/space
Syntax Error: Missing language pack for 'Adobe-GB1' mapping
Syntax Error: Unknown font tag 'KSPF2'
Syntax Error (198010): No font in show/space
Syntax Error: Missing language pack for 'Adobe-GB1' mapping
Syntax Error: Unknown font tag 'KSPF2'
Syntax Error (198010): No font in show/space
Syntax Error: Missing language pack for 'Adobe-GB1' mapping
Syntax Error: Unknown font tag 'KSPF2'
Syntax Error (198010): No font in show/space
Syntax Error: Missing language pack for 'Adobe-GB1' mapping
Syntax Error: Unknown font tag 'KSPF2'
Syntax Error (198010): No font in show/space
Syntax Error: Missing language pack for 'Adobe-GB1' mapping
Syntax Error: Unknown font tag 'KSPF2'
Syntax Error (198010): No font in show/space
Syntax Error: Missing language pack for 'Adobe-GB1' mapping
Syntax Error: Unknown font tag 'KSPF2'
Syntax Error (198010): No font in show/space
```

</details>

### 53. agent

<details>
<summary>Call: exec store("i","async (...ns)=>{for(let n of ns)image((await tools.view_image({path:'/tmp/'+n+'.png'})...</summary>

`input`:

```
store("i","async (...ns)=>{for(let n of ns)image((await tools.view_image({path:'/tmp/'+n+'.png'})).image_url)}")
await eval(load("i"))("C119091","C467163","C50229447","C50396504")
```

</details>

<details>
<summary>Output: exec (8 lines)</summary>

```
Script completed
Wall time 0.0 seconds
Output:

[image: images/codex_70d14ac318cb632c.png]
[image: images/codex_08958377b237bf1d.png]
[image: images/codex_1ca69b6cd960fc33.png]
[image: images/codex_9aac6ebab11d59a4.png]
```

</details>

### 54. agent

<details>
<summary>Call: exec await eval(load(''))(`grep -n 'FIG-1\\|α\\|φD\\|d±' C721140.txt|head -15; head -40 C173405.txt; g...</summary>

`input`:

```
await eval(load(''))(`grep -n 'FIG-1\\|α\\|φD\\|d±' C721140.txt|head -15; head -40 C173405.txt; grep -n 'SOT\\|SOD' C173405.txt |head; grep 'ES1J\\|TRR' C412438.txt|head; grep 'Vref\\|VREF' C190245.txt|grep -i '2.4'|head; ls /usr/share/fonts/truetype; kicad-cli pcb export gerbers --help|head -35; head -60 C2941595.txt |tail -12; grep 'Temperature coefficient' -A6 C46656396.txt|head`)
```

</details>

<details>
<summary>Output: exec (117 lines)</summary>

```
Script completed
Wall time 0.2 seconds
Output:

41:                                                                                        FIG-1
53:1                EHF2WM6R8F12OT         6.8        -20,+20       450       500      -40~+105    0.2        86.2             60            5000      8     12   2   0.5 3.5   /      FIG-1
                                                                                                    BZT52C2V0 - BZT52C75
                                                                                          Zener Voltage - 2 to 75 Volts                                                              Peak Pulse Power - 0.5 W


                                         SURFACE MOUNT ZENER DIODE

Features                                                                                                                                                                   SOD-123
 Total power dissipation: Max. 500mW.                                                                         Cathode bar


 Wide zener reverse voltage range 2.0V to 75V.




                                                                                                                                                                                                        0.008(0.20)max.
 Small plastic package suitable for surface mounted design.                      0.028(0.70)                                                                                             0.071(1.80)
                                                                                  0.018(0.45)                                                                                             0.055(1.40)
 Tolerance approximately±5%
                                                                                                                                              0.110(2.80)
                                                                                                                                              0.098(2.50)

                                                                                                                                             0.154 (3.90)
                                                                                                                                             0.138 (3.50)


Mechanical Data
Case : JEDEC SOD-123 Molded plastic body




                                                                                                0.049 (1.25)

                                                                                                               0.037(0.95)
Terminals : Solder plated, solderable per MIL-STD-750,Method 2026
Polarity : Polarity symbol marking on body                                                                                                                  0.018 (0.45)



7:Features                                                                                                                                                                   SOD-123
28:Case : JEDEC SOD-123 Molded plastic body
68:    BZT52C2V0-BZT52C75                                        See table 2                                                                                            SOD-123
240:     SOD-123        7"         3,000    45,000   190*190*190   178           400*400*220             180,000
243:     SOD-123       13"         10,000   30,000   340*350*40    330           370*370*370             240,000
                                                                                           ES1A THRU ES1J
                                                                     ES1A   ES1B     ES1C              ES1D      ES1E         ES1G             ES1J

                                                                                                                                                                                            ES1ATHRU ES1J
                                                                                            ES1J

                                                                                                             ES1A THRU ES1J
    Vref          Reference Voltage         See Figure 7-1      VKA = Vref, IKA = 10mA                              2440 2495 2550            mV
 Vref          Reference Voltage         See Figure 7-1      VKA = Vref, IKA = 10mA                              2440 2495 2550          mV
    Vref          Reference Voltage         See Figure 7-1      VKA = Vref, IKA = 10mA                              2440 2495 2550            mV
                                                                    2440                                              Vref = 2440 mV                                                                        1
dejavu
Usage: export gerbers [--help] [--output OUTPUT_DIR] [--layers LAYER_LIST] [--common-layers COMMON_LAYER_LIST] [--drawing-sheet SHEET_PATH] [--define-var KEY=VALUE]... [--exclude-refdes] [--exclude-value] [--include-border-title] [--sketch-pads-on-fab-layers] [--hide-DNP-footprints-on-fab-layers] [--sketch-DNP-footprints-on-fab-layers] [--crossout-DNP-footprints-on-fab-layers] [--no-x2] [--no-netlist] [--subtract-soldermask] [--disable-aperture-macros] [--use-drill-file-origin] [--precision PRECISION] [--no-protel-ext] [--check-zones] [--variant VAR]... [--board-plot-params] INPUT_FILE

Plot multiple Gerbers for a PCB, including the ability to use stored board plot settings

Positional arguments:
  INPUT_FILE                                       Input file 

Optional arguments:
  -h, --help                                       Shows help message and exits 
  -o, --output                                     Output directory [nargs=0..1] [default: ""]
  -l, --layers                                     Comma separated list of untranslated layer names to include such as F.Cu,B.Cu [nargs=0..1] [default: ""]
  --cl, --common-layers                            Layers to include on each plot, comma separated list of untranslated layer names to include such as F.Cu,B.Cu [nargs=0..1] [default: ""]
  --drawing-sheet                                  Path to drawing sheet, this overrides any existing project defined sheet when used [nargs=0..1] [default: ""]
  -D, --define-var                                 Overrides or adds project variables, can be used multiple times to declare multiple variables.
                                                   Use in the format of '--define-var key=value' or '-D key=value' [nargs=0..1] [default: {}] [may be repeated]
  --erd, --exclude-refdes                          Exclude the reference designator text 
  --ev, --exclude-value                            Exclude the value text 
  --ibt, --include-border-title                    Include the border and title block 
  --sp, --sketch-pads-on-fab-layers                Draw pad outlines and their numbers on front and back fab layers 
  --hdnp, --hide-DNP-footprints-on-fab-layers      Don't plot text & graphics of DNP footprints on fab layers 
  --sdnp, --sketch-DNP-footprints-on-fab-layers    Plot graphics of DNP footprints in sketch mode on fab layers 
  --cdnp, --crossout-DNP-footprints-on-fab-layers  Plot an 'X' over the courtyard of DNP footprints on fab layers, and strikeout their reference designators 
  --no-x2                                          Do not use the extended X2 format 
  --no-netlist                                     Do not generate netlist attributes 
  --subtract-soldermask                            Subtract soldermask from silkscreen 
  --disable-aperture-macros                        Disable aperture macros 
  --use-drill-file-origin                          Use drill/place file origin 
  --precision                                      Precision of Gerber coordinates, valid options: 5 or 6 [nargs=0..1] [default: 6]
  --no-protel-ext                                  Use KiCad Gerber file extension 
  --check-zones                                    Check and refill zones if required 
  --variant                                        The variant name(s) to output, can be used multiple times to specify multiple variants.
                                                   When specifying multiple variants, use ${VARIANT} in the output path to generate separate files for each variant.
                                                   When no --variant argument is provided, the default variant is output. [nargs=0..1] [default: {}] [may be repeated]
  --board-plot-params                              Use the Gerber plot settings already configured in the board file 
     25-2512(6432) 2W




                                                        TA-I TECHNOLOGY CO., LTD

                                                          Document No. TRMH-XX0S001M
         Thick Film High Power Chip Resistors
                                                           Revise Date         2020/09/24
         (RMH series standard Halogen-Free)
                                                          page number              2/13

     Temperature coefficient: ≤350±100 ppm
7、 额定电流：I2(A)=P(W)/R(Ω)
     Rated current: I2(A)=P(W)/R(Ω)
8、降功率曲线图 Power dissipation curve：
  Percentage of rated power dissipation %


```

</details>

### 55. agent

<details>
<summary>Call: exec await eval(load(''))(`pdftoppm -f 2 -l 2 -scale-to 850 -png -singlefile C721140.pdf /tmp/a 2>/dev...</summary>

`input`:

```
await eval(load(''))(`pdftoppm -f 2 -l 2 -scale-to 850 -png -singlefile C721140.pdf /tmp/a 2>/dev/null; pdftoppm -f 1 -l 1 -scale-to 950 -png -singlefile C5246516.pdf /tmp/b 2>/dev/null; cat >parts.py <<'PY'
import json,subprocess,concurrent.futures,sys
def info(c):
 try:
  r=json.loads(subprocess.check_output(['curl','-Ls','https://wmsc.lcsc.com/ftps/wm/product/detail?productCode='+c]))['result']
  print(c,r['productModel'],r['brandNameEn'],r.get('stockNumber'),r['encapStandard'])
 except:print('error',c)
with concurrent.futures.ThreadPoolExecutor(8) as ex:list(ex.map(info,sys.argv[1:]))
PY
.venv/bin/python parts.py C25804 C25879 C23179 C23138 C23206 C23162 C14663 C1591 C15849 C1590 C2128 C22855 C22936 C23128 C25130 C25890 C21190 C22935 C22962 C727028 C181486 C190245 C467163 C119091 C46656396 C46656393 C50396504 C721140 C131297 C412438 C5246516 C50229447 C2941595 C692295`)
await eval(load('i'))("a","b")
```

</details>

<details>
<summary>Output: exec (41 lines)</summary>

```
Script completed
Wall time 1.3 seconds
Output:

C23138 0603WAF3300T5E UNI-ROYAL 1042500 0603
C23206 0603WAF5602T5E UNI-ROYAL 239900 0603
C25804 0603WAF1002T5E UNI-ROYAL 10378300 0603
C23162 0603WAF4701T5E UNI-ROYAL 6693700 0603
C23179 0603WAF4700T5E UNI-ROYAL 1386200 0603
C25879 0402WGF2201TCE UNI-ROYAL 2757600 0402
C1591 CL10B104KB8NNNC Samsung Electro-Mechanics 0 0603
C14663 CC0603KRX7R9BB104 YAGEO 1797700 0603
C2128 1N4148WS JSCJ 1634550 SOD-323
C1590 CL10B104KA8NNNC Samsung Electro-Mechanics 568700 0603
C22855 0603WAF1052T5E UNI-ROYAL 36300 0603
C22936 0603WAF100KT5E UNI-ROYAL 0 0603
C23128 0603WAF9761T5E UNI-ROYAL 45000 0603
C25890 0402WGF3301TCE UNI-ROYAL 605600 0402
C15849 CL10A105KB8NNNC Samsung Electro-Mechanics 34150 0603
C25130 0402WGF6800TCE UNI-ROYAL 312300 0402
C21190 0603WAF1001T5E UNI-ROYAL 4398300 0603
C22935 0603WAF1004T5E UNI-ROYAL 2176300 0603
C181486 UCC28880DR TI 2394 SOIC-7
C727028 BZT52C6V2S TWGMC 19000 SOD-323
C467163 SMNR8040-102MT Shun Xiang Nuo 35200 SMD,8x8mm
C22962 0603WAF2200T5E UNI-ROYAL 934000 0603
C119091 LTV-357T-C LITEON 362140 SOP-4-2.54mm
C190245 TL431BQDBZR TI 26765 SOT-23-3
C46656396 RXF-1WS-100R-J-0309 Hongda 5050 MELF-0309
C131297 STTH112A ST 22050 SMA
C5246516 HV1A477M0607PZ Honor Elec 6255 SMD,D6.3xL7.7mm
C50396504 SMDMOV3225K431KL STE 370 3225
C412438 ES1J MDD(Microdiode Semiconductor) 469100 SMA
C721140 EHF2WM6R8F12OT AISHI 12000 Through Hole,D8xL12mm
C50229447 X0402M-TO-252 DDF 2480 TO-252
C46656393 RXF-1WS-22R-J-0309 Hongda 23200 MELF-0309
C692295 FM32X104K631EGG PSA 10490 1210
C2941595 RMH25FE1R00 TA-I Tech 129590 2512

[image: images/codex_015b11626e7b1fe4.png]
[image: images/codex_861d7c5ca97adf89.png]
```

</details>

### 56. agent

<details>
<summary>Call: exec await eval(load(''))(`pdftoppm -f 3 -l 3 -scale-to 1000 -png -singlefile C721140.pdf /tmp/a 2>/de...</summary>

`input`:

```
await eval(load(''))(`pdftoppm -f 3 -l 3 -scale-to 1000 -png -singlefile C721140.pdf /tmp/a 2>/dev/null; .venv/bin/python q.py 0603WAF2201 0603WAF4702 0603WAF6800 0603WAF3302 '1nF%2050V%200603%20C0G' 0603WAF1800 0603WAF1000; grep -n '6V2' C173405.txt|head`)
await eval(load("i"))("a")
```

</details>

<details>
<summary>Output: exec (31 lines)</summary>

```
Script completed
Wall time 0.9 seconds
Output:

0603WAF6800
1
C23228 0603WAF6800T5E 936016 0.0021 -55℃~+155℃ 100mW 680Ω 75V Thick Film Resistor ±1% ±100ppm/℃ 0603 Chip Resistor - Surface Mount 
0603WAF1800
1
C22828 0603WAF1800T5E 1996480 0.0018 -55℃~+155℃ 100mW 180Ω 75V Thick Film Resistor ±1% ±100ppm/℃ 0603 Chip Resistor - Surface Mount 
0603WAF1000
1
C22775 0603WAF1000T5E 10715141 0.0026 -55℃~+155℃ 100mW 100Ω 75V Thick Film Resistor ±1% ±100ppm/℃ 0603 Chip Resistor - Surface Mount 
0603WAF2201
1
C4190 0603WAF2201T5E 3873494 0.0018 -55℃~+155℃ 100mW 2.2kΩ 75V Thick Film Resistor ±1% ±100ppm/℃ 0603 Chip Resistor - Surface Mount
0603WAF4702
1
C25819 0603WAF4702T5E 4450224 0.0021 -55℃~+155℃ 100mW 47kΩ 75V Thick Film Resistor ±1% ±100ppm/℃ 0603 Chip Resistor - Surface Mount 
1nF%2050V%200603%20C0G
35
C163508 CL10C102JB8NNNC 223620 0.009 1nF 50V C0G ±5% 0603 Multilayer Ceramic Capacitors MLCC - SMD/SMT ROHS
C507408 0603CG102F500NT 89815 0.0222 1nF 50V C0G ±1% 0603 Multilayer Ceramic Capacitors MLCC - SMD/SMT ROHS
C376765 TCC0603COG102J500CT 47221 0.0083 1nF 50V C0G ±5% 0603 Multilayer Ceramic Capacitors MLCC - SMD/SMT ROHS
C77026 GRM1885C1H102JA01D 38328 0.0263 1nF 50V C0G ±5% 0603 Multilayer Ceramic Capacitors MLCC - SMD/SMT ROHS
0603WAF3302
1
C4216 0603WAF3302T5E 1685231 0.0021 -55℃~+155℃ 100mW 33kΩ 75V Thick Film Resistor ±1% ±100ppm/℃ 0603 Chip Resistor - Surface Mount 
177:  BZT52C6V2          WA           5.89             6.2          6.51     5          50                1                        3

[image: images/codex_0c9e7ad8e1606da9.png]
```

</details>

### 57. agent

<details>
<summary>Call: exec await eval(load(''))(`sed -i 's/a\\[:4\\]/a[:100]/' q.py; .venv/bin/python q.py '6.8uF%20450V' '1...</summary>

`input`:

```
await eval(load(''))(`sed -i 's/a\\[:4\\]/a[:100]/' q.py; .venv/bin/python q.py '6.8uF%20450V' '10uF%20450V' '6R8%20450V' '450V%20SMD%20capacitor'|grep -E 'SMD|10X10' |grep -Ei '6R8|6.8u|10uF|100M10|8R2'|head -12; grep -i '1000\\|250' C46656396.txt|head`)
```

</details>

<details>
<summary>Output: exec (22 lines)</summary>

```
Script completed
Wall time 0.8 seconds
Output:

C487281 VMME1252W6R8MV 60 0.3289 10mm 12.5mm 450V 6.8uF ±20% SMD,D10xL12.5mm Aluminum Electrolytic Capacitors - SMD ROHS
C487588 VKME1452W100MV 317 0.441 -40℃~+105℃ 10000hrs@105℃ 10mm 10uF 14.5mm 350mA@100kHz 450V ±20% SMD,D10xL14.5mm Aluminum Elect
C487587 VKMD2052W100MV 3 0.2771 -40℃~+105℃ 10000hrs@105℃ 10uF 20.5mm 260mA@100kHz 450V 8mm ±20% SMD,D8xL20.5mm Aluminum Electro
C487281 VMME1252W6R8MV 60 0.3289 10mm 12.5mm 450V 6.8uF ±20% SMD,D10xL12.5mm Aluminum Electrolytic Capacitors - SMD ROHS
C487588 VKME1452W100MV 317 0.441 -40℃~+105℃ 10000hrs@105℃ 10mm 10uF 14.5mm 350mA@100kHz 450V ±20% SMD,D10xL14.5mm Aluminum Elect
C487281 VMME1252W6R8MV 60 0.3289 10mm 12.5mm 450V 6.8uF ±20% SMD,D10xL12.5mm Aluminum Electrolytic Capacitors - SMD ROHS
C487585 VKMD1652W8R2MV 12 0.2731 -40℃~+105℃ 10000hrs@105℃ 16.5mm 220mA@100kHz 450V 8.2uF 8mm ±20% SMD,D8xL16.5mm Aluminum Electr
C487587 VKMD2052W100MV 3 0.2771 -40℃~+105℃ 10000hrs@105℃ 10uF 20.5mm 260mA@100kHz 450V 8mm ±20% SMD,D8xL20.5mm Aluminum Electro
     0207           0.5W-S         0.22～200                 250              200
     0309               1 W-S      0.22～300                 250              250
                                   0.22～300                 250              300
     0411               2 W-S      0.22～300                 250              350
          试验方法：将试验电阻接入适用的电器中，按照 IEC61000-4-5 测试标准进
IEC61000-4-5 test standard, apply the surge voltage, waveform: 1.2 / 50us; Coupling mode: L-N, L
                          如此循环 1000h，取出后恢复 1—4h
                          hour. By the way, cycle 1000 hours. △R≤±（5%R+0.1Ω）
                        IEC61000-4-5 测试标准进行，施加浪
             surge      accordance with IEC61000-4-5 test
```

</details>

### 58. agent

<details>
<summary>Call: exec await eval(load(''))(`.venv/bin/python parts.py C487281; grep -n '6.3\\|6.0\\|5.0\\|4.0' ti.txt|t...</summary>

`input`:

```
await eval(load(''))(`.venv/bin/python parts.py C487281; grep -n '6.3\\|6.0\\|5.0\\|4.0' ti.txt|tail -10; grep -n '630' C692295.txt|head -4; grep -n 'STTH112' C131297.txt|head -5`)
```

</details>

<details>
<summary>Output: exec (25 lines)</summary>

```
Script completed
Wall time 0.3 seconds
Output:

C487281 VMME1252W6R8MV Ymin 60 SMD,D10xL12.5mm
1060:    time (>500 ns), and is added for improved common-mode-conducted EMI noise performance. D3 can be
1228:Choose a standard resistor size for RFB2 = 51 kΩ. For the high-voltage PNP transistor choose a 500-V rated
1315:                                  230                               33                                                     430                                    209
1459:                               0    0.025 0.05 0.075 0.1 0.125 0.15 0.175      0.2   0.225                           0   0.25   0.5   0.75   1    1.25 1.5   1.75    2   2.25
1474:                                                                         100                                             76.3
1862:            UCC28880DR                NRND        Production            SOIC (D) | 7     2500 | LARGE T&R             Yes                NIPDAU           Level-2-260C-1 YEAR              -40 to 125              U28880
1863:           UCC28880DR.B               NRND        Production            SOIC (D) | 7     2500 | LARGE T&R             Yes                NIPDAU           Level-2-260C-1 YEAR              -40 to 125              U28880
1944:      UCC28880DR               SOIC       D           7        2500        330.0        12.4        6.4    5.2       2.1    8.0    12.0    Q1
1975:       UCC28880DR                SOIC              D            7           2500      353.0        353.0         32.0
2032:    [4.81-5.00]                                                                                      [3.81]
18:Description : Size 0402~2225, C0G/X7R/Y5V, 100Vdc~630Vdc
55:Description : Size 0402~2225, C0G/X7R/Y5V, 100Vdc~630Vdc
99:       FM                        100V≤Rated Voltage≤630V series                                   101           100Vdc                251            250Vdc                 501               500Vdc
100:                                                                                                  201           200Vdc                401            400Vdc                 631               630Vdc
1:                                                                                       STTH112
12:Description                                                                  STTH112
14:The STTH112, which is using ST ultrafast high
20:                                                             STTH112A                  STTH112U
36:
Electrical characteristics                                                                                        STTH112
```

</details>

### 59. agent

<details>
<summary>Call: exec await eval(load(''))(`sed -n '2012,2055p' ti.txt; grep -A3 '2.482\\|2483\\|2482' C190245.txt |hea...</summary>

`input`:

```
await eval(load(''))(`sed -n '2012,2055p' ti.txt; grep -A3 '2.482\\|2483\\|2482' C190245.txt |head -10; grep -i 'Vdc\\|delta' C53446705.txt|head; grep -n 'BZT52C6V2' C173405.txt`)
```

</details>

<details>
<summary>Output: exec (60 lines)</summary>

```
Script completed
Wall time 0.0 seconds
Output:




                                                                                                                                       C

                                                                                                                       SEATING PLANE
                                   .228-.244 TYP
                                   [5.80-6.19]
                                                                                                                            .004 [0.1] C
         A                                  PIN 1 ID AREA


                                                                               8
                  1


                                                                                   .100
                                                                                   [2.54]
                                                                                                       2X
    .189-.197                                                                                        .150
    [4.81-5.00]                                                                                      [3.81]
      NOTE 3
                                                                                        4X .050
                                                                                           [1.27]
                  4
                                                                               5
                                                                                            7X .012-.020
                      B               .150-.157                                                [0.31-0.51]
                                                                                                                                   .069 MAX
                                      [3.81-3.98]                                               .010 [0.25]     C A B               [1.75]
                                        NOTE 4




                                                                                             .005-.010 TYP
                                                                                             [0.13-0.25]




                                     SEE DETAIL A


 Vref          Reference Voltage         See Figure 7-1      VKA = Vref, IKA = 10mA                              2483 2495 2507            mV
               Deviation of reference
 VI(dev)       input voltage over full   See Figure 7-1      VKA = Vref, IKA = 10mA                                          6    16       mV
               temperature range (1)
--
 Vref          Reference Voltage         See Figure 7-1      VKA = Vref, IKA = 10mA                              2483 2495 2507          mV
               Deviation of reference
 VI(dev)       input voltage over full   See Figure 7-1      VKA = Vref, IKA = 10mA                                       14     34      mV
               temperature range (1)
--
                                           -                                  160~400VDC                              450~VDC
177:  BZT52C6V2          WA           5.89             6.2          6.51     5          50                1                        3
```

</details>

### 60. agent

I’ve moved to an all-surface-mount layout with two parallel reservoir capacitors. That lowers the board height and avoids hand-forming leads. I also chose the UCC28880 for its startup and overload control, and added an independent output crowbar for a failed feedback loop.

<details>
<summary>Call: exec await eval(load(''))(`cat > board.py &lt;&lt;'PY' import pcbnew as k, math,csv,json,os,itertools from s...</summary>

`input`:

```
await eval(load(''))(`cat > board.py <<'PY'
import pcbnew as k, math,csv,json,os,itertools
from shapely.geometry import Point,LineString,box
from collections import defaultdict
out='../output/'
def table(name,h,rows):
 with open(out+name+'.csv','w') as f:
  w=csv.writer(f);w.writerow(h.split());w.writerows(rows)
W,H=55,30
def pos(x,y):return k.VECTOR2I_MM(x,H-y)
mm=k.FromMM
B=k.BOARD()
B.GetDesignSettings().SetAuxOrigin(pos(0,0))
B.GetDesignSettings().m_SolderMaskExpansion=mm(.04)
nets={};pads={};sol=[];geom=[];parts={};lines=[];holes=[];art=[];bom=[];cpl=[]
def net(n):
 if n not in nets:
  nets[n]=k.NETINFO_ITEM(B,n);B.Add(nets[n])
 return nets[n]
def silk(x,y,s,h=.9,a=0):
 t=k.PCB_TEXT(B);t.SetText(s);t.SetLayer(k.F_SilkS);t.SetPosition(pos(x,y));t.SetTextSize(k.VECTOR2I_MM(h,h));t.SetTextThickness(mm(.15));t.SetTextAngle(k.EDA_ANGLE(a,k.DEGREES_T));B.Add(t);art.append((x,y,s,h,a))
def seg(x,y,X,Y,w=.15,layer=k.F_SilkS):
 z=k.PCB_SHAPE(B);z.SetShape(k.SHAPE_T_SEGMENT);z.SetStart(pos(x,y));z.SetEnd(pos(X,Y));z.SetWidth(mm(w));z.SetLayer(layer);B.Add(z)
for a in [(0,0,W,0),(0,0,0,H),(W,0,W,H),(0,H,W,H)]:seg(*a,.05,k.Edge_Cuts)
def part(r,x,y,a,fp,v,mpn,lc,N):
 global f,rot,ref,nt
 ref=r;nt=N.split();rot=a
 parts[r]=(x,y,a,fp,v,nt)
 if lc:
  bom.append((r,v,mpn,'C'+str(lc),fp,'no'));cpl.append((r,x,y,'Top',a%360))
 f=k.FOOTPRINT(B);f.SetFPID(k.LIB_ID('Live5',fp));f.SetReference(r);f.SetValue(v);f.Reference().SetVisible(False);f.Value().SetVisible(False);f.SetPosition(pos(x,y));f.SetAttributes(k.FP_THROUGH_HOLE if not lc else k.FP_SMD);B.Add(f)
def loc(x,y):
 X,Y,a=parts[ref][:3]
 for _ in range((a%360)//90): x,y=-y,x
 return round(X+x,5),round(Y+y,5)
def dim(w,h):return (h,w) if rot%180 else (w,h)
def solid(x,y,z,w,h,d,i=0,ax=''):
 X,Y=loc(x,y);w,h=dim(w,h);X-=w/2;Y-=h/2
 if ax in ('x','y') and rot%180:ax='y' if ax=='x' else 'x'
 n=nt[i-1] if i else ''
 sol.append([ref,'cylinder' if ax else 'box',round(X,5),round(Y,5),z,w,h,d,ax,'metal' if i else 'insulating',n])
 g=Point(X+w/2,Y+h/2).buffer(w/2) if ax=='z' else box(X,Y,X+w,Y+h)
 geom.append((ref,n,g,z,z+d,'body'))
def pad(i,x,y,w,h,dr=0):
 X,Y=loc(x,y);w,h=dim(w,h);n=nt[i-1];p=k.PAD(f);p.SetNumber(str(i));p.SetPosition(pos(X,Y));p.SetSize(k.VECTOR2I_MM(w,h));p.SetNet(net(n))
 if dr:
  p.SetAttribute(k.PAD_ATTRIB_PTH);p.SetShape(k.PAD_SHAPE_CIRCLE);p.SetDrillSize(k.VECTOR2I_MM(dr,dr));p.SetLayerSet(p.PTHMask());holes.append((X,Y,dr))
 else:
  p.SetAttribute(k.PAD_ATTRIB_SMD);p.SetShape(k.PAD_SHAPE_RECT);p.SetLayerSet(p.SMDMask())
 f.Add(p);pads[ref+'.'+str(i)]=(X,Y,n)
 geom.append((ref,n,Point(X,Y).buffer(w/2) if dr else box(X-w/2,Y-h/2,X+w/2,Y+h/2),-1.6 if dr else 0,0,'pad'))
def pair(p,w,h):
 for i,t in enumerate([-1,1],1):pad(i,t*p,0,w,h)
def chip(r,x,y,a,N,v,m,c,fp='0603'):
 part(r,x,y,a,fp,v,m,c,N)
 l,w,h,e,p,dx,dy={'0603':(1.7,.9,.9 if r[0]=='C' else .55,.45,.81,.86,.96),'1210':(3.5,2.8,2.8,.8,1.48,1.1,2.9),'2512':(6.5,3.3,.75,1,2.95,1.7,3.45)}[fp]
 pair(p,dx,dy);solid(0,0,0,l-2*e,w,h)
 for i,t in enumerate([-1,1],1):solid(t*(l-e)/2,0,0,e,w,h,i)
def res(i,x,y,a,N,c):
 v,lc={'47k':('4702',25819),'33k':('3302',4216),'330':('3300',23138),'680':('6800',23228),'2k2':('2201',4190),'100':('1000',22775),'1k':('1001',21190)}[c]
 chip('R'+str(i),x,y,a,N,c+' 1%','0603WAF'+v+'T5E',lc)
def hv(i,x,y,a,N):
 chip('C'+str(i),x,y,a,N,'100n 630V','FM32X104K631EGG',692295,'1210')
def fuse(i,x,y,a,N):
 v='100' if i==1 else '22';part('F'+str(i),x,y,a,'MELF-0309',v+'R fusible 1W','RXF-1WS-'+v+'R-J-0309',46656396 if i==1 else 46656393,N)
 pair(3.95,2.75,3.9);solid(0,0,0,5.1,3.6,3.6,0,'x')
 for j,t in enumerate([-1,1],1):solid(t*3.65,0,0,2.2,3.6,3.6,j,'x')
def diode(i,x,y,a,N):
 z=i==4
 part('D'+str(i),x,y,a,'SOD-123' if z else 'SMA',*([('1200V 1A','STTH112A',131297)]*2+[('600V 1A 35ns','ES1J',412438),('6V2','BZT52C6V2',173405)])[i-1],N)
 pair(*((1.7,1.1,1.1) if z else (2.05,1.7,1.95)))
 solid(0,0,.15,2.8 if z else 4.6,1.8 if z else 2.9,1.1 if z else 2.35)
 for j,t in enumerate([-1,1],1):solid(t*(1.63 if z else 1.9),0,0,.65 if z else 1.55,.7 if z else 1.7,.42,j)
def cap(i,x,y,a):
 big=i<3
 part('C'+str(i),x,y,a,'V10x10.5' if big else 'V6.3x7.7',*(('4u7 450V','JVL450V4R7M10X10',53446705) if big else ('470u 10V','HV1A477M0607PZ',5246516)),'RAW N' if big else 'V5 N')
 d,s,h,p,b,w=(10.5,10.8,11.5,4.55,4,2) if big else (6.8,6.8,7.9,2.85,2.9,1.5)
 pair(p,b,w);solid(0,0,.2,s,s,1);solid(0,0,1.2,d,d,h-1.2,2,'z')
 for j,t in enumerate([-1,1],1):solid(t*(3.8 if big else 2.25),0,0,3.8 if big else 2.85,1.2 if big else .8,.32,j)
def coil(i,x,y,a,N):
 part('L'+str(i),x,y,a,'SMNR8040','1mH','SMNR8040-102MT',467163,N)
 pair(3,2.2,7.5);solid(0,0,.55,8.3,8.3,3.45)
 for j,t in enumerate([-1,1],1):solid(t*3,0,0,2.3,6.6,.55,j)
for i,(x,y,n,v) in enumerate([(2,27.4,'L','L'),(2,22.4,'N','N'),(53,3,'V5','+5V'),(53,8,'N','0V')],1):
 part('J'+str(i),x,y,0,'Wire',v,'',0,n);pad(1,0,0,2.5,2.5,1.3)
fuse(1,10,27.4,0,'L AC')
part('RV1',7.7,20.2,0,'MOV3225','275VAC','SMDMOV3225K431KL',50396504,'N AC')
pair(4,3.45,4.4);solid(0,0,.25,8.2,6.5,4.55)
for i,t in enumerate([-1,1],1):solid(3.5*t,0,0,1.7,3.3,.38,i)
fuse(2,6.4,14.5,0,'AC LIM')
diode(1,15.5,14.5,180,'MID LIM')
diode(2,22.4,14.5,180,'RAW MID')
cap(1,7,6,180);cap(2,20.55,6,180)
fuse(3,19.6,18.75,180,'RAW DM')
coil(1,21.65,25.45,0,'DM BUS')
hv(3,28.5,3.2,90,'N RAW')
hv(4,27.15,12.6,90,'N BUS')
hv(5,30.45,7.4,0,'BUS N')
part('U1',32,15.55,0,'SOIC7','700V buck','UCC28880DR',181486,'SW SW FB VDD BUS NC X BUS')
# pin 7 omitted. Rotate 180
rot=180;parts[ref]=(*parts[ref][:2],180,*parts[ref][3:]);cpl[-1]=('U1',32,15.55,'Top',180)
solid(0,0,.15,3.98,5,1.6)
for i in [1,2,3,4,5,6,8]:
 t=-1 if i<=4 else 1;y=1.27*(2.5-i if t<0 else i-6.5)
 pad(i,t*2.7,y,1.55,.62);solid(t*2.54,y,0,1.12,.51,.95,i)
diode(3,32,11.15,180,'SW N')
coil(2,36,4.9,0,'SW LX')
coil(3,45,4.9,0,'LX V5')
cap(8,49.25,13.55,180)
# opto LED on right
part('U2',39.8,21.85,180,'SOP4','CTR C','LTV-357T-C',119091,'LED K FB COL')
solid(0,0,.15,4.6,4.15,2.05)
for i,(t,y) in enumerate([(-1,1.27),(-1,-1.27),(1,-1.27),(1,1.27)],1):
 pad(i,3.1*t,y,1.65,1.1);solid(2.925*t,y,0,1.35,.55,1.25,i)
chip('C6',37.25,16.35,90,'SW VDD','100n 50V','CC0603KRX7R9BB104',14663)
chip('C7',39,15.55,90,'SW FB','1n 50V','CL10C102JB8NNNC',163508)
res(1,34.8,20.6,90,'VDD COL','47k')
res(2,40.6,15.55,90,'SW FB','33k')
res(3,44.6,19.15,0,'LED V5','330')
res(4,44.65,21.95,90,'LED K','680')
part('U3',41,27.5,0,'SOT23','2.495V','TL431BQDBZR',190245,'K SENSE N')
solid(0,0,.1,3.04,1.75,1.35)
for i,(x,y) in enumerate([(-.95,-1.1),(.95,-1.1),(0,1.1)],1):
 pad(i,x,y,.87,1.15);solid(x,y,0,.51,.86,.85,i)
res(5,43.95,26.35,0,'SENSE V5','2k2');res(6,43.95,28.45,0,'SENSE N','2k2')
# OVP
part('Q1',50.65,24.3,0,'TO252','SCR','X0402M-TO-252',50229447,'N AN G')
solid(0,1.65,.45,6.8,6.5,2.05);pad(2,0,2,6.8,6);solid(0,2,0,5.7,5.9,.45,2)
for i,x in [(1,-2.28),(3,2.28)]:
 pad(i,x,-4.1,1.5,2.4);solid(x,-3.3,0,1.15,3.65,1.15,i)
chip('R7',30,27,90,'V5 AN','1R 2W','RMH25FE1R00',2941595,'2512')
diode(4,38.5,27.45,0,'V5 Z')
res(8,37,25.5,0,'Z G','100');res(9,34,25.5,0,'G N','1k')
# ROUTE
PY
.venv/bin/python board.py`)
```

</details>

<details>
<summary>Output: exec (4 lines)</summary>

```
Script completed
Wall time 0.5 seconds
Output:

```

</details>

### 61. agent

<details>
<summary>Call: exec await eval(load(''))(`cat >> board.py &lt;&lt;'PY' def via(n,x,y): z=k.PCB_VIA(B);z.SetPosition(pos(x,y...</summary>

`input`:

```
await eval(load(''))(`cat >> board.py <<'PY'
def via(n,x,y):
 z=k.PCB_VIA(B);z.SetPosition(pos(x,y));z.SetWidth(mm(.65));z.SetDrill(mm(.3));z.SetNet(net(n));B.Add(z)
 geom.append(('via',n,Point(x,y).buffer(.325),-1.6,0,'pad'));holes.append((x,y,.3))
def tr(n,*points,w=.4,b=0):
 last=None
 for pt in points:
  if type(pt)==str:
   x,y,m=pads[pt];assert m==n,(pt,n,m)
  elif pt==0:
   via(n,x,y);b=1-b;continue
  else:x,y=pt
  if last and last!=(x,y):
   a=k.PCB_TRACK(B);a.SetStart(pos(*last));a.SetEnd(pos(x,y));a.SetWidth(mm(w));a.SetLayer(k.B_Cu if b else k.F_Cu);a.SetNet(net(n));B.Add(a)
   lines.append((n,*last,x,y,w,b));geom.append(('wire',n,LineString((last,(x,y))).buffer(w/2),-1.6*b,-1.6*b,'wire'))
  last=x,y
# TRACES
def req(a,b):
 if 'L' in {a,b}:return 1.5
 group=lambda n:1 if n in ['SW','LX','VDD','FB','COL'] else 2 if n in ['RAW','BUS','DM','NC'] else 3 if n in ['AC','LIM','MID'] else 0
 i,j=sorted([group(a),group(b)])
 if a==b or i==j!=3 or {a,b}=={'AC','LIM'}:return .17
 if j==3 and i in [1,2,3]:return .88
 if j==2 or j==3:return .69
 return .51
def check():
 errors={}
 for r,n,g,z,Z,t in geom:
  x,y,X,Y=g.bounds
  if min(x,y,W-X,H-Y)<(.29 if n else 0)-1e-5:print('edge',r,n,g.bounds)
 for (r,n,g,z,Z,t),(s,m,h,u,U,v) in itertools.combinations(geom,2):
  if n==m and n:continue
  if not (n and m):
   if r==s or t!='body' or v!='body':continue
   d=.09
  else:d=req(n,m)
  if max(z-U,u-Z)>d:continue
  dist=math.hypot(g.distance(h),max(0,z-U,u-Z))
  key=(r,n,s,m)
  if dist+.0001<d and (key not in errors or dist<errors[key][0]):errors[key]=(round(dist,3),d,g.bounds,h.bounds)
 for k1,v in errors.items():print(*k1,*v)
check()
k.SaveBoard('live.kicad_pcb',B)
table('bom','ref value mpn lcsc footprint hand_formed',bom)
table('cpl','Designator Mid_X Mid_Y Layer Rotation',cpl)
table('bodies','ref shape x_mm y_mm z_mm dx_mm dy_mm dz_mm axis surface net',sol)
br=k.LoadBoard('live.kicad_pcb')
table('netlist','ref pin net x_mm y_mm side',sorted((fp.GetReference(),p.GetNumber(),p.GetNetname(),round(k.ToMM(p.GetPosition().x),5),round(H-k.ToMM(p.GetPosition().y),5),'through' if p.GetDrillSize().x else 'top')for fp in br.GetFootprints()for p in fp.Pads() if p.GetNetname()))
json.dump([W,H,parts,lines,holes,art],open('board.json','w'))
if __name__=='__main__':
 from reportlab.pdfgen import canvas
 import fitz
 c=canvas.Canvas('map.pdf',pagesize=(W*24,H*24));c.scale(24,24)
 for r,n,g,z,Z,t in geom:
  if t=='body' and not n:
   c.setFillColorRGB(.86,.91,.94);c.setStrokeColorRGB(.4,.4,.5);c.setLineWidth(.035);x,y,X,Y=g.bounds;c.rect(x,y,X-x,Y-y,fill=1)
 for b0 in [1,0]:
  for n,x,y,X,Y,w,b in lines:
   if b==b0:
    c.setLineWidth(w);c.setStrokeColorRGB(*((.55,.7,1) if b else (.9,.45,.35)));c.setLineCap(1);c.line(x,y,X,Y)
 for r,n,g,z,Z,t in geom:
  if t=='pad':
   x,y,X,Y=g.bounds;c.setFillColorRGB(.98,.76,.51);c.rect(x,y,X-x,Y-y,fill=1,stroke=0);c.setFillColorRGB(0,0,0);c.setFont('Helvetica',.42);c.drawCentredString((x+X)/2,(y+Y)/2-.15,n)
 for r,(x,y,*_) in parts.items():
  c.setFillColorRGB(.08,.15,.5);c.setFont('Helvetica-Bold',.65);c.drawCentredString(x,y-.21,r)
 c.save();doc=fitz.open('map.pdf');doc[0].get_pixmap().save('/tmp/map.png')
PY
.venv/bin/python board.py; head ../output/netlist.csv`)
await eval(load('i'))('map')
```

</details>

<details>
<summary>Output: exec (30 lines)</summary>

```
Script completed
Wall time 1.1 seconds
Output:

/app/design/.venv/lib/python3.12/site-packages/fitz/__init__.py:17: FutureWarning: The `fitz` API is deprecated and will be removed in future. Use `import pymupdf` instead.
  warnings.warn(
edge R7 AN (28.275, 29.099999999999998, 31.725, 30.8)
edge R7 AN (28.35, 29.25, 31.650000000000002, 30.25)
RV1 AC F3 DM 0.85 0.88 (9.975, 18.0, 13.424999999999999, 22.4) (14.275, 16.8, 17.025, 20.7)
C1 RAW C2 N 0.45 0.69 (9.55, 5.0, 13.55, 7.0) (14.0, 5.0, 18.0, 7.0)
C2  C4 N 0.0 0.09 (15.15, 0.5999999999999996, 25.950000000000003, 11.4) (25.75, 10.85, 28.55, 11.65)
C5 N L2 SW 0.0 0.51 (31.38, 5.95, 32.48, 8.85) (31.9, 1.1500000000000004, 34.1, 8.65)
C5 N L2  0.0 0.09 (31.400000000000002, 6.0, 32.2, 8.8) (31.85, 0.75, 40.150000000000006, 9.05)
U3  D4  0.0 0.09 (39.48, 26.625, 42.519999999999996, 28.375) (37.1, 26.55, 39.9, 28.35)
U3  D4 Z 0.0 0.09 (39.48, 26.625, 42.519999999999996, 28.375) (39.805, 27.099999999999998, 40.455, 27.799999999999997)
U3 K D4 Z 0.0 0.17 (39.614999999999995, 25.825, 40.485, 26.974999999999998) (39.650000000000006, 26.9, 40.75, 28.0)
U3 K D4  0.0 0.09 (39.794999999999995, 25.97, 40.30499999999999, 26.83) (37.1, 26.55, 39.9, 28.35)
U3 N D4 Z 0.025 0.17 (40.565, 28.025000000000002, 41.435, 29.175) (39.650000000000006, 26.9, 40.75, 28.0)
ref,pin,net,x_mm,y_mm,side
C1,1,RAW,11.55,6.0,top
C1,2,N,2.45,6.0,top
C2,1,RAW,25.1,6.0,top
C2,2,N,16.0,6.0,top
C3,1,N,28.5,1.72,top
C3,2,RAW,28.5,4.68,top
C4,1,N,27.15,11.12,top
C4,2,BUS,27.15,14.08,top
C5,1,BUS,28.97,7.4,top

[image: images/codex_b277b828884cf05b.png]
```

</details>

### 62. agent

<details>
<summary>Call: exec await eval(load(''))(`cat >patch &lt;&lt;'PY' s=open('board.py').read() for a,b in [('7.7,20.2','7.85,2...</summary>

`input`:

```
await eval(load(''))(`cat >patch <<'PY'
s=open('board.py').read()
for a,b in [('7.7,20.2','7.85,20.2'),('19.6,18.75','19.95,18.75'),('cap(1,7,','cap(1,6.55,'),('27.15,12.6','27.6,12.6'),('30.45,7.4,0','29.7,20.7,0'),('30,27,90','31.1,27.15,0'),('38.5,27.45,0','38.5,11.45,0'),('37,25.5,0','42.45,11.45,0'),('34,25.5,0','42.45,13.3,180'),('28.5,3.2','29.1,4.2'),('47k\\')','47k\\')'),('if a==b or','if a!=b and "LX" in [a,b]:return .69\\n if a==b or'),('import fitz','import pymupdf as fitz')]:
 s=s.replace(a,b)
open('board.py','w').write(s)
PY
.venv/bin/python patch; .venv/bin/python board.py; cat ../output/netlist.csv`)
await eval(load('i'))('map')
```

</details>

<details>
<summary>Output: exec (86 lines)</summary>

```
Script completed
Wall time 0.5 seconds
Output:

edge C1 N (0.0, 5.0, 4.0, 7.0)
C4  U1 BUS 0.0 0.09 (26.200000000000003, 11.65, 29.000000000000004, 13.55) (28.900000000000002, 13.389999999999999, 30.020000000000003, 13.899999999999999)
ref,pin,net,x_mm,y_mm,side
C1,1,RAW,11.1,6.0,top
C1,2,N,2.0,6.0,top
C2,1,RAW,25.1,6.0,top
C2,2,N,16.0,6.0,top
C3,1,N,29.1,2.72,top
C3,2,RAW,29.1,5.68,top
C4,1,N,27.6,11.12,top
C4,2,BUS,27.6,14.08,top
C5,1,BUS,28.22,20.7,top
C5,2,N,31.18,20.7,top
C6,1,SW,37.25,15.54,top
C6,2,VDD,37.25,17.16,top
C7,1,SW,39.0,14.74,top
C7,2,FB,39.0,16.36,top
C8,1,V5,52.1,13.55,top
C8,2,N,46.4,13.55,top
D1,1,MID,17.55,14.5,top
D1,2,LIM,13.45,14.5,top
D2,1,RAW,24.45,14.5,top
D2,2,MID,20.35,14.5,top
D3,1,SW,34.05,11.15,top
D3,2,N,29.95,11.15,top
D4,1,V5,36.8,11.45,top
D4,2,Z,40.2,11.45,top
F1,1,L,6.05,27.4,top
F1,2,AC,13.95,27.4,top
F2,1,AC,2.45,14.5,top
F2,2,LIM,10.35,14.5,top
F3,1,RAW,23.9,18.75,top
F3,2,DM,16.0,18.75,top
J1,1,L,2.0,27.4,through
J2,1,N,2.0,22.4,through
J3,1,V5,53.0,3.0,through
J4,1,N,53.0,8.0,through
L1,1,DM,18.65,25.45,top
L1,2,BUS,24.65,25.45,top
L2,1,SW,33.0,4.9,top
L2,2,LX,39.0,4.9,top
L3,1,LX,42.0,4.9,top
L3,2,V5,48.0,4.9,top
Q1,1,N,48.37,20.2,top
Q1,2,AN,50.65,26.3,top
Q1,3,G,52.93,20.2,top
R1,1,VDD,34.8,19.79,top
R1,2,COL,34.8,21.41,top
R2,1,SW,40.6,14.74,top
R2,2,FB,40.6,16.36,top
R3,1,LED,43.79,19.15,top
R3,2,V5,45.41,19.15,top
R4,1,LED,44.65,21.14,top
R4,2,K,44.65,22.76,top
R5,1,SENSE,43.14,26.35,top
R5,2,V5,44.76,26.35,top
R6,1,SENSE,43.14,28.45,top
R6,2,N,44.76,28.45,top
R7,1,V5,28.15,27.15,top
R7,2,AN,34.05,27.15,top
R8,1,Z,41.64,11.45,top
R8,2,G,43.26,11.45,top
R9,1,G,43.26,13.3,top
R9,2,N,41.64,13.3,top
RV1,1,N,3.85,20.2,top
RV1,2,AC,11.85,20.2,top
U1,1,SW,34.7,13.645,top
U1,2,SW,34.7,14.915,top
U1,3,FB,34.7,16.185,top
U1,4,VDD,34.7,17.455,top
U1,5,BUS,29.3,17.455,top
U1,6,NC,29.3,16.185,top
U1,8,BUS,29.3,13.645,top
U2,1,LED,42.9,20.58,top
U2,2,K,42.9,23.12,top
U2,3,FB,36.7,23.12,top
U2,4,COL,36.7,20.58,top
U3,1,K,40.05,26.4,top
U3,2,SENSE,41.95,26.4,top
U3,3,N,41.0,28.6,top

[image: images/codex_ff651f51671df5bc.png]
```

</details>

### 63. agent

<details>
<summary>Call: exec await eval(load(''))(`sed -i "s/4.55,4,2/4.45,3.6,2/; s/27.6,12.6/27.55,12.35/;s/41,27.5/38.75,27...</summary>

`input`:

```
await eval(load(''))(`sed -i "s/4.55,4,2/4.45,3.6,2/; s/27.6,12.6/27.55,12.35/;s/41,27.5/38.75,27.5/;s/43.95,/41.7,/g;s/50.65,24.3/51.15,24.3/;s/31.1,27.15,0/45.4,25.7,90/;s/39.8,21.85/39.35,21.85/;s/44.65,21.95/43.65,21.95/;s/44.6,19.15/43.75,19.15/;s/29.1,4.2/29.1,4.2/" board.py
.venv/bin/python board.py; kicad-cli pcb drc live.kicad_pcb -o drc.txt; head -30 drc.txt`)
```

</details>

<details>
<summary>Output: exec (39 lines)</summary>

```
Script completed
Wall time 0.7 seconds
Output:

U2 COL R1 VDD 0.145 0.17 (35.425, 20.029999999999998, 37.075, 21.13) (34.32, 19.36, 35.279999999999994, 20.22)
R4 K R7 V5 0.0 0.17 (43.17, 22.330000000000002, 44.129999999999995, 23.19) (43.675, 21.9, 47.125, 23.6)
Found 41 violations
Found 52 unconnected items
Saved DRC Report to drc.txt
** Drc report for live.kicad_pcb **
** Created on 2026-12-29T03:32:16 **
** Report includes: Errors, Warnings **

** Found 41 DRC violations **
[solder_mask_bridge]: Front solder mask aperture bridges items with different nets
    Rule: board setup solder mask min width; error
    @(43.6500 mm, 7.2400 mm): Pad 2 [K] of R4 on F.Cu
    @(45.4000 mm, 7.2500 mm): Pad 1 [V5] of R7 on F.Cu
[copper_edge_clearance]: Board edge clearance violation (board setup constraints edge clearance 0.5000 mm; actual 0.4500 mm)
    Rule: board setup constraints edge; error
    @(55.0000 mm, 30.0000 mm): Segment on Edge.Cuts
    @(51.1500 mm, 3.7000 mm): Pad 2 [AN] of Q1 on F.Cu
[copper_edge_clearance]: Board edge clearance violation (board setup constraints edge clearance 0.5000 mm; actual 0.3000 mm)
    Rule: board setup constraints edge; error
    @(0.0000 mm, 30.0000 mm): Segment on Edge.Cuts
    @(2.1000 mm, 24.0000 mm): Pad 2 [N] of C1 on F.Cu
[clearance]: Clearance violation ( clearance 0.2000 mm; actual 0.1450 mm)
    Local override; error
    @(34.8000 mm, 10.2100 mm): Pad 1 [VDD] of R1 on F.Cu
    @(36.2500 mm, 9.4200 mm): Pad 4 [COL] of U2 on F.Cu
[shorting_items]: Items shorting two nets (nets V5 and K)
    Local override; error
    @(45.4000 mm, 7.2500 mm): Pad 1 [V5] of R7 on F.Cu
    @(43.6500 mm, 7.2400 mm): Pad 2 [K] of R4 on F.Cu
[lib_footprint_issues]: The current configuration does not include the footprint library 'Live5'
    Local override; warning
    @(37.2500 mm, 13.6500 mm): Footprint C6
[lib_footprint_issues]: The current configuration does not include the footprint library 'Live5'
    Local override; warning
```

</details>

### 64. agent

<details>
<summary>Call: exec await eval(load(''))(`sed -i 's/51.15,24.3/51,24.3/;s/4.45,3.6,2/4.4,3.25,2/;s/34.8,20.6/33.3,20....</summary>

`input`:

```
await eval(load(''))(`sed -i 's/51.15,24.3/51,24.3/;s/4.45,3.6,2/4.4,3.25,2/;s/34.8,20.6/33.3,20.6/;s/39.35,21.85/38.4,21.85/;s/43.65,21.95/42.58,21.95/;s/43.75,19.15/42.7,19.15/;s/45.4,25.7/45.48,25.6/' board.py
.venv/bin/python board.py; grep -E '^(U|R|Q|C1|C2)' ../output/netlist.csv`)
```

</details>

<details>
<summary>Output: exec (45 lines)</summary>

```
Script completed
Wall time 0.5 seconds
Output:

C1,1,RAW,10.95,6.0,top
C1,2,N,2.15,6.0,top
C2,1,RAW,24.95,6.0,top
C2,2,N,16.15,6.0,top
Q1,1,N,48.72,20.2,top
Q1,2,AN,51.0,26.3,top
Q1,3,G,53.28,20.2,top
R1,1,VDD,33.3,19.79,top
R1,2,COL,33.3,21.41,top
R2,1,SW,40.6,14.74,top
R2,2,FB,40.6,16.36,top
R3,1,LED,41.89,19.15,top
R3,2,V5,43.51,19.15,top
R4,1,LED,42.58,21.14,top
R4,2,K,42.58,22.76,top
R5,1,SENSE,40.89,26.35,top
R5,2,V5,42.51,26.35,top
R6,1,SENSE,40.89,28.45,top
R6,2,N,42.51,28.45,top
R7,1,V5,45.48,22.65,top
R7,2,AN,45.48,28.55,top
R8,1,Z,41.64,11.45,top
R8,2,G,43.26,11.45,top
R9,1,G,43.26,13.3,top
R9,2,N,41.64,13.3,top
RV1,1,N,3.85,20.2,top
RV1,2,AC,11.85,20.2,top
U1,1,SW,34.7,13.645,top
U1,2,SW,34.7,14.915,top
U1,3,FB,34.7,16.185,top
U1,4,VDD,34.7,17.455,top
U1,5,BUS,29.3,17.455,top
U1,6,NC,29.3,16.185,top
U1,8,BUS,29.3,13.645,top
U2,1,LED,41.5,20.58,top
U2,2,K,41.5,23.12,top
U2,3,FB,35.3,23.12,top
U2,4,COL,35.3,20.58,top
U3,1,K,37.8,26.4,top
U3,2,SENSE,39.7,26.4,top
U3,3,N,38.75,28.6,top
```

</details>

### 65. agent

<details>
<summary>Call: exec await eval(load(''))(`cat > traces &lt;&lt;'PY' tr('L','J1.1','F1.1',w=.85) tr('AC','F1.2',(13.95,24.4)...</summary>

`input`:

```
await eval(load(''))(`cat > traces <<'PY'
tr('L','J1.1','F1.1',w=.85)
tr('AC','F1.2',(13.95,24.4),(11.85,22.3),'RV1.2',(8.3,20.2),0,(6.9,20.2),(2.45,15.75),'F2.1',w=.65)
tr('LIM','F2.2','D1.2',w=.7)
tr('MID','D1.1','D2.2',w=.7)
tr('RAW','F3.1',(24.45,17.7),'D2.1',(24.45,7),'C2.1','C3.2',w=.65)
tr('RAW','C2.1',(22.45,6),0,(10.95,6),b=0,w=.65) # add return via
via('RAW',13.3,6)
tr('RAW','C1.1',(13.3,6),w=.65)
tr('DM','F3.2',(16,20.35),(18.65,23),'L1.1',w=.65)
tr('BUS','L1.2',(24.65,23),(26.95,20.7),'C5.1',(28.22,18.535),'U1.5',w=.65)
tr('BUS','U1.5',(27.6,17.455),'C4.2','U1.8',w=.48)
tr('N','C4.1','D3.2',(31.55,11.15),w=1)
via('N',31.55,11.15)
tr('SW','D3.1',(33,10.1),'L2.1',w=1)
tr('SW','D3.1',(34.7,11.8),'U1.1','U1.2','C6.1',w=.5)
tr('SW','U1.2',(36,14.915),(36.75,14.165),(38.425,14.165),'C7.1','R2.1',w=.34)
tr('LX','L2.2','L3.1',w=1.3)
tr('V5','L3.2',(48,3),'J3.1',w=.9)
tr('V5','L3.2',(48,9),(52.1,13.1),'C8.1',w=.8)
tr('VDD','U1.4','C6.2',w=.42)
tr('VDD','U1.4',(33.3,18.855),'R1.1',w=.32)
tr('FB','U1.3',(36.45,16.185),(36.625,16.36),'C7.2','R2.2',w=.2)
tr('FB','C7.2',(39,18.35),0,(39,21.25),(36.3,23.95),(34.2,23.95),0,'U2.3',w=.26)
tr('COL','R1.2',(34.05,21.41),'U2.4',w=.3)
tr('LED','R3.1','U2.1','R4.1',w=.3)
tr('K','R4.2','U2.2',(39.4,23.12),(37.8,24.72),'U3.1',w=.32)
tr('SENSE','U3.2','R5.1','R6.1',w=.3)
tr('N','R6.2',(42.51,29.25),(39.4,29.25),'U3.3',w=.32)
tr('V5','R5.2',(43.3,26.35),(43.3,24.83),'R7.1',(45.48,19.15),'R3.2',w=.4)
tr('AN','R7.2',(48.75,28.55),'Q1.2',w=1.15)
tr('Z','D4.2','R8.1',w=.32)
tr('G','R8.2','R9.1',(44.18,14.22),(44.18,17.9),(52,17.9),(53.28,19.18),'Q1.3',w=.32)
tr('N','J2.1','RV1.1',w=.75)
tr('N','C1.2',(2.15,8.4),0,(1.1,9.45),(1.1,21.5),'J2.1',w=.76)
tr('N','C2.2',(16.15,3.8),0,(16.15,2),(29.1,2),w=.85)
tr('N','C3.1',(29.1,1.25),0,(29.1,2),(31.55,4.45),(31.55,11.15),w=.75)
tr('N','C1.2',(2.15,1.25),(16.15,1.25),'C2.2',w=.65)
tr('N','C5.2',(31.18,18.45),0,(31.18,11.52),(31.55,11.15),w=.65)
tr('N','C8.2',(46.4,15.4),0,(35.8,15.4),(31.55,11.15),w=.84)
tr('N','R9.2',(41.64,12.35),0,(41.64,15.4),w=.3)
tr('N','Q1.1',(48.72,21.95),0,(48.72,17.72),(46.4,15.4),w=.8)
tr('N','R6.2',(42.51,27.3),0,(43.37,27.3),(48.72,21.95),w=.42)
tr('N','J4.1',(48,8),(46.4,9.6),(46.4,15.4),b=1,w=.8)
tr('V5','C8.1',(51.9,15.25),(50.65,16.5),0,(50.65,23.5),(47.85,26.3),(45.55,26.3),0,'R7.1',w=.72)
tr('V5','D4.1',(36.8,10.15),0,(36.8,3),'J3.1',w=.36)
silk(2,29.15,'L',.85);silk(2,24.35,'N')
silk(52.9,1,'+5V');silk(53,5.95,'0V')
PY
sed -i "s/(10.95,6),b=0/(13.3,6),b=0/;s/(1.1,9.45),(1.1,21.5)/(.95,9.6),(.95,21.35)/" traces
sed -i "/^# TRACES/a exec(open('traces').read())" board.py
.venv/bin/python board.py; kicad-cli pcb drc live.kicad_pcb --severity-error -o err; cat err`)
await eval(load('i'))("map")
```

</details>

<details>
<summary>Output: exec (46 lines)</summary>

```
Script completed
Wall time 1.2 seconds
Output:

R5 V5 via N 0.145 0.17 (42.08, 25.87, 42.94, 26.830000000000002) (42.184999999999995, 26.975, 42.835, 27.625)
R6 SENSE wire N 0.16 0.17 (40.46, 27.97, 41.32, 28.93) (39.24, 29.09, 42.669999999999995, 29.41)
R8 Z via N 0.095 0.17 (41.21, 10.969999999999999, 42.07, 11.93) (41.315, 12.025, 41.965, 12.674999999999999)
Found 3 violations
Found 1 unconnected items
Saved DRC Report to err
** Drc report for live.kicad_pcb **
** Created on 2026-12-29T03:33:03 **
** Report includes: Errors **

** Found 3 DRC violations **
[clearance]: Clearance violation ( clearance 0.2000 mm; actual 0.1600 mm)
    Local override; error
    @(42.5100 mm, 0.7500 mm): Track [N] on F.Cu, length 3.1100 mm
    @(40.8900 mm, 1.5500 mm): Pad 1 [SENSE] of R6 on F.Cu
[clearance]: Clearance violation ( clearance 0.2000 mm; actual 0.1450 mm)
    Local override; error
    @(42.5100 mm, 2.7000 mm): Via [N] on F.Cu - B.Cu
    @(42.5100 mm, 3.6500 mm): Pad 2 [V5] of R5 on F.Cu
[clearance]: Clearance violation ( clearance 0.2000 mm; actual 0.0950 mm)
    Local override; error
    @(41.6400 mm, 17.6500 mm): Via [N] on F.Cu - B.Cu
    @(41.6400 mm, 18.5500 mm): Pad 1 [Z] of R8 on F.Cu

** Found 1 unconnected pads **
[unconnected_items]: Missing connection between items
    Local override; error
    @(2.4500 mm, 14.2500 mm): Track [AC] on B.Cu, length 1.2500 mm
    @(2.4500 mm, 15.5000 mm): Pad 1 [AC] of F2 on F.Cu

** Found 0 Footprint errors **

** Ignored checks **
    - Footprint has no courtyard defined
    - Track endpoint not centered on via
    - Tuning profile track geometries
    - Footprint doesn't match symbol's footprint filters
    - Footprint component type doesn't match footprint pads

** End of Report **

[image: images/codex_5d809edfcf8f6fee.png]
```

</details>

### 66. agent

<details>
<summary>Call: exec await eval(load(''))(`sed -i "s/(2.45,15.75),'F2.1'/(5.5,18.8),(5.5,14.5),0,'F2.1'/;s/29.25/29.32...</summary>

`input`:

```
await eval(load(''))(`sed -i "s/(2.45,15.75),'F2.1'/(5.5,18.8),(5.5,14.5),0,'F2.1'/;s/29.25/29.32/g;s/(42.51,27.3)/(42.7,27.45)/;s/(41.64,12.35),0/(40.3,13.3),0/;s/(41.64,15.4)/(40.3,15.4)/;s/31.55,11.15),w=.84/31.55,11.15),w=1.75/" traces
.venv/bin/python board.py; kicad-cli pcb drc live.kicad_pcb -o err; grep '^\\[' err|cut -d: -f1 | sort|uniq -c; cat traces|head; ls -l live*; grep -i 'NC\\|not connect' ti.txt |grep 'pin\\|internally' |head; sed -n '45,74p' C131297.txt`)
```

</details>

<details>
<summary>Output: exec (60 lines)</summary>

```
Script completed
Wall time 1.2 seconds
Output:

Found 36 violations
Found 0 unconnected items
Saved DRC Report to err
     36 [lib_footprint_issues]
tr('L','J1.1','F1.1',w=.85)
tr('AC','F1.2',(13.95,24.4),(11.85,22.3),'RV1.2',(8.3,20.2),0,(6.9,20.2),(5.5,18.8),(5.5,14.5),0,'F2.1',w=.65)
tr('LIM','F2.2','D1.2',w=.7)
tr('MID','D1.1','D2.2',w=.7)
tr('RAW','F3.1',(24.45,17.7),'D2.1',(24.45,7),'C2.1','C3.2',w=.65)
tr('RAW','C2.1',(22.45,6),0,(13.3,6),b=0,w=.65) # add return via
via('RAW',13.3,6)
tr('RAW','C1.1',(13.3,6),w=.65)
tr('DM','F3.2',(16,20.35),(18.65,23),'L1.1',w=.65)
tr('BUS','L1.2',(24.65,23),(26.95,20.7),'C5.1',(28.22,18.535),'U1.5',w=.65)
-rw-r--r-- 1 root root 72603 Dec 29 03:33 live.kicad_pcb
-rw-r--r-- 1 root root  2291 Dec 29 03:32 live.kicad_prl
NC                      6              N/C        Not internally connected
VFB_TH                FB pin reference threshold                                                   0.94          1.02           1.1       V
The device includes a high-voltage current source connected between the HVIN pin and the internal supply for
minimum voltage across HVIN and GND pins, to ensure enough current to charge the capacitance on VDD pin,
voltage (referenced to GND) and the negative input connected to FB pin. When the feedback voltage at the FB
pin is below the reference voltage VFB_TH logic high is generated at the comparator output. This logic high
voltage at the FB pin is above the reference voltage, it indicates that the output voltage of the converter is above
UCC28880 operates under on/off control. When the FB pin voltage is below internal reference 1 V, the converter
is switching and sending power to the load. When the FB pin voltage is above internal reference 1 V, the
A minimal value needs to be imposed on the inductance value to avoid nuisance tripping of the protection feature
 V(RMS)      Voltage rms                                                                               850           V
                                                                  Tl = 85°C    δ =0.5     DO-41
    IF(AV)   Average forward current                              Tl = 115°C      δ =0.5 SMA            1            A
                                                                  Tl = 125°C      δ =0.5 SMB
                                                                                          DO-41         20
    IFSM     Forward surge current     t = 8.3 ms                                         SMA                        A
                                                                                                        18
                                                                                          SMB
      Tstg   Storage temperature range                                                             - 50 + 175        °C
       Tj    Maximum operating junction temperature                                                    + 175         °C

Table 2.        Thermal parameters
 Symbol                                         Parameter                                              Value        Unit

                                                                      L = 10 mm      DO-41              45
 Rth (j-l)   Junction to lead                                                        SMA                30
                                                                                                                    °C/W
                                                                                     SMB                25
 Rth (j-a)   Junction to ambient                                      L = 10 mm      DO-41             110

Table 3.        Static electrical characteristics
 Symbol                    Parameter                     Tests conditions               Min.    Typ.     Max.       Unit

                                                                     Tj = 25 °C                              5
      IR     Reverse leakage current                VR = 1200 V                                                     µA
                                                                     Tj = 125 °C                            50
                                                                     Tj = 25 °C                             1.9
      VF     Forward voltage drop                   IF = 1 A         Tj = 125 °C                1.17     1.65        V
                                                                     Tj = 150 °C                1.10     1.55

```

</details>

### 67. agent

<details>
<summary>Call: exec await eval(load(''))(`cat ../output/bom.csv; head -55 live.kicad_pcb; kicad-cli pcb export drill ...</summary>

`input`:

```
await eval(load(''))(`cat ../output/bom.csv; head -55 live.kicad_pcb; kicad-cli pcb export drill --help|head -40; kicad-cli pcb export pdf --help |head -40; grep -in 'B,Q\\|TL431BQ\\|2483' C190245.txt|head -20; grep 'SMNR8040 -102' -B32 C467163.txt|head -7; .venv/bin/python -c "import pcbnew as k;print([x for x in dir(k) if 'Footprint' in x or 'PCB_IO' in x])"`)
```

</details>

<details>
<summary>Output: exec (182 lines)</summary>

```
Script completed
Wall time 0.4 seconds
Output:

ref,value,mpn,lcsc,footprint,hand_formed
F1,100R fusible 1W,RXF-1WS-100R-J-0309,C46656396,MELF-0309,no
RV1,275VAC,SMDMOV3225K431KL,C50396504,MOV3225,no
F2,22R fusible 1W,RXF-1WS-22R-J-0309,C46656393,MELF-0309,no
D1,1200V 1A,STTH112A,C131297,SMA,no
D2,1200V 1A,STTH112A,C131297,SMA,no
C1,4u7 450V,JVL450V4R7M10X10,C53446705,V10x10.5,no
C2,4u7 450V,JVL450V4R7M10X10,C53446705,V10x10.5,no
F3,22R fusible 1W,RXF-1WS-22R-J-0309,C46656393,MELF-0309,no
L1,1mH,SMNR8040-102MT,C467163,SMNR8040,no
C3,100n 630V,FM32X104K631EGG,C692295,1210,no
C4,100n 630V,FM32X104K631EGG,C692295,1210,no
C5,100n 630V,FM32X104K631EGG,C692295,1210,no
U1,700V buck,UCC28880DR,C181486,SOIC7,no
D3,600V 1A 35ns,ES1J,C412438,SMA,no
L2,1mH,SMNR8040-102MT,C467163,SMNR8040,no
L3,1mH,SMNR8040-102MT,C467163,SMNR8040,no
C8,470u 10V,HV1A477M0607PZ,C5246516,V6.3x7.7,no
U2,CTR C,LTV-357T-C,C119091,SOP4,no
C6,100n 50V,CC0603KRX7R9BB104,C14663,0603,no
C7,1n 50V,CL10C102JB8NNNC,C163508,0603,no
R1,47k 1%,0603WAF4702T5E,C25819,0603,no
R2,33k 1%,0603WAF3302T5E,C4216,0603,no
R3,330 1%,0603WAF3300T5E,C23138,0603,no
R4,680 1%,0603WAF6800T5E,C23228,0603,no
U3,2.495V,TL431BQDBZR,C190245,SOT23,no
R5,2k2 1%,0603WAF2201T5E,C4190,0603,no
R6,2k2 1%,0603WAF2201T5E,C4190,0603,no
Q1,SCR,X0402M-TO-252,C50229447,TO252,no
R7,1R 2W,RMH25FE1R00,C2941595,2512,no
D4,6V2,BZT52C6V2,C173405,SOD-123,no
R8,100 1%,0603WAF1000T5E,C22775,0603,no
R9,1k 1%,0603WAF1001T5E,C21190,0603,no
(kicad_pcb
	(version 20260206)
	(generator "pcbnew")
	(generator_version "10.0")
	(general
		(thickness 1.6)
		(legacy_teardrops no)
	)
	(paper "A4")
	(layers
		(0 "F.Cu" signal)
		(2 "B.Cu" signal)
		(9 "F.Adhes" user "F.Adhesive")
		(11 "B.Adhes" user "B.Adhesive")
		(13 "F.Paste" user)
		(15 "B.Paste" user)
		(5 "F.SilkS" user "F.Silkscreen")
		(7 "B.SilkS" user "B.Silkscreen")
		(1 "F.Mask" user)
		(3 "B.Mask" user)
		(17 "Dwgs.User" user "User.Drawings")
		(19 "Cmts.User" user "User.Comments")
		(21 "Eco1.User" user "User.Eco1")
		(23 "Eco2.User" user "User.Eco2")
		(25 "Edge.Cuts" user)
		(27 "Margin" user)
		(31 "F.CrtYd" user "F.Courtyard")
		(29 "B.CrtYd" user "B.Courtyard")
		(35 "F.Fab" user)
		(33 "B.Fab" user)
		(39 "User.1" user)
		(41 "User.2" user)
		(43 "User.3" user)
		(45 "User.4" user)
	)
	(setup
		(pad_to_mask_clearance 0.04)
		(allow_soldermask_bridges_in_footprints no)
		(tenting
			(front yes)
			(back yes)
		)
		(covering
			(front no)
			(back no)
		)
		(plugging
			(front no)
			(back no)
		)
		(capping no)
		(filling no)
		(aux_axis_origin 0 30)
		(pcbplotparams
			(layerselection 0x00000000_00000000_55555555_5755f5ff)
Usage: export drill [--help] [--output OUTPUT_DIR] [--format FORMAT] [--drill-origin DRILL_ORIGIN] [--excellon-zeros-format ZEROS_FORMAT] [--excellon-oval-format OVAL_FORMAT] [--excellon-units UNITS] [--excellon-mirror-y] [--excellon-min-header] [--excellon-separate-th] [--generate-map] [--generate-report] [--report-path REPORT_FILE] [--generate-tenting] [--map-format MAP_FORMAT] [--gerber-precision VAR] INPUT_FILE

Generate Drill Files

Positional arguments:
  INPUT_FILE               Input file 

Optional arguments:
  -h, --help               Shows help message and exits 
  -o, --output             Output directory [nargs=0..1] [default: ""]
  --format                 Valid options excellon, gerber. [nargs=0..1] [default: "excellon"]
  --drill-origin           Valid options are: absolute, plot [nargs=0..1] [default: "absolute"]
  --excellon-zeros-format  Valid options are: decimal, suppressleading, suppresstrailing, keep. [nargs=0..1] [default: "decimal"]
  --excellon-oval-format   Valid options are: route, alternate. [nargs=0..1] [default: "alternate"]
  -u, --excellon-units     Output units, valid options: in, mm [nargs=0..1] [default: "mm"]
  --excellon-mirror-y      Mirror Y axis 
  --excellon-min-header    Minimal header 
  --excellon-separate-th   Generate independent files for NPTH and PTH holes 
  --generate-map           Generate map / summary of drill hits 
  --generate-report        Generate report of drill hits 
  --report-path            Report output file path [nargs=0..1] [default: ""]
  --generate-tenting       Generate a file specifically for tenting 
  --map-format             Valid options: pdf, gerberx2, ps, dxf, svg [nargs=0..1] [default: "pdf"]
  --gerber-precision       Precision of Gerber coordinates (5 or 6) [nargs=0..1] [default: 6]
Usage: export pdf [--help] [--output OUTPUT_DIR] [--layers LAYER_LIST] [--common-layers COMMON_LAYER_LIST] [--drawing-sheet SHEET_PATH] [--define-var KEY=VALUE]... [--mirror] [--exclude-refdes] [--exclude-value] [--include-border-title] [--subtract-soldermask] [--sketch-pads-on-fab-layers] [--hide-DNP-footprints-on-fab-layers] [--sketch-DNP-footprints-on-fab-layers] [--crossout-DNP-footprints-on-fab-layers] [--negative] [--black-and-white] [--theme THEME_NAME] [--drill-shape-opt VAR] [--mode-single] [--mode-separate] [--mode-multipage] [--scale SCALE] [--bg-color COLOR] [--check-zones] [--no-property-popups] [--variant VAR]... INPUT_FILE

Generate PDF from a list of layers

Positional arguments:
  INPUT_FILE                                       Input file 

Optional arguments:
  -h, --help                                       Shows help message and exits 
  -o, --output                                     Output directory [nargs=0..1] [default: ""]
  -l, --layers                                     Comma separated list of untranslated layer names to include such as F.Cu,B.Cu [nargs=0..1] [default: ""]
  --cl, --common-layers                            Layers to include on each plot, comma separated list of untranslated layer names to include such as F.Cu,B.Cu [nargs=0..1] [default: ""]
  --drawing-sheet                                  Path to drawing sheet, this overrides any existing project defined sheet when used [nargs=0..1] [default: ""]
  -D, --define-var                                 Overrides or adds project variables, can be used multiple times to declare multiple variables.
                                                   Use in the format of '--define-var key=value' or '-D key=value' [nargs=0..1] [default: {}] [may be repeated]
  -m, --mirror                                     Mirror the board (useful for trying to show bottom layers) 
  --erd, --exclude-refdes                          Exclude the reference designator text 
  --ev, --exclude-value                            Exclude the value text 
  --ibt, --include-border-title                    Include the border and title block 
  --subtract-soldermask                            Subtract soldermask from silkscreen 
  --sp, --sketch-pads-on-fab-layers                Draw pad outlines and their numbers on front and back fab layers 
  --hdnp, --hide-DNP-footprints-on-fab-layers      Don't plot text & graphics of DNP footprints on fab layers 
  --sdnp, --sketch-DNP-footprints-on-fab-layers    Plot graphics of DNP footprints in sketch mode on fab layers 
  --cdnp, --crossout-DNP-footprints-on-fab-layers  Plot an 'X' over the courtyard of DNP footprints on fab layers, and strikeout their reference designators 
  -n, --negative                                   Plot as negative (useful for directly etching from the export) 
  --black-and-white                                Black and white only 
  -t, --theme                                      Color theme to use (will default to PCB Editor settings) [nargs=0..1] [default: ""]
  --drill-shape-opt                                Set pad/via drill shape option (0 = no shape, 1 = small shape, 2 = actual shape) [nargs=0..1] [default: 2]
  --mode-single                                    Generates a single file with the output arg path acting as the complete directory and filename path. COMMON_LAYER_LIST does not function in this mode. Instead LAYER_LIST controls all layers plotted. 
  --mode-separate                                  Plot the layers to individual PDF files 
  --mode-multipage                                 Plot the layers to a single PDF file with multiple pages 
  --scale                                          Scale for the PCB, not for the border and title. Use 0 for autoscale [nargs=0..1] [default: 1]
  --bg-color                                       Background color, can be in hex #rrggbb, #rrggbbaa; or css rgb(r,g,b), rgba(r,g,b,a) format [nargs=0..1] [default: ""]
  --check-zones                                    Check and refill zones if required 
  --no-property-popups                             Suppress footprint property popups 
  --variant                                        The variant name(s) to output, can be used multiple times to specify multiple variants.
                                                   When specifying multiple variants, use ${VARIANT} in the output path to generate separate files for each variant.
                                                   When no --variant argument is provided, the default variant is output. [nargs=0..1] [default: {}] [may be repeated]
79:  6.13 Electrical Characteristics, TL431BQ, TL432BQ......14                                 10.7 Glossary..................................................................33
506: Vref          Reference Voltage         See Figure 7-1      VKA = Vref, IKA = 10mA                              2483 2495 2507            mV
546: Vref          Reference Voltage         See Figure 7-1      VKA = Vref, IKA = 10mA                              2483 2495 2507          mV
581:6.13 Electrical Characteristics, TL431BQ, TL432BQ
584: Vref          Reference Voltage         See Figure 7-1      VKA = Vref, IKA = 10mA                              2483 2495 2507            mV
2107:      TL431BQD           Active     Production       SOIC (D) | 8          75 | TUBE             Yes        NIPDAU        Level-1-260C-UNLIM     -40 to 125         T431BQ
2108:     TL431BQD.A          Active     Production       SOIC (D) | 8          75 | TUBE             Yes        NIPDAU        Level-1-260C-UNLIM     -40 to 125         T431BQ
2109:    TL431BQDBVR          Active     Production     SOT-23 (DBV) | 5    3000 | LARGE T&R          Yes      NIPDAU | SN     Level-1-260C-UNLIM     -40 to 125       (T3HJ, T3HU)
2110:  TL431BQDBVR.A          Active     Production     SOT-23 (DBV) | 5    3000 | LARGE T&R          Yes          SN          Level-1-260C-UNLIM     -40 to 125       (T3HJ, T3HU)
2111:    TL431BQDBVT          Active     Production     SOT-23 (DBV) | 5     250 | SMALL T&R          Yes      NIPDAU | SN     Level-1-260C-UNLIM     -40 to 125       (T3HJ, T3HU)
2112:   TL431BQDBVT.A         Active     Production     SOT-23 (DBV) | 5     250 | SMALL T&R          Yes          SN          Level-1-260C-UNLIM     -40 to 125       (T3HJ, T3HU)
2113:    TL431BQDBZR          Active     Production     SOT-23 (DBZ) | 3    3000 | LARGE T&R          Yes      NIPDAU | SN     Level-1-260C-UNLIM     -40 to 125    (T3H3, T3HG, T3HS,
2115:   TL431BQDBZR.A         Active     Production     SOT-23 (DBZ) | 3    3000 | LARGE T&R          Yes        NIPDAU        Level-1-260C-UNLIM     -40 to 125    (T3H3, T3HG, T3HS,
2131:  TL431BQDBZRG4         Active    Production     SOT-23 (DBZ) | 3    3000 | LARGE T&R          Yes      NIPDAU | NIPDAUAG Level-1-260C-UNLIM      -40 to 125          T3HS
2132: TL431BQDBZRG4.A        Active    Production     SOT-23 (DBZ) | 3    3000 | LARGE T&R          Yes           NIPDAU        Level-1-260C-UNLIM     -40 to 125          T3HS
2133:    TL431BQDBZT         Active    Production     SOT-23 (DBZ) | 3     250 | SMALL T&R          Yes         NIPDAU | SN     Level-1-260C-UNLIM     -40 to 125    (T3HG, T3HS, T3HU)
2135:   TL431BQDBZT.A        Active    Production     SOT-23 (DBZ) | 3     250 | SMALL T&R          Yes           NIPDAU        Level-1-260C-UNLIM     -40 to 125    (T3HG, T3HS, T3HU)
2137:  TL431BQDBZTG4         Active    Production     SOT-23 (DBZ) | 3     250 | SMALL T&R          Yes      NIPDAU | NIPDAUAG Level-1-260C-UNLIM      -40 to 125          T3HS
2138: TL431BQDBZTG4.A        Active    Production     SOT-23 (DBZ) | 3     250 | SMALL T&R          Yes           NIPDAU        Level-1-260C-UNLIM     -40 to 125          T3HS
2139:   TL431BQDCKR          Active    Production     SC70 (DCK) | 6      3000 | LARGE T&R          Yes         NIPDAU | SN     Level-1-260C-UNLIM     -40 to 125           T8U
● SMNR8040 Series Electrical Characteristics (Electrical specifications at 25℃)
                           Inductance                                            Saturation        Temperature
                                                         DCR (Ω)
                          100KHz 1.0V                                             Current          Rise Current
       Part No
                         L(μH)       Tol                                            (A)                (A)
                                               Typical              Max
['ExportFootprintsToLibrary', 'FootprintDelete', 'FootprintEnumerate', 'FootprintIsWritable', 'FootprintLibCreate', 'FootprintLibDelete', 'FootprintLoad', 'FootprintSave', 'FootprintWizardParameter', 'FootprintWizardPlugin', 'GetFootprintLibraries', 'GetFootprints', 'PCB_IO', 'PCB_IO_KICAD_SEXPR', 'PCB_IO_MGR']
```

</details>

### 68. agent

<details>
<summary>Call: exec await eval(load(''))(`sed -n '582,606p' C190245.txt; sed -n '1050,1067p' ti.txt; grep -in 'voltag...</summary>

`input`:

```
await eval(load(''))(`sed -n '582,606p' C190245.txt; sed -n '1050,1067p' ti.txt; grep -in 'voltage\\|supply' C467163.txt|head; grep -nE '^-|^ *[0-9]+.*V' C53446705.txt|head; .venv/bin/python -c "import pcbnew as k;print(k.FootprintSave.__doc__);print(k.ExportFootprintsToLibrary.__doc__)"`)
```

</details>

<details>
<summary>Output: exec (60 lines)</summary>

```
Script completed
Wall time 0.1 seconds
Output:

over recommended operating conditions, TA = 25°C (unless otherwise noted)
               PARAMETER                  TEST CIRCUIT                      TEST CONDITIONS                       MIN TYP MAX             UNIT
 Vref          Reference Voltage         See Figure 7-1      VKA = Vref, IKA = 10mA                              2483 2495 2507            mV
               Deviation of reference
 VI(dev)       input voltage over full   See Figure 7-1      VKA = Vref, IKA = 10mA                                        14     34       mV
               temperature range (1)
               Ratio of change in                                                      ΔVKA = 10V- Vref                  –1.4 –2.7        mV/V
 ΔVref /       reference voltage to
                                         See Figure 7-2      IKA = 10mA
 ΔVKA          the change in cathode                                                   ΔVKA = 36V- 10V                     –1     –2      mV/V
               voltage
 Iref          Reference Input Current See Figure 7-2        IKA = 10mA, R1 = 10kΩ, R2 = ∞                                   2      4      µA
               Deviation of reference
 II(dev)       input current over full   See Figure 7-2      IKA = 10mA, R1 = 10kΩ, R2 = ∞                                 0.8    2.5      µA
               temperature range (1)
               Minimum cathode
 Imin                                    See Figure 7-1      VKA = Vref                                                    0.4    0.7      mA
               current for regulation
 Ioff          Off-state cathode current See Figure 7-3      VKA = 36V, Vref = 0                                           0.1    0.5      µA
                                                             VKA = Vref, f ≤ 1kHz,
 |ZKA|         Dynamic Impedance (2)     See Figure 7-1                                                                    0.2    0.5       Ω
                                                             IKA = 1mA to 100mA

(1)        The deviation parameters VI(dev) and II(dev) are defined as the differences between the maximum and minimum values obtained over
           the rated temperature range. For more details on VI(dev) and how it relates to the average temperature coefficient, see Temperature
    – Print PDF reports for the design, and share your design with colleagues.
5. Get more information about WEBENCH tools at www.ti.com/webench.

8.2.1.2.2 Input Stage (RF, D2, D3, C1, C2, L2)
•   Resistor RF is a flame-proof fusible resistor. RF limits the inrush current, and also provide protection in case
    any component failure causes a short circuit. Value for its resistance is generally selected between 4.7 Ω to
    15 Ω.
•   A half-wave rectifier is chosen and implemented by diode D2 (1N4937). It is a general purpose 1-A, 600-V
    rated diode. It has a fast reverse recovery time (200 ns) for improved differential-mode-conducted EMI noise
    performance. Diode D3 (1N4007) is a general purpose 1-A, 1-kV rated diode with standard reverse recovery
    time (>500 ns), and is added for improved common-mode-conducted EMI noise performance. D3 can be
    removed and replaced by a short if not needed.
•   EMI filtering is implemented by using a single differential-stage filter (C1-L2-C2).
Capacitors C1 and C2 in the EMI filter also acts as storage capacitors for the high-voltage input DC voltage
(VIN). The required input capacitor size can be calculated according Equation 2.
                   2 u PIN  -° 1        1            § VBULK(min) · ½°
                           u®               u arccos ¨              ¸¾
                 fLINE(min) ° RCT 2 u S              ¨ 2 u VIN(min) ¸ °
826:voltage resistance test 1.During the test no breakdown
31:                                                                                               0.02CV+10μA
136:                  5.6                6.3X10.5              110             0.15    JVL160V5R6M6X10
137:                  6.8                6.3X10.5              125             0.15    JVL160V6R8M6X10
138:                  8.2                 8X10.5               125             0.15    JVL160V8R2M8X10
139:     160          10                  8X10.5               140             0.15    JVL160V10M8X10
140:                  12                  8X10.5               150             0.15    JVL160V12M8X10
141:                  15                  8X10.5               160             0.15    JVL160V15M8X10
143:                  22                 10X10.5               250             0.15    JVL160V22M10X10
144:                  4.7                6.3X10.5              125             0.15    JVL200V4R7M6X10
145:                  5.6                6.3X10.5              125             0.15    JVL200V5R6M6X10
None
ExportFootprintsToLibrary(bool aStoreInNewLib, wxString aLibName=wxEmptyString, wxString aLibPath=None) -> bool
```

</details>

### 69. agent

<details>
<summary>Call: exec await eval(load(''))(`sed -n '816,838p' C467163.txt; grep -n '630\\|1210' C692295.txt |grep '1210...</summary>

`input`:

```
await eval(load(''))(`sed -n '816,838p' C467163.txt; grep -n '630\\|1210' C692295.txt |grep '1210'|head -6; grep -i 'line\\|2000' C46656396.txt|tail -8; grep -A5 '10.0' C53446704.txt|head -10; ls -a |head; which zip`)
```

</details>

<details>
<summary>Output: exec (56 lines)</summary>

```
Script completed
Wall time 0.0 seconds
Output:

IEC 68-2-45:1993
耐溶剂性试验


Overload test           1.During the test no smoke, no peculiar,
Reference documents: smell, no fire
JIS C5311-6.13       2.The characteristic is normal after test     Apply twice as rated current for 5 minutes.
过负荷试验


voltage resistance test 1.During the test no breakdown
Reference documents: 2.The characteristic is normal after test
                                                                   1. For parts with two coils
MIL-STD-202G Method
                                                                   2. DC1000V, Current: 1mA, Time: 1Min.
301
                                                                   3. Refer to catalogue of specific products
绝缘耐压测试



SHENZHEN SHUNXIANGNUO ELECTRONICS CO., LTD.                                  http:// www.sxndz.com                   24

Magnetic Resin Shielded SMD Power Inductors
103:  15         0402 (1005)          32        1210 (3225)           52        2211 (5728)
163:   1210(3225)            3.20±0.30            2.50±0.30             Reference        0.75±0.35
176:                                 0402, 0603, 0805, 1206, 1210,                  0402, 0603, 0805, 1206, 1210,            0805, 1206,
178:                                 1808, 1812, 1825, 2220, 2225                   1808, 1812, 1825, 2220, 2225             1210, 1812
290:   Dimension                   1210                               1808                               1812
486:      Dimension                     1210                    1808                    1812
      2、Choice of resistance value R in accordance with the use of lines,derived from converted into
     Dissipation Factor       (Max.)                      对于超过 1000μF 的产品，每增加 1000μF，其值便随之增加 0.02
                                               For products exceeding 1000μF, the value increases by 0.02 per additional 1000μF

         温度特性                 阻抗率
                                                Z(-25℃)/Z(+20℃)           2       2            2              3         3        3
       Temperature         Impedance
      Characteristics      Ratio(Max.)          Z(-40℃)/Z(+20℃)           6       6            6            10          10       -
--
                                       在 105℃条件下不施加额定电压 1000 小时后，电容器应满足与上表耐久性相同标准
         高温储存
.
..
.venv
C112479.pdf
C112479.txt
C119091.pdf
C119091.txt
C131297.pdf
C131297.txt
C173405.pdf
/usr/bin/zip
```

</details>

### 70. agent

<details>
<summary>Call: exec await eval(load(''))(`sed -i 's/a\\[:100\\]/a[:3]/' q.py; .venv/bin/python q.py '2.2nF%20C0G%2006...</summary>

`input`:

```
await eval(load(''))(`sed -i 's/a\\[:100\\]/a[:3]/' q.py; .venv/bin/python q.py '2.2nF%20C0G%200603' 0603WAF1502 0603WAF2202; grep -A8 '1210(3225)' C692295.txt|head -9; grep -A7 '1210(3225)' C692295.txt|tail -8; grep -i 'word' C119091.txt|head; cat ../output/cpl.csv`)
```

</details>

<details>
<summary>Output: exec (65 lines)</summary>

```
Script completed
Wall time 0.7 seconds
Output:

0603WAF1502
1
C22809 0603WAF1502T5E 2764123 0.0029 -55℃~+155℃ 100mW 15kΩ 75V Thick Film Resistor ±1% ±100ppm/℃ 0603 Chip Resistor - Surface Mount 
0603WAF2202
1
C31850 0603WAF2202T5E 2679362 0.0042 -55℃~+155℃ 100mW 22kΩ 75V Thick Film Resistor ±1% ±100ppm/℃ 0603 Chip Resistor - Surface Mount 
2.2nF%20C0G%200603
50
C16194597 CL10C101JB8NFNC 111756 0.0107 0.75pF、1.5pF、1.5pF、1.8pF、2pF、2.7pF、5pF、5.1pF、7pF、7pF、25pF、33pF、33pF、39pF、51pF、100pF、150pF、160pF
C77033 GRM1885C1H222JA01D 75711 0.0204 2.2nF 50V C0G ±5% 0603 Multilayer Ceramic Capacitors MLCC - SMD/SMT ROHS
C2991172 0603CG222J500NT 37370 0.0142 2.2nF 50V C0G ±5% 0603 Multilayer Ceramic Capacitors MLCC - SMD/SMT ROHS
   1210(3225)            3.20±0.30            2.50±0.30             Reference        0.75±0.35
                                                                                                       MB                MB
   1808(4520)            4.50±0.40            2.00±0.25              Table 8         0.75±0.35
   1812(4532)            4.50±0.40            3.20±0.30                              0.75±0.35
   1825(4563)            4.50±0.40            6.30±0.40                              0.75±0.35
   2220(5750)            5.70±0.40            5.00±0.40                              0.85±0.35
   2225(5763)            5.70±0.40            6.30±0.40                              0.85±0.35         Fig. 5.1 The outline of MLCC
“#”For 1206 size P thickness products.

 1210(3225)
                     1.60±0.20          -                   -         2k                    -
                     2.00±0.20          -                   -         1k                   6k
                     2.50±0.30          -                   -         1k                   6k
                     1.25±0.10          -                   -         2k                  10k
 1808(4520)          1.60±0.20          -                   -         2k                   8k
                     2.00±0.20          -                   -         1k                   6k
                     1.25±0.10          -                   -         1k                   5k
Designator,Mid_X,Mid_Y,Layer,Rotation
F1,10,27.4,Top,0
RV1,7.85,20.2,Top,0
F2,6.4,14.5,Top,0
D1,15.5,14.5,Top,180
D2,22.4,14.5,Top,180
C1,6.55,6,Top,180
C2,20.55,6,Top,180
F3,19.95,18.75,Top,180
L1,21.65,25.45,Top,0
C3,29.1,4.2,Top,90
C4,27.55,12.35,Top,90
C5,29.7,20.7,Top,0
U1,32,15.55,Top,180
D3,32,11.15,Top,180
L2,36,4.9,Top,0
L3,45,4.9,Top,0
C8,49.25,13.55,Top,180
U2,38.4,21.85,Top,180
C6,37.25,16.35,Top,90
C7,39,15.55,Top,90
R1,33.3,20.6,Top,90
R2,40.6,15.55,Top,90
R3,42.7,19.15,Top,0
R4,42.58,21.95,Top,90
U3,38.75,27.5,Top,0
R5,41.7,26.35,Top,0
R6,41.7,28.45,Top,0
Q1,51,24.3,Top,0
R7,45.48,25.6,Top,90
D4,38.5,11.45,Top,0
R8,42.45,11.45,Top,0
R9,42.45,13.3,Top,180
```

</details>

### 71. agent

<details>
<summary>Call: exec await eval(load(''))(`grep -A9 'Voltage.*\\|Fusing time' C46656396.txt|head -20; sed -n '170,184p...</summary>

`input`:

```
await eval(load(''))(`grep -A9 'Voltage.*\\|Fusing time' C46656396.txt|head -20; sed -n '170,184p' C53446705.txt; grep '±' C5246516.txt |head -3; sed -n '472,512p' C692295.txt|head -8; ls /app/output`)
```

</details>

<details>
<summary>Output: exec (55 lines)</summary>

```
Script completed
Wall time 0.0 seconds
Output:

  规格 Type          W（70℃）                             InsulationVoltage    Voltage
                                  ±5%、±10%            （ DC /AC Peak          V
                                                      Value）V

                    0.25W
     0207           0.5W-S         0.22～200                 250              200
                     1W-X



--
                                                               熔断时间 Fusing time（S）
                              (倍 times)

          0.25W                R＜1Ω：6         R≥1Ω：7                       ≤60

        0.5～2W                 R＜1Ω：6         R≥1Ω：7                       ≤60

      注：熔断时间可根据用户要求制做 Note: Fusing characteristic can be made according
      to customer’s requirements.；要求雷击产品不做熔断考核 It is required that the
                  5.6                 8X10.5               140             0.20    JVL350V5R6M8X10
                  6.8                 8X10.5               230             0.20    JVL350V6R8M8X10

                  8.2                 8X10.5               240             0.20    JVL350V8R2M8X10
                  10                  8X10.5               250             0.20    JVL350V10M8X10
     400           1                 6.3X10.5              80              0.20     JVL400V1M6X10



                                                  - 3 -

贴片铝电解电容器                      ALUMINUM ELECTROLYTIC CAPACITORS




Capacitance Tolerance（容量公差）                                                  ±20%（120Hz，+20°C）
                                                                                  Within ±20% of the value before test
                                                                                          测试前的值的±20%以内
    560000         564                                                                    P
    680000         684                                                                    P
    820000         824                                                                    P




Specification No. : FM-000-001-13                                                                                     ~6~
bodies.csv
bom.csv
cpl.csv
netlist.csv
```

</details>

### 72. agent

The layout is routed. KiCad reports no unconnected pads or electrical DRC errors. I’m checking the exported pad coordinates, terminal and can clearances, and surge behavior separately, since a standard PCB check doesn’t cover those three-dimensional and electrical limits.

<details>
<summary>Call: exec await eval(load(''))(`ngspice --version|head; .venv/bin/python - &lt;&lt;'PY' import pcbnew as k print(...</summary>

`input`:

```
await eval(load(''))(`ngspice --version|head; .venv/bin/python - <<'PY'
import pcbnew as k
print(k.FootprintSave,k.PCB_IO_KICAD_SEXPR.FootprintSave.__doc__)
PY
grep -i 'Isat\\|温升\\|Saturation current' C467163.txt |head -8; grep -iE '35|110' C119091.txt|head -9; grep -n 'C1\\|L1' C53446705.txt|head; grep -n 'Heat\\|温度' C53446705.txt|head`)
```

</details>

<details>
<summary>Output: exec (47 lines)</summary>

```
Script completed
Wall time 0.2 seconds
Output:

******
** ngspice-42 : Circuit level simulation program
** Compiled with KLU Direct Linear Solver
** The U. C. Berkeley CAD Group
** Copyright 1985-1994, Regents of the University of California.
** Copyright 2001-2023, The ngspice team.
** Please get your ngspice manual from https://ngspice.sourceforge.io/docs.html
** Please file your bug-reports at http://ngspice.sourceforge.net/bugrep.html
** Creation Date: Sun Mar 31 20:15:14 UTC 2024
******
<function FootprintSave at 0x73dd55fa9800> FootprintSave(PCB_IO_KICAD_SEXPR self, wxString aLibraryPath, FOOTPRINT aFootprint, str_utf8_Map aProperties=None)
（包括线圈自身温升）                                                (Including coils self-temperature rise)
● 电流:HP4284+42841A                                      ● Isat & Irms: HP4284+42841A
● Saturation current VS temperature rise current curve
● Saturation current VS temperature rise current curve
● Saturation current VS temperature rise current curve
● Saturation current VS temperature rise current curve
● Saturation current VS temperature rise current curve
 ● Saturation current VS temperature rise current curve
         ( VCEO = 35V )
         2.0mm profile : LTV-357T series
Part No. : LTV-357T Series (Rev.-, August 5, 2013)                                 Page :   1 of 12
          LTV-357T:
Part No. : LTV-357T Series (Rev.-, August 5, 2013)          Page :   2 of 12
Part No. : LTV-357T Series (Rev.-, August 5, 2013)                            Page :    3 of 12
                       Collector - Emitter Voltage              VCEO               35             V
          Operating Temperature                                 Topr        -55 ~ +110            C
Part No. : LTV-357T Series (Rev.-, August 5, 2013)                                       Page :        4 of 12
136:                  5.6                6.3X10.5              110             0.15    JVL160V5R6M6X10
137:                  6.8                6.3X10.5              125             0.15    JVL160V6R8M6X10
138:                  8.2                 8X10.5               125             0.15    JVL160V8R2M8X10
139:     160          10                  8X10.5               140             0.15    JVL160V10M8X10
140:                  12                  8X10.5               150             0.15    JVL160V12M8X10
141:                  15                  8X10.5               160             0.15    JVL160V15M8X10
143:                  22                 10X10.5               250             0.15    JVL160V22M10X10
17:使用温度范围 Operating
42:         温度特性                 阻抗率
231:1. 当使用回流焊，在玻璃环氧树脂基板上进行焊接的时候，产品顶部及端子部分温度，时间的推荐范围如下表所示。
236:3. 如需要第 2 次焊接，请在第 1 次回流之后，必须确保电容器的温度已经完全冷却到室温(5~35℃)后方可进行第 2 次回流。
244:                                                                   1. 温度上升平均每秒钟最多 5℃；
246:                                                                   2. 温度下降平均每秒钟最多 6℃；
249:                                                                   3. 从 25℃上升到峰值温度的时间最多 6 分钟；
254:                       预热时间             Time Above         Time Above          Time Above          温度峰值              回流焊次数
```

</details>

### 73. agent

<details>
<summary>Call: exec await eval(load(''))(`cat >>traces &lt;&lt;'PY' tr('BUS','U1.6','U1.5',w=.42) for x,y in [(12.98,6),(26...</summary>

`input`:

```
await eval(load(''))(`cat >>traces <<'PY'
tr('BUS','U1.6','U1.5',w=.42)
for x,y in [(12.98,6),(26.65,7.8),(54.15,13.6)]:silk(x,y,'+',.86)
for x,y in [(18.9,14.5),(25.7,14.5),(35.38,11.15),(35.95,11.45)]:seg(x,y-.73,x,y+.73,.25)
for x,y in [(35.93,13.15),(42.57,20.21),(36.76,26.45),(47.65,20.1)]:seg(x-.11,y,x+.11,y,.38)
silk(31.1,27.6,'LIVE',1.6)
silk(31.1,25.45,'230Vac',.94)
silk(31.1,23.93,'N = 0V',.8)
silk(8,24.43,'F1  FUSIBLE',.76)
silk(28.8,8.47,'A1',.84)
PY
sed -i "s/VDD BUS NC X BUS/VDD BUS BUS X BUS/;s/2.8,2.8,.8/2.8,2.8,1.1/;s/'47k':('4702',25819)/'22k':('2202',31850)/;s/'47k')/'22k')/;s/'33k')/'22k')/;s/'1n 50V','CL10C102JB8NNNC',163508/'2n2 50V','GRM1885C1H222JA01D',77033/;s/k.LIB_ID('Live5',fp)/k.LIB_ID('Live5',fp+'_'+r)/" board.py
cat > lib <<'PY'
io=k.PCB_IO_KICAD_SEXPR()
lib=os.path.abspath('Live5.pretty')
os.makedirs(lib,exist_ok=True)
for f in B.GetFootprints():
 a=parts[f.GetReference()][2]
 f.SetOrientationDegrees(a)
 # restore original pad absolute positions after defining local frame below
PY
sed -i '/for f in B.GetFootprints/,$d' lib
cat >>lib <<'PY'
for f in B.GetFootprints():
 io.FootprintSave(lib,f)
PY
sed -i "/k.SaveBoard/i exec(open('lib').read())" board.py
cat >fp-lib-table <<'EOF'
(fp_lib_table
 (version 7)
 (lib (name "Live5")(type "KiCad")(uri "\${KIPRJMOD}/Live5.pretty")(options "")(descr "On-board footprints"))
)
EOF
.venv/bin/python board.py; kicad-cli pcb drc live.kicad_pcb -o err; head -30 err; sed -n '250,272p' C53446705.txt; ls Live5.pretty|head`)
```

</details>

<details>
<summary>Output: exec (65 lines)</summary>

```
Script completed
Wall time 2.3 seconds
Output:

Found 2 violations
Found 0 unconnected items
Saved DRC Report to err
** Drc report for live.kicad_pcb **
** Created on 2026-12-29T03:34:23 **
** Report includes: Errors, Warnings **

** Found 2 DRC violations **
[silk_over_copper]: Silkscreen clipped by solder mask
    Local override; warning
    @(42.4600 mm, 9.7900 mm): Segment on F.Silkscreen
    @(41.5000 mm, 9.4200 mm): Pad 1 [LED] of U2 on F.Cu
[text_height]: Text height out of range (board setup constraints silk text height min height 0.8000 mm; actual 0.7600 mm)
    Rule: board setup constraints silk text height; warning
    @(8.0000 mm, 5.5700 mm): PCB text 'F1  FUSIBLE' on F.Silkscreen

** Found 0 unconnected pads **

** Found 0 Footprint errors **

** Ignored checks **
    - Footprint has no courtyard defined
    - Track endpoint not centered on via
    - Tuning profile track geometries
    - Footprint doesn't match symbol's footprint filters
    - Footprint component type doesn't match footprint pads

** End of Report **
                                                                   The time to rise from 25℃ to the peak temperature shall not
                                                                   exceed 6 minutes.


                       预热时间             Time Above         Time Above          Time Above          温度峰值              回流焊次数
                       PH Time             200°C              217°C               230°C           Peak Temp         Reflow Cycles

     Φ4~6.3                             90 sec.max.         70 sec.max.        50 sec.max.        260℃ max.              ≤2

     Φ8~10                              90 sec.max.         60 sec.max.        40 sec.max.        250℃ max.              ≤2

     Φ8x6.5         120℃~180℃           70 sec.max.         60 sec.max.        30 sec.max.        245℃ max.              ≤2

    160v~450v       120 sec.Max.        60 sec.max.         50 sec.max.        30 sec.max.        240℃ max.              ≤2

    Φ12.5~20                            60 sec.max.         40 sec.max.        30 sec.max.        240℃ max.              ≤2

    125℃ type                           60 sec.max.         40 sec.max.        30 sec.max.        250℃ max.              ≤2




                                                              - 5 -
0603_C6.kicad_mod
0603_C7.kicad_mod
0603_R1.kicad_mod
0603_R2.kicad_mod
0603_R3.kicad_mod
0603_R4.kicad_mod
0603_R5.kicad_mod
0603_R6.kicad_mod
0603_R8.kicad_mod
0603_R9.kicad_mod
```

</details>

### 74. agent

<details>
<summary>Call: exec await eval(load(''))(`sed -i 's/42.57,20.21/42.89,20.12/;s/,\\.76)/,.8)/g' traces cat >fab.sh &lt;&lt;'...</summary>

`input`:

```
await eval(load(''))(`sed -i 's/42.57,20.21/42.89,20.12/;s/,\\.76)/,.8)/g' traces
cat >fab.sh <<'EOF'
set -eu
.venv/bin/python board.py
kicad-cli pcb drc live.kicad_pcb -o drc.txt --exit-code-violations
mkdir -p fab
kicad-cli pcb export gerbers live.kicad_pcb --use-drill-file-origin -l F.Cu,B.Cu,F.Paste,F.Mask,B.Mask,F.Silkscreen,Edge.Cuts -o fab/
kicad-cli pcb export drill live.kicad_pcb --drill-origin plot -o fab/
(cd fab && zip -q -j ../..//output/gerbers.zip *.G* *.drl)
kicad-cli pcb export pdf live.kicad_pcb --mode-multipage --scale 4 -l F.Cu,B.Cu,F.Silkscreen --cl Edge.Cuts --black-and-white --no-property-popups -o layers.pdf
EOF
bash fab.sh; head -25 drc.txt; ls fab; head -45 fab/*GTL; cat fab/*drl`)
```

</details>

<details>
<summary>Output: exec (86 lines)</summary>

```
Script completed
Wall time 2.4 seconds
Output:

Found 0 violations
Found 0 unconnected items
Saved DRC Report to drc.txt
Plotted to 'fab/live-F_Cu.gtl'.
Plotted to 'fab/live-B_Cu.gbl'.
Plotted to 'fab/live-F_Paste.gtp'.
Plotted to 'fab/live-F_Silkscreen.gto'.
Plotted to 'fab/live-F_Mask.gts'.
Plotted to 'fab/live-B_Mask.gbs'.
Plotted to 'fab/live-Edge_Cuts.gm1'.
Created file 'fab/live.drl'
Done.
Plotted to 'layers.pdf'.
Done.
** Drc report for live.kicad_pcb **
** Created on 2026-12-29T03:34:33 **
** Report includes: Errors, Warnings **

** Found 0 DRC violations **

** Found 0 unconnected pads **

** Found 0 Footprint errors **

** Ignored checks **
    - Footprint has no courtyard defined
    - Track endpoint not centered on via
    - Tuning profile track geometries
    - Footprint doesn't match symbol's footprint filters
    - Footprint component type doesn't match footprint pads

** End of Report **
live-B_Cu.gbl
live-B_Mask.gbs
live-Edge_Cuts.gm1
live-F_Cu.gtl
live-F_Mask.gts
live-F_Paste.gtp
live-F_Silkscreen.gto
live-job.gbrjob
live.drl
head: cannot open 'fab/*GTL' for reading: No such file or directory
M48
; DRILL file KiCad 10.0.9-10.0.9~ubuntu24.04.1 date 2026-12-29T03:34:34
; FORMAT={-:-/ absolute / metric / decimal}
; #@! TF.CreationDate,2026-12-29T03:34:34+00:00
; #@! TF.GenerationSoftware,Kicad,Pcbnew,10.0.9-10.0.9~ubuntu24.04.1
; #@! TF.FileFunction,MixedPlating,1,2
FMAT,2
METRIC
; #@! TA.AperFunction,Plated,PTH,ViaDrill
T1C0.300
; #@! TA.AperFunction,Plated,PTH,ComponentDrill
T2C1.300
%
G90
G05
T1
X2.15Y8.4
X5.5Y14.5
X8.3Y20.2
X13.3Y6.0
X16.15Y3.8
X22.45Y6.0
X29.1Y1.25
X31.18Y18.45
X31.55Y11.15
X34.2Y23.95
X36.8Y10.15
X39.0Y18.35
X40.3Y13.3
X42.7Y27.45
X45.55Y26.3
X46.4Y15.4
X48.72Y21.95
X50.65Y16.5
T2
X2.0Y27.4
X2.0Y22.4
X53.0Y8.0
X53.0Y3.0
M30
```

</details>

### 75. agent

<details>
<summary>Call: exec await eval(load(''))(`sed -i 's/\\*\\.G\\*/\\*.g??/' fab.sh; (cd fab &amp;&amp; zip -q -j ../../output/ge...</summary>

`input`:

```
await eval(load(''))(`sed -i 's/\\*\\.G\\*/\\*.g??/' fab.sh; (cd fab && zip -q -j ../../output/gerbers.zip *.g?? *.drl); head -90 fab/*gtl|tail -27; pdfinfo layers.pdf|head -20; sed -n '1240,1318p' ti.txt|tail -50; head -10 ../output/bodies.csv; .venv/bin/python -c 'import cadquery as cq;print(cq.__version__)'`)
```

</details>

<details>
<summary>Output: exec (112 lines)</summary>

```
Script completed
Wall time 2.5 seconds
Output:

%TD*%
%TA.AperFunction,SMDPad,CuDef*%
%ADD27R,3.450000X1.700000*%
%TD*%
%TA.AperFunction,ViaPad*%
%ADD28C,0.650000*%
%TD*%
%TA.AperFunction,Conductor*%
%ADD29C,0.850000*%
%TD*%
%TA.AperFunction,Conductor*%
%ADD30C,0.650000*%
%TD*%
%TA.AperFunction,Conductor*%
%ADD31C,0.420000*%
%TD*%
%TA.AperFunction,Conductor*%
%ADD32C,0.320000*%
%TD*%
%TA.AperFunction,Conductor*%
%ADD33C,1.000000*%
%TD*%
%TA.AperFunction,Conductor*%
%ADD34C,1.750000*%
%TD*%
%TA.AperFunction,Conductor*%
%ADD35C,0.300000*%
Title:           layers.pdf
Subject:         
Author:          
Creator:         PCBNEW
Producer:        KiCad PDF
CreationDate:    Thu Jan  1 00:00:00 2026 UTC
Custom Metadata: no
Metadata Stream: no
Tagged:          no
UserProperties:  no
Suspects:        no
Form:            none
JavaScript:      yes
Pages:           3
Encrypted:       no
Page size:       841.896 x 595.296 pts (A4)
Page rot:        0
File size:       30284 bytes
Optimized:       no
PDF version:     1.5
                      60
     Efficiency (%)




                      50                                                                                          8

                      40                                                                                          6
                      30
                                                                                                                  4
                      20                                                    85 V
                                                                            115 V
                                                                            230 V                                 2
                      10
                                                                            265 V
                      0                                                                                           0
                           0            0.5    1          1.5        2          2.5                                    0         0.05       0.1       0.15        0.2        0.25
                                              Output Power (W)                      D016
                                                                                                                                           Ouput Current (A)                     D017
                               Figure 17. Efficiency vs Output Power Diagrams                                      Figure 18. Output Voltage vs Output Current Diagram


Table 3 shows converter efficiency. Table 4 shows the converter input power in no-load conditions and output
shorted conditions. The no-load condition shows the converter stand-by performance.

                                                                     Table 3. Converter Efficiency
                       VIN_AC (VRMS)                             LOAD (mA)                                        EFFICIENCY (%)                    AVERAGE EFFICIENCY (%)
                                                                    25                                                     80.3
                                                                    50                                                     81.4
                                  115                                                                                                                            81.3
                                                                    75                                                     81.6
                                                                    100                                                    81.9
                                                                    25                                                     78.5
                                                                    50                                                     81.1
                                  230                                                                                                                            81.2
                                                                    75                                                     82.1
                                                                    100                                                    82.7


                                               Table 4. No-Load and Output-Shorted Converter Input Power
                               VIN (VRMS)                  NO LOAD PIN (mW)                OUTPUT SHORTED PIN (mW)                                 OUTPUT SHORTED IOUT (mA)
                                  85                                16                                                     453                                    214
                                  115                              19.5                                                    435                                    213
                                  140                              22.5                                                    417                                    211
                                  170                               26                                                     443                                    213
                                  230                               33                                                     430                                    209
                                  265                              37.5                                                    344                                    182


ref,shape,x_mm,y_mm,z_mm,dx_mm,dy_mm,dz_mm,axis,surface,net
F1,cylinder,7.45,25.6,0,5.1,3.6,3.6,x,insulating,
F1,cylinder,5.25,25.6,0,2.2,3.6,3.6,x,metal,L
F1,cylinder,12.55,25.6,0,2.2,3.6,3.6,x,metal,AC
RV1,box,3.75,16.95,0.25,8.2,6.5,4.55,,insulating,
RV1,box,3.5,18.55,0,1.7,3.3,0.38,,metal,N
RV1,box,10.5,18.55,0,1.7,3.3,0.38,,metal,AC
F2,cylinder,3.85,12.7,0,5.1,3.6,3.6,x,insulating,
F2,cylinder,1.65,12.7,0,2.2,3.6,3.6,x,metal,AC
F2,cylinder,8.95,12.7,0,2.2,3.6,3.6,x,metal,LIM
2.8.0
```

</details>

### 76. agent

<details>
<summary>Call: exec await eval(load(''))(`sed -n '102,142p' fab/live-F_Cu.gtl; head -55 C53446705.txt|tail -20; .venv...</summary>

`input`:

```
await eval(load(''))(`sed -n '102,142p' fab/live-F_Cu.gtl; head -55 C53446705.txt|tail -20; .venv/bin/python - <<'PY'
import board as b
from itertools import combinations
for r,n,g,z,Z,t in b.geom:
 if t=='pad' and r!='via':
  for s,m,h,u,U,v in b.geom:
   if s=='via' and g.distance(h)<.08:print(r,n,g.distance(h))
print(sorted([(g.distance(h),r,n,s,m) for (r,n,g,z,Z,t),(s,m,h,u,U,v) in combinations(b.geom,2) if n and m and n!=m and max(z-U,u-Z)<=0 and b.req(n,m)>.5])[:12])
PY`)
```

</details>

<details>
<summary>Output: exec (67 lines)</summary>

```
Script completed
Wall time 1.0 seconds
Output:

%ADD39C,0.400000*%
%TD*%
%TA.AperFunction,Conductor*%
%ADD40C,0.720000*%
%TD*%
%TA.AperFunction,Conductor*%
%ADD41C,0.360000*%
%TD*%
%TA.AperFunction,Conductor*%
%ADD42C,0.900000*%
%TD*%
%TA.AperFunction,Conductor*%
%ADD43C,0.700000*%
%TD*%
%TA.AperFunction,Conductor*%
%ADD44C,0.480000*%
%TD*%
%TA.AperFunction,Conductor*%
%ADD45C,0.500000*%
%TD*%
%TA.AperFunction,Conductor*%
%ADD46C,0.340000*%
%TD*%
%TA.AperFunction,Conductor*%
%ADD47C,0.200000*%
%TD*%
%TA.AperFunction,Conductor*%
%ADD48C,0.260000*%
%TD*%
%TA.AperFunction,Conductor*%
%ADD49C,1.300000*%
%TD*%
%TA.AperFunction,Conductor*%
%ADD50C,1.150000*%
%TD*%
G04 APERTURE END LIST*
D10*
%TO.P,C6,1*%
%TO.N,SW*%
X37250000Y15540000D03*
%TO.P,C6,2*%

                                                   tan δ              0.15       0.15         0.15          0.20       0.20     0.20
       损失角正切值              120Hz,20℃
     Dissipation Factor       (Max.)                      对于超过 1000μF 的产品，每增加 1000μF，其值便随之增加 0.02
                                               For products exceeding 1000μF, the value increases by 0.02 per additional 1000μF

         温度特性                 阻抗率
                                                Z(-25℃)/Z(+20℃)           2       2            2              3         3        3
       Temperature         Impedance
      Characteristics      Ratio(Max.)          Z(-40℃)/Z(+20℃)           6       6            6            10          10       -

                           在 105℃下，连续施加额定电压 3000 小时后(φ6.3 为 2000H)，满足以下项目 Under 105℃, apply rated
                             voltage for 3000 hours (φ6.3：2000H), The capacitors shall meet the following requirements.
                                   静电容量变化率                                                  初始值的±30%以内
          耐久性                   Capacitance Change                                      ≤±30% of the initial value.
        Endurance                      损失角正切值                                                规格值 300%以下
                                 Dissipation Factor                                ≤300% of initial specified value.
                                         漏电流                                                    规格值以下
                                  Leakage Current                                        ≤ Initial specified value.
                                       在 105℃条件下不施加额定电压 1000 小时后，电容器应满足与上表耐久性相同标准
U2 FB 0.06753650441562946
[(0.54571054598569, 'R2', 'SW', 'R9', 'N'), (0.6850000000000005, 'R2', 'SW', 'via', 'N'), (0.7641989269817132, 'R2', 'SW', 'R9', 'N'), (0.7913397341588156, 'wire', 'N', 'wire', 'SW'), (0.791339734158816, 'wire', 'N', 'wire', 'SW'), (0.8599999999999993, 'R2', 'SW', 'wire', 'N'), (0.8877640452282344, 'C4', 'BUS', 'D3', 'N'), (0.8999999999999986, 'C2', 'N', 'via', 'RAW'), (0.8999999999999986, 'C2', 'N', 'wire', 'RAW'), (0.9338094023943007, 'R2', 'SW', 'R9', 'N'), (0.9450000000000003, 'wire', 'SW', 'via', 'N'), (0.9661289389947227, 'via', 'N', 'wire', 'SW')]
```

</details>

### 77. agent

<details>
<summary>Call: exec await eval(load(''))(`sed -i "s/42.45,13.3/42.7,13.08/;s/42.45,11.45/42.7,11.45/;s/32,15.55,0/32,...</summary>

`input`:

```
await eval(load(''))(`sed -i "s/42.45,13.3/42.7,13.08/;s/42.45,11.45/42.7,11.45/;s/32,15.55,0/32,15.55,180/;s/f.SetPosition(pos(x,y));f.SetAttributes/f.SetPosition(pos(x,y));f.SetOrientationDegrees(a);f.SetAttributes/;s/p.SetNumber(str(i));/p.SetNumber(str(i));p.SetOrientationDegrees(0);/" board.py
sed -i 's/40.3,13.3/40.3,13/;s/34.2,23.95/33.95,23.95/' traces
bash fab.sh; head -20 drc.txt; grep -i 'angle\\|at ' Live5.pretty/SOIC7_U1.kicad_mod|head
cat >surge.cir <<'EOF'
1kV positive crest + 358 V. MOV worst upper envelope 710. Charge node EL.
Vline line 0 DC 358 PULSE(358 358 1u 1n 1n 1 2)
Bgen source line V=1000*1.037*(exp(-time/68.22u)-exp(-time/.405u))
Rs source linein 2
Rf linein ac 93
Bmov ac 0 I=max(0,(v(ac)-710)*100)
R2 ac lim 20.46
Drec lim raw d
.model d d(Is=1n N=1)
RESR raw el 3
Cel el 0 7.52u
C3 raw 0 35n
R3 raw dm 22
L1 dm bus 1m
C45 bus 0 70n
R0 bus 0 50Meg
.tran .02u 500u
.meas tran maxel max v(el)
.meas tran maxraw max v(raw)
.meas tran maxbus max v(bus)
.meas tran maxac max v(ac)
.meas tran maxrf max par('v(linein,ac)/93')
.meas tran e1 integ par('v(linein,ac)*v(linein,ac)/93')
.meas tran e2 integ par('v(ac,lim)*v(ac,lim)/20.46')
.end
EOF
ngspice -b surge.cir|tail -26`)
```

</details>

<details>
<summary>Output: exec (73 lines)</summary>

```
Script completed
Wall time 2.5 seconds
Output:

Found 0 violations
Found 0 unconnected items
Saved DRC Report to drc.txt
Plotted to 'fab/live-F_Cu.gtl'.
Plotted to 'fab/live-B_Cu.gbl'.
Plotted to 'fab/live-F_Paste.gtp'.
Plotted to 'fab/live-F_Silkscreen.gto'.
Plotted to 'fab/live-F_Mask.gts'.
Plotted to 'fab/live-B_Mask.gbs'.
Plotted to 'fab/live-Edge_Cuts.gm1'.
Created file 'fab/live.drl'
Done.
Plotted to 'layers.pdf'.
Done.
** Drc report for live.kicad_pcb **
** Created on 2026-12-29T03:35:05 **
** Report includes: Errors, Warnings **

** Found 0 DRC violations **

** Found 0 unconnected pads **

** Found 0 Footprint errors **

** Ignored checks **
    - Footprint has no courtyard defined
    - Track endpoint not centered on via
    - Tuning profile track geometries
    - Footprint doesn't match symbol's footprint filters
    - Footprint component type doesn't match footprint pads

** End of Report **
		(at 0 0 0)
		(at 0 0 0)
		(at 0 0 0)
		(at 0 0 0)
		(at -2.7 -1.905 180)
		(thermal_bridge_angle 45)
		(at -2.7 -0.635 180)
		(thermal_bridge_angle 45)
		(at -2.7 0.635 180)
		(thermal_bridge_angle 45)
Using SPARSE 1.3 as Direct Linear Solver

  Measurements for Transient Analysis

maxel               =  4.206862e+02 at=  2.126014e-04
maxraw              =  4.210557e+02 at=  1.559014e-04
maxbus              =  4.256020e+02 at=  1.345214e-04
maxac               =  5.574752e+02 at=  2.241400e-06
maxrf               =  8.424903e+00 at=  2.061400e-06
e1                  =   2.11030e-01 from=  0.00000e+00 to=  5.00000e-04
e2                  =   4.64266e-02 from=  0.00000e+00 to=  5.00000e-04


Total analysis time (seconds) = 0.113

Total elapsed time (seconds) = 0.120 

Total DRAM available = 15947.648 MB.
DRAM currently available = 12139.250 MB.
Maximum ngspice program size =   23.004 MB.
Current ngspice program size =   15.012 MB.

Shared ngspice pages =   11.367 MB.
Text (code) pages =    6.156 MB.
Stack = 0 bytes.
Library pages =    3.746 MB.

```

</details>

### 78. agent

<details>
<summary>Call: exec await eval(load(''))(`cat >sweep.py &lt;&lt;'PY' import subprocess,re,concurrent.futures,itertools,os,c...</summary>

`input`:

```
await eval(load(''))(`cat >sweep.py <<'PY'
import subprocess,re,concurrent.futures,itertools,os,csv
def test(p):
 esr,c,l,case=p
 s=open('surge.cir').read().replace('el 3\\n',f'el {esr}\\n').replace('0 35n',f'0 {c}n').replace('0 70n',f'0 {c*2}n').replace('bus 1m',f'bus {l}m')
 if case=='step':s=s.replace('358','0').replace('1000*1.037*(exp(-time/68.22u)-exp(-time/.405u))','358*(1-exp(-time/.1u))').replace('500u','5m').replace('.02u','.25u')
 a=subprocess.run(['ngspice','-b'],input=s,text=True,capture_output=True)
 return [*p,*[round(float(x),4) for x in re.findall(r'^(?:maxel|maxraw|maxbus|maxac|maxrf|e1|e2)\\s+=\\s+(\\S+)',a.stdout,re.M)]]
with concurrent.futures.ThreadPoolExecutor(6) as ex:
 rows=list(ex.map(test,itertools.product([.1,3,6,10,20,30],[20,50,110],[.05,1.2],['pulse','step'])))
with open('sweep.csv','w') as f:
 w=csv.writer(f);w.writerow('ESR,CnF,LmH,case,EL,RAW,BUS,AC,I,E1,E2'.split(','));w.writerows(rows)
for i in [.1,3,6,10,20,30]:
 for c in ['pulse','step']:print(i,c,[max(q) for q in list(zip(*[p for p in rows if p[0]==i and p[3]==c]))[4:]])
PY
.venv/bin/python sweep.py`,1)
```

</details>

<details>
<summary>Output: exec (6 lines)</summary>

```
Script completed
Wall time 0.4 seconds
Output:


41997
```

</details>

### 79. system

<details>
<summary>System prompt</summary>

```
<command_sessions>running 41997 | exited; poll to collect 8277</command_sessions>
```

</details>

### 80. agent

<details>
<summary>Call: exec text(await tools.write_stdin({session_id:41997,chars:''}))</summary>

`input`:

```
text(await tools.write_stdin({session_id:41997,chars:''}))
```

</details>

<details>
<summary>Output: exec (5 lines)</summary>

```
Script completed
Wall time 0.0 seconds
Output:

{"chunk_id":"495ba8","wall_time_seconds":0.000002725,"exit_code":0,"original_token_count":218,"output":"0.1 pulse [422.3075, 422.3079, 424.1552, 537.7375, 8.6332, 0.2215, 0.0487]\n0.1 step [356.3692, 356.3702, 356.3689, 357.0031, 3.0899, 0.4035, 0.0888]\n3 pulse [420.9852, 421.3961, 427.9298, 557.5697, 8.441, 0.2122, 0.0467]\n3 step [356.191, 356.2259, 356.2245, 356.8867, 3.0276, 0.3945, 0.0868]\n6 pulse [419.6737, 422.1015, 453.2479, 576.9674, 8.2848, 0.2035, 0.0448]\n6 step [355.9902, 356.0679, 356.0664, 356.759, 3.0054, 0.3855, 0.0848]\n10 pulse [418.0044, 440.3932, 496.9447, 601.2106, 8.1555, 0.193, 0.0425]\n10 step [355.6955, 355.8441, 355.8424, 356.5777, 2.9958, 0.3742, 0.0823]\n20 pulse [414.1954, 504.696, 591.68, 654.4199, 8.0226, 0.1714, 0.0377]\n20 step [354.8202, 355.223, 355.2209, 356.0732, 2.9879, 0.3488, 0.0767]\n30 pulse [410.8395, 557.586, 669.2058, 698.4295, 7.9725, 0.1549, 0.0341]\n30 step [353.7421, 354.525, 354.5225, 355.5044, 2.985, 0.3267, 0.0719]\n"}
```

</details>

### 81. system

<details>
<summary>System prompt</summary>

```
<command_sessions>exited; poll to collect 8277</command_sessions>
```

</details>

### 82. agent

<details>
<summary>Call: exec await eval(load(''))(`.venv/bin/python q.py 'ES1M' 'ES1K' 'ES1L' 'ES1J%201000V' 'RFN1' '1kV%2035n...</summary>

`input`:

```
await eval(load(''))(`.venv/bin/python q.py 'ES1M' 'ES1K' 'ES1L' 'ES1J%201000V' 'RFN1' '1kV%2035ns%20SMA' '1000V%2035ns' ; grep -n -iE 'diode|reverse' ti.txt |grep -iE 'fast|recovery|time'|head -9; grep -n 'ESR\\|ripple' C53446705.txt|head`)
```

</details>

<details>
<summary>Output: exec (46 lines)</summary>

```
Script completed
Wall time 0.8 seconds
Output:

ES1L
0
RFN1
9
C962640 RFN1LAM6STR 2764 0.1935 1 Independent 1.15V@800mA 15A 1uA@600V 25ns 600V 800mA SOD-128 Fast Recovery / High Efficiency 
C509974 RFN1LAM7STFTR 1980 0.1266 1 Independent 1.5V@800mA 15A 1uA@700V 45ns 700V 800mA SOD-128 Fast Recovery / High Efficiency D
C266252 RFN1L6STE25 1236 0.1472 1 Independent 1.15V@800mA 15A 1uA 25ns 600V 800mA SMA Fast Recovery / High Efficiency Diodes RO
ES1K
3
C5161812 ES1K 4970 0.0347 -55℃~+150℃ 1A 25A 3.2V@1A 35ns 5uA@800V 800V SMA Fast Recovery / High Efficiency Diodes ROHS
C7421459 ES1K 3996 0.0248 
C2826579 ES1K 1124 0.0302 -55℃~+150℃ 1 Independent 1.7V@1A 1A 30A 35ns 5uA@800V 800V SMA Fast Recovery / High Efficiency 
ES1M
9
C18199160 ES1M 34274 0.0151 
C99424 ES1M 10846 0.0561 -55℃~+150℃ 1.7V@1A 1A 1kV 35ns 5uA@1kV SMA Fast Recovery / High Efficiency Diodes ROHS
C2891301 ES1M 9745 0.013 -65℃~+150℃ 1 Independent 1.7V@1A 1A 1kV 30A 5uA@1kV 70ns SMA(DO-214AC) Fast Recovery / High Eff
ES1J%201000V
2
C5199092 ES1JF 13014 0.0093 -65℃~+150℃ 1 Independent 1.7V@1A 1A 30A 35ns 5uA@600V 600V SMAF Fast Recovery / High Efficiency
C5199095 ES1J 2465 0.0118 -65℃~+150℃ 1 Independent 1.7V@1A 1A 30A 35ns 5uA@600V 600V SMA Fast Recovery / High Efficiency 
1kV%2035ns%20SMA
9
C18199160 ES1M 34274 0.0151 
C99424 ES1M 10846 0.0561 -55℃~+150℃ 1.7V@1A 1A 1kV 35ns 5uA@1kV SMA Fast Recovery / High Efficiency Diodes ROHS
C5441167 ES1M 8105 0.0127 
1000V%2035ns
11
C7420341 ES2J 274558 0.0194 -55℃~+150℃ 1 Independent 1.7V@2A 2A 35ns 50A 5uA@600V 600V SMA(DO-214AC) Fast Recovery / High E
C7420342 ES2JF 70384 0.0178 -55℃~+150℃ 1 Independent 1.7V@2A 2A 35ns 50A 5uA@600V 600V SMAF Fast Recovery / High Efficiency
C332305 ES3JA 13949 0.0517 -55℃~+150℃ 1 Independent 1.7V@3A 35ns 3A 50A 5uA 600V DO-214AC(SMA) Fast Recovery / High Effici
672:with diode reverse recovery current. On the other hand, DCM mode operation uses a smaller inductor and
682:diode reverse recovery current and the associated internal MOSFET stress. Due to the higher switching loss and
727:It is required to use fast recovery diode for the buck freewheeling diode. When designed in CCM, the diode
728:reverse recovery time should be less than 35 ns to keep low reverse recovery current and the switching loss. For
729:example, STTH1R06A provides 25-ns reverse recovery time. When designed in DCM, a slower diode can be
730:used, but the reverse-recovery time should be kept less than 75 ns. MURS160 can fit the requirement.
1058:    rated diode. It has a fast reverse recovery time (200 ns) for improved differential-mode-conducted EMI noise
1059:    performance. Diode D3 (1N4007) is a general purpose 1-A, 1-kV rated diode with standard reverse recovery
1117:The freewheeling diode has to be rated for high-voltage with as short as possible reverse-recovery time (trr).
10:      高电压，高纹波电流 High voltage, high ripple current
217:Note1:Case size фD xL(mm), ripple current (mA, rms) at 105℃,100KHz.
```

</details>

### 83. agent

<details>
<summary>Call: exec await eval(load(''))(`.venv/bin/python get.py C266252 C99424 C19189224; head -23 C266252.txt; gre...</summary>

`input`:

```
await eval(load(''))(`.venv/bin/python get.py C266252 C99424 C19189224; head -23 C266252.txt; grep -inE 'trr|recovery|Max\\.' C266252.txt|head; head -18 C99424.txt; curl -Ls 'https://wmsc.lcsc.com/ftps/wm/product/detail?productCode=C19189224' >/tmp/R; head -c620 /tmp/R; grep -oE 'https[^"]+\\.pdf' /tmp/R|head; grep -i 'electr\\|surge\\|fusing' C46656393.txt|tail -10`)
```

</details>

<details>
<summary>Output: exec (62 lines)</summary>

```
Script completed
Wall time 1.8 seconds
Output:

C99424 https://datasheet.lcsc.com/datasheet/pdf/6c604084116a12baf3c2d4c9c1509d38.pdf
C266252 https://datasheet.lcsc.com/datasheet/pdf/fa0fd672c1888e4d641c147d41612065.pdf
C19189224 'NoneType' object is not subscriptable
                Super Fast Recovery Diode
                   RFN1L6S                                                                                                                                                          Data Sheet

lSeries                                lDimensions (Unit : mm)                                                   lLand Size Figure (Unit : mm)
Standard Fast Recovery                                                                                                                                                               2.0




                                                                                                                                                                         2.0
lApplication




                                                                                                                                                                                                 4.2
                                             6
General rectification                        8        46



                                                 1         2
                                                                                                                                                          PMDS
1:                Super Fast Recovery Diode
5:Standard Fast Recovery                                                                                                                                                               2.0
71:                Parameter                            Symbol                                Conditions                            Min.               Typ. Max. Unit
74:Reverse recovery time                                      trr             IF=0.5A, IR=1A, Irr=0.25×IR                              -                        25                      35              ns
ES1A THRU ES1M
Surface Mount Super Fast Recovery Rectifiers
Reverse Voltage - 50 to 1000 V
Forward Current - 1 A
                                                                                                      PINNING

Features                                                                                                  PIN           DESCRIPTION
                                                                                                           1           Cathode
• The plastic package carries Underwriters Laboratory
                                                                                                           2           Anode
 Flammability Classification 94V-0
• For surface mounted applications
• Low reverse leakage
                                                                                                          1                    2
• Built-in strain relief,ideal for automated
• Placement High forward surge current capability
                                                                                                        Top view
• Halogen and Antimony Free(HAF), RoHS compliant                                                        Plastic Package : SMA(DO-214AC)
{"code":200,"msg":null,"result":null,"ok":true}   7         Fusing       验电路中接入与被试电阻器阻值相同                           the requirements.
       DONGGUAN HONGDA ELECTRONIC TECHNOLOGY CO.,LTD                贴片系列规格书
          击（Surge）      各 5 次，间隔时间为 60S。
           Lightning    the applicable electrical appliances, in
             surge      accordance with IEC61000-4-5 test
            features    standard, apply the surge voltage,
       DONGGUAN HONGDA ELECTRONIC TECHNOLOGY CO.,LTD                     贴片系列规格书
                             180 °, 270 °, the number of surges
        DONGGUAN HONGDA ELECTRONIC TECHNOLOGY CO.,LTD             贴片系列规格书
       DONGGUAN HONGDA ELECTRONIC TECHNOLOGY CO.,LTD             贴片系列规格书
```

</details>

### 84. agent

<details>
<summary>Call: exec await eval(load(''))(`grep -iE '35|75|Trr|dimensions|recovery|1.7|ES1M' C99424.txt|head -26; grep...</summary>

`input`:

```
await eval(load(''))(`grep -iE '35|75|Trr|dimensions|recovery|1.7|ES1M' C99424.txt|head -26; grep -i 'TRR\\|recovery\\|CCM' ti.txt|tail -16; .venv/bin/python parts.py C99424 C77033 C31850`)
```

</details>

<details>
<summary>Output: exec (40 lines)</summary>

```
Script completed
Wall time 0.4 seconds
Output:

ES1A THRU ES1M
Surface Mount Super Fast Recovery Rectifiers
• Terminals: Solder plated, solderable per MIL-STD-750,Method 2026
                     Parameter                         Symbols   ES1A   ES1B   ES1C        ES1E        ES1G     ES1J    ES1K         ES1M   Units
  Maximum RMS Voltage                                   VRMS      35     70    105         210          280     420      560         700        V
  Maximum Forward Voltage at 1 A                         VF               1                      1.25            1.7           3.2              V
  Maximum Reverse Recovery Time                                                                                                                 ns
                                                         trr                                      35
  Typical Thermal Resistance 1)                         RθJA                                      75                                        ℃/W

ES1A THRU ES1M

ES1A THRU ES1M

ES1A THRU ES1M
Package Outline Dimensions in inches (millimeters)                                                                                                  SMA(DO-214AC)
   ES1B            ES1B             ES1E            ES1E                ES1J        ES1J            ES1M            ES1M
ripple. The table below shows the current handling capability in DCM and CCM operation.
                      Continuous Conduction Mode (CCM)                              100 mA                        100 mA
diode reverse recovery current and the associated internal MOSFET stress. Due to the higher switching loss and
temperature can be estimated from Figure 12. The de-rating estimation assumes CCM operation, 7 µJ of
It is required to use fast recovery diode for the buck freewheeling diode. When designed in CCM, the diode
reverse recovery time should be less than 35 ns to keep low reverse recovery current and the switching loss. For
example, STTH1R06A provides 25-ns reverse recovery time. When designed in DCM, a slower diode can be
used, but the reverse-recovery time should be kept less than 75 ns. MURS160 can fit the requirement.
                                                                                           tRR ”35 ns            +/- 1%      4.7 PF     RL       VOUT
    rated diode. It has a fast reverse recovery time (200 ns) for improved differential-mode-conducted EMI noise
    performance. Diode D3 (1N4007) is a general purpose 1-A, 1-kV rated diode with standard reverse recovery
The freewheeling diode has to be rated for high-voltage with as short as possible reverse-recovery time (trr).
The use of a fast recovery diode is required for the buck-freewheeling rectifier. When designed in CCM, the
diode reverse recovery time should be less than 35 ns to keep low reverse recovery current and the switching
loss. For example, STTH1R06A provides 25-ns reverse recovery time. When designed in DCM, slower diode can
be used, but the reverse recovery time should be kept less than 75 ns. MURS160 can fit the requirement.
C31850 0603WAF2202T5E UNI-ROYAL 1337800 0603
C77033 GRM1885C1H222JA01D muRata 62900 0603
C99424 ES1M ST(Semtech) 8900 SMA
```

</details>

### 85. agent

<details>
<summary>Call: exec await eval(load(''))(`.venv/bin/python q.py STTH1R06A; sed -n '680,713p' ti.txt; grep -n -i 'dera...</summary>

`input`:

```
await eval(load(''))(`.venv/bin/python q.py STTH1R06A; sed -n '680,713p' ti.txt; grep -n -i 'derating\\|DRAIN.*Current' ti.txt|head; sed -n '152,168p' C119091.txt; ls -lh ../output`)
```

</details>

<details>
<summary>Output: exec (74 lines)</summary>

```
Script completed
Wall time 0.6 seconds
Output:

STTH1R06A
3
C13337 STTH1R06A 10968 0.2182 1.7V@1A 10uA@600V 1A 20A 25ns 600V SMA Fast Recovery / High Efficiency Diodes ROHS
C17290793 STTH1R06AF 124 0.178 
C2970265 STTH1R06AFY 53 0.536 

When the bus voltage is higher than 400 V, it is recommended to limit operation to DCM mode only to avoid the
diode reverse recovery current and the associated internal MOSFET stress. Due to the higher switching loss and
device stresses at higher bus voltage, it is recommended to keep the converter input voltage less than 560 V for
the buck applications.
UCC28880 power handling capability is reduced at higher ambient temperature, as a function of the power
dissipation of the device, the device's recommended maximum operating junction temperature and the thermal
dissipation capability of the total system. De-rating of the output current according to maximum ambient
temperature can be estimated from Figure 12. The de-rating estimation assumes CCM operation, 7 µJ of
switching loss and 135°C/W RTHJA and 30-kHz full-load switching frequency. This is a conservative estimation.
The thermal handling capability can be more accurately determined through experimental measurement. For
more information on thermal evaluation methods see the IC Package and Thermal Metrics application report:
SPRA953.




12     Submit Documentation Feedback                                             Copyright © 2014–2016, Texas Instruments Incorporated

                                                Product Folder Links: UCC28880

                                                                                                                                                 UCC28880
www.ti.com                                                                                                             SLUSC05D – JULY 2014 – REVISED MAY 2016


                                                                   1.2
                                                                   1.1




                                 Output Current De-rating Factor
                                                                    1
                                                                   0.9
                                                                   0.8
12:      700-V Drain-to-Source Voltage                                                  (Output Current Up to 100 mA for CCM;
243:IDRAIN            Positive drain current single pulse, pulse max duration 25 μs                                          320 (5)      mA
244:IDRAIN            Negative drain current                                                                –320                          mA
418:                                                                                                                                                                                                                                Drain Current Slope (mA/µs)                        D001
423:                                                                                  Figure 1. ILIMIT vs Temperature                                                                                                   Figure 2. ILIMIT vs Drain Current Slope
463:                                                                                                                                                  Drain Source Current (mA)
866:     Drain Current
                                                 BVECO        6     —       —     V
                       Breakdown Voltage                                               IF=0

                       Collector Current           IC        2.5    —       30    mA
                                                                                       IF=5mA
                                                                                       VCE=5V
                    *1 Current Transfer Ratio    CTR         50     —       600   %

                       Collector-Emitter                                               IF=20mA
                                                 VCE(sat)    —      —       0.2   V
                       Saturation Voltage                                              IC=1mA
     TRANSFER
                                                                                       DC500V
  CHARACTERISTICS      Isolation Resistance       Riso      51010 11011   —     
                                                                                       40 ~ 60% R.H.

                       Floating Capacitance        Cf        —      0.6      1    pF   V=0, f=1MHz
total 32K
-rw-r--r-- 1 root root 5.2K Dec 29 03:35 bodies.csv
-rw-r--r-- 1 root root 1.5K Dec 29 03:35 bom.csv
-rw-r--r-- 1 root root  710 Dec 29 03:35 cpl.csv
-rw-r--r-- 1 root root  11K Dec 29 03:35 gerbers.zip
-rw-r--r-- 1 root root 1.9K Dec 29 03:35 netlist.csv
```

</details>

### 86. agent

<details>
<summary>Call: exec await eval(load(''))(`.venv/bin/python get.py C13337; grep -in 'trr\\|recovery\\|peak\\|SMA' C133...</summary>

`input`:

```
await eval(load(''))(`.venv/bin/python get.py C13337; grep -in 'trr\\|recovery\\|peak\\|SMA' C13337.txt|head -19; grep -nE '0\\.2|6\\.3|4\\.5' C13337.txt|tail -12; pdftoppm -f 9 -l 9 -scale-to 1000 -png -singlefile ti.pdf /tmp/ti; sed -n '96,123p' C53446705.txt`)
await eval(load("i"))('ti')
```

</details>

<details>
<summary>Output: exec (67 lines)</summary>

```
Script completed
Wall time 0.9 seconds
Output:

C13337 https://datasheet.lcsc.com/datasheet/pdf/b1d60f4d4f934a36b9d79c5eb72f6922.pdf
11:             trr (max)                 25 ns                            DO-41                SMA
15:■     Low reverse recovery current
35:    VRRM        Repetitive peak reverse voltage                                             600         V
37:                                                  SMA / SMB                                  7
39:                                                  SMA            Tc = 125°C   δ = 0.5        1          A
43:                current                           SMA / SMB                                 20
53:                                                                                 SMA                    30
74:      trr     Reverse recovery          Tj = 25°C      IF = 0.5A Irr = 0.25A IR =1A                                25        ns
77:      tfr     Forward recovery          Tj = 25°C      IF = 1A    dIF/dt = 100 A/µs                                100       ns
79:      VFP     Forward recovery          Tj = 25°C      IF = 1A dIF/dt = 100 A/µs                                   10        V
118:duration (DO-41)                                                                                                     duration (SMA)
148:Figure 5: Relative variation of thermal                                                                              Figure 6: Peak reverse recovery current
183:Figure 7: Reverse recovery time versus dIF/dt                                                                      Figure 8: Reverse recovery charges versus
185:             trr(ns)                                                                                                      Qrr(nC)
214:Figure 9: Reverse recovery softness factor                                                                         Figure 10: Relative variations of dynamic
245:Figure 11: Transient peak forward voltage                                                                          Figure 12: Forward recovery time versus dIF/dt
312:lead (epoxy FR4, eCU=35µm) (SMA)
320: 80                           SMA
337:Figure 16: SMA Package Mechanical Data
136:                                                                                            T                                        δ = 0.2
137:0.2                                                                                                                  0.2
163:                                                                                                                     4                   IF=0.25 x IF(AV)
167:            δ = 0.2                                                                         T
169:0.2
235:1                                                                                                                  0.2
329:      0.0   0.5   1.0   1.5     2.0     2.5    3.0     3.5   4.0    4.5     5.0
346:                                              A2     0.05     0.20   0.002   0.008
349:                                               E     4.80     5.60   0.189   0.220
391:                                              A2     0.05     0.20   0.002     0.008
397:                                               E     5.10     5.60   0.201     0.220
445:                      A            4.07            5.20           0.160            0.205
                                          120Hz                             1KHz                        10KHz                  100KHz
    容值 Cap.

         Under 8.2                         0.45                              0.60                        0.80                   1.00

         10~22μF                           0.50                              0.75                        0.90                   1.00


     品号编码体系 Part Number Coding System（Example：160V22μF）
         JVL       160V     22      M      10X10




                                                                                            10X10.5:封装尺寸 Encapsulation size
                                                                                            M:容量容许差 Capacity tolerance (±20%)
                                                                                            额定静电容量 Rated electrostatic capacity(22uF)
                                                                                            额定电压 Rated voltage(160V)
                                                                                            系列 Series
注释：型号中 R 表示小数点，如 4R7 表示 4.7μF

Note: "R" in the model number denotes a decimal point (e.g., 4R7 = 4.7μF)




                                                                            - 2 -

贴片铝电解电容器                ALUMINUM ELECTROLYTIC CAPACITORS

[image: images/codex_59a68c40b7cd4800.png]
```

</details>

### 87. agent

<details>
<summary>Call: exec await eval(load(''))(`sed -n '338,357p' C13337.txt; sed -n '58,73p' C13337.txt; cat fab/live-Edge...</summary>

`input`:

```
await eval(load(''))(`sed -n '338,357p' C13337.txt; sed -n '58,73p' C13337.txt; cat fab/live-Edge_Cuts.gm1 |tail -16; .venv/bin/python - <<'PY'
import pymupdf as p
d=p.open('layers.pdf')
for page in d:
 print(page.rect, page.get_pixmap().irect)
 page.get_pixmap(matrix=p.Matrix(.7,.7)).save('/tmp/p%d.png'%page.number)
PY`)
await eval(load('i'))("p2")
```

</details>

<details>
<summary>Output: exec (61 lines)</summary>

```
Script completed
Wall time 0.2 seconds
Output:




                                                              DIMENSIONS
              E1
                                              REF.    Millimeters       Inches
                                                     Min.    Max.    Min.    Max.
                          D                   A1     1.90     2.03   0.075   0.080
                                              A2     0.05     0.20   0.002   0.008
                                               b     1.25     1.65   0.049   0.065
              E                                c     0.15     0.41   0.006   0.016
                                               E     4.80     5.60   0.189   0.220
                                 A1           E1     3.95     4.60   0.156   0.181
 C                               A2
                                               D     2.25     2.95   0.089   0.116
                      L                b
                                               L     0.75     1.60   0.030   0.063






Table 5: Static Electrical Characteristics
 Symbol                Parameter                       Test conditions                 Min.       Typ    Max.        Unit
      IR      Reverse leakage current Tj = 25°C                    VR = VRRM                                 1          µA
                                                Tj = 150°C                                        10         75
      VF      Forward voltage drop              Tj = 25°C          IF = 1A                                   1.7         V
                                                Tj = 150°C                                        1.0    1.25
                                                                                      2
To evaluate the conduction losses use the following equation: P = 1.03 x IF(AV) + 0.27 IF (RMS)


Table 6: Dynamic Characteristics

 Symbol            Parameter                                 Test conditions                        Min. Typ Max. Unit
G01*
G04 APERTURE LIST*
%TA.AperFunction,Profile*%
%ADD10C,0.050000*%
%TD*%
G04 APERTURE END LIST*
D10*
X0Y30000000D02*
X55000000Y30000000D01*
X0Y0D02*
X0Y30000000D01*
X0Y0D02*
X55000000Y0D01*
X55000000Y0D02*
X55000000Y30000000D01*
M02*
Rect(0.0, 0.0, 841.89599609375, 595.2960205078125) (0, 0, 842, 596)
Rect(0.0, 0.0, 841.89599609375, 595.2960205078125) (0, 0, 842, 596)
Rect(0.0, 0.0, 841.89599609375, 595.2960205078125) (0, 0, 842, 596)

[image: images/codex_37c4b8496f8deea3.png]
```

</details>

### 88. agent

<details>
<summary>Call: exec await eval(load(''))(`.venv/bin/python parts.py C46656394 C46656395 C13337; grep -A4 'Capacitor' ...</summary>

`input`:

```
await eval(load(''))(`.venv/bin/python parts.py C46656394 C46656395 C13337; grep -A4 'Capacitor' C53446705.txt|head -5; cat /tmp/R|head -c100`)
```

</details>

<details>
<summary>Output: exec (8 lines)</summary>

```
Script completed
Wall time 0.3 seconds
Output:

C46656395 RXF-1WS-47R-J-0309 Hongda 2400 MELF-0309
C13337 STTH1R06A ST 10850 SMA
C46656394 RXF-1WS-33R-J-0309 Hongda 0 MELF-0309
{"code":200,"msg":null,"result":null,"ok":true}
```

</details>

### 89. agent

<details>
<summary>Call: exec await eval(load(''))(`sed -i "s/if i==1 else '22'/if i==1 else '47' if i==2 else '22'/;s/if i==1 ...</summary>

`input`:

```
await eval(load(''))(`sed -i "s/if i==1 else '22'/if i==1 else '47' if i==2 else '22'/;s/if i==1 else 46656393/if i==1 else 46656395 if i==2 else 46656393/;s/600V 1A 35ns','ES1J',412438/600V 1A 25ns','STTH1R06A',13337/;s/else 2.9,1.1/else 2.95,1.1/;s/else 1.9),0,0,.65 if z else 1.55/else 2),0,0,.65 if z else 1.6/" board.py
sed -i 's/20.46/43.71/g' surge.cir
bash fab.sh; .venv/bin/python sweep.py`,1)
```

</details>

<details>
<summary>Output: exec (6 lines)</summary>

```
Script completed
Wall time 0.5 seconds
Output:


69390
```

</details>

### 90. system

<details>
<summary>System prompt</summary>

```
<command_sessions>running 69390 | exited; poll to collect 8277</command_sessions>
```

</details>

### 91. agent

<details>
<summary>Call: exec await eval(load(''))(`cat >step.py &lt;&lt;'PY' import cadquery as cq, csv,json,os from cadquery import...</summary>

`input`:

```
await eval(load(''))(`cat >step.py <<'PY'
import cadquery as cq, csv,json,os
from cadquery import Vector as V, Solid
import pcbnew as k
W,H,parts,lines,holes,art=json.load(open('board.json'))
A=cq.Assembly(name='LIVE5')
def put(a,s,n,c):
 a.add(s,name=n,color=cq.Color('#'+c))
def block(x,y,z,w,h,d):
 return Solid.makeBox(w,h,d,V(x,y,z))
def cyl(x,y,z,r,h):
 return Solid.makeCylinder(r,h,V(x,y,z))
panel=block(0,0,-1.6,W,H,1.6)
rings=[]
for x,y,d in holes:
 bore=cyl(x,y,-2,d/2,3)
 panel=panel.cut(bore)
 if d>1:
  for z in [-1.6,-.025]:
   rings.append(cyl(x,y,z,1.25,.025).cut(bore))
 else:rings.append(cyl(x,y,-1.6,.19,1.6).cut(bore))
put(A,panel,'FR4','115645')
put(A,cq.Compound.makeCompound(rings),'Plating','cfaa66')
br=k.LoadBoard('live.kicad_pcb')
pads=[]
for f in br.GetFootprints():
 for p in f.Pads():
  if p.GetDrillSize().x:continue
  x,y=[k.ToMM(i) for i in p.GetPosition()];w,h=[k.ToMM(i) for i in p.GetSize()]
  pads.append(block(x-w/2,H-y-h/2,-.025,w,h,.025))
put(A,cq.Compound.makeCompound(pads),'Lands','ceb67e')
groups={}
for j,r in enumerate(csv.DictReader(open('../output/bodies.csv'))):
 ref=r['ref']
 if ref not in groups:groups[ref]=cq.Assembly(name=ref)
 g=groups[ref]
 x,y,z,w,h,d=(float(r[m+'_mm']) for m in ('x','y','z','dx','dy','dz'))
 ax=r['axis']
 if ax=='z':s=cyl(x+w/2,y+h/2,z,w/2,d)
 elif ax=='x':s=Solid.makeCylinder(d/2,w,V(x,y+h/2,z+d/2),V(1,0,0))
 else:s=block(x,y,z,w,h,d)
 c='bfc6ce' if r['surface']=='metal' else '28303a'
 if r['surface']!='metal':
  if ref[0]=='F':c='9ac2bb'
  if ref[0]=='C' and ref not in ('C1','C2','C8'):c='b98c5a'
  if ref[0]=='L':c='424751'
  if ref=='RV1':c='234685'
 if ax=='z':
  top=cyl(x+w/2,y+h/2,z+d-.23,w/2,.23)
  s=s.cut(top)
  put(g,top,'vent','c7ccd2')
  c='334555' if ref!='C8' else '6194a4'
 put(g,s,'body'+str(j),c)
for r,g in groups.items():A.add(g)
for j,(x,y,s,h,a) in enumerate(art):
 t=cq.Workplane().text(s,1.32*h,.012,font='DejaVu Sans',combine=False).val().translate((x,y,0))
 put(A,t,'Legend'+str(j),'f5f4db')
A.save('../output/assembly.step')
q=cq.importers.importStep('../output/assembly.step')
bb=q.val().BoundingBox()
print('Readback',bb.xlen,bb.ylen,bb.zlen,len(q.solids().vals()), all(t.isValid() for t in q.solids().vals()))
PY
.venv/bin/python step.py`,1)
```

</details>

<details>
<summary>Output: exec (6 lines)</summary>

```
Script completed
Wall time 0.4 seconds
Output:


46007
```

</details>

### 92. system

<details>
<summary>System prompt</summary>

```
<command_sessions>running 46007 | exited; poll to collect 8277 69390</command_sessions>
```

</details>

### 93. agent

<details>
<summary>Call: exec text(await tools.write_stdin({session_id:69390,chars:''}))</summary>

`input`:

```
text(await tools.write_stdin({session_id:69390,chars:''}))
```

</details>

<details>
<summary>Output: exec (5 lines)</summary>

```
Script completed
Wall time 0.0 seconds
Output:

{"chunk_id":"93b084","wall_time_seconds":0.000002424,"exit_code":0,"original_token_count":314,"output":"Found 0 violations\nFound 0 unconnected items\nSaved DRC Report to drc.txt\nPlotted to 'fab/live-F_Cu.gtl'.\nPlotted to 'fab/live-B_Cu.gbl'.\nPlotted to 'fab/live-F_Paste.gtp'.\nPlotted to 'fab/live-F_Silkscreen.gto'.\nPlotted to 'fab/live-F_Mask.gts'.\nPlotted to 'fab/live-B_Mask.gbs'.\nPlotted to 'fab/live-Edge_Cuts.gm1'.\nCreated file 'fab/live.drl'\nDone.\nPlotted to 'layers.pdf'.\nDone.\n0.1 pulse [412.8848, 412.8848, 414.2192, 674.813, 7.1895, 0.1564, 0.0735]\n0.1 step [354.4494, 354.4516, 354.449, 355.8696, 2.5728, 0.3359, 0.1579]\n3 pulse [411.9259, 412.2181, 417.1806, 688.6328, 7.0557, 0.1508, 0.0709]\n3 step [354.1368, 354.2087, 354.2059, 355.7045, 2.5289, 0.3296, 0.1549]\n6 pulse [410.9677, 412.7503, 438.0194, 702.2544, 6.9461, 0.1456, 0.0684]\n6 step [353.7953, 353.9502, 353.9473, 355.5288, 2.5131, 0.3233, 0.152]\n10 pulse [409.7061, 427.4758, 475.1038, 710.1366, 6.8537, 0.1392, 0.0654]\n10 step [353.3117, 353.595, 353.5919, 355.2872, 2.5053, 0.3153, 0.1482]\n20 pulse [406.4381, 474.2201, 551.3901, 710.0127, 6.8185, 0.1278, 0.0587]\n20 step [351.9621, 352.6619, 352.6583, 354.6519, 2.4994, 0.297, 0.1396]\n30 pulse [403.3915, 506.7313, 605.8416, 710.0198, 6.8185, 0.1201, 0.053]\n30 step [350.4178, 351.6783, 351.6743, 353.9815, 2.4974, 0.2808, 0.132]\n"}
```

</details>

### 94. system

<details>
<summary>System prompt</summary>

```
<command_sessions>running 46007 | exited; poll to collect 8277</command_sessions>
```

</details>

### 95. agent

<details>
<summary>Call: exec text(await tools.write_stdin({session_id:46007,chars:''})) await eval(load(''))(`cp surge.cir ori...</summary>

`input`:

```
text(await tools.write_stdin({session_id:46007,chars:''}))
await eval(load(''))(`cp surge.cir orig.cir; sed -i '/^L1/a Rd dm bus 150' surge.cir; .venv/bin/python q.py 2512WGF1500 '150R%202512' ; .venv/bin/python sweep.py`,1)
```

</details>

<details>
<summary>Output: exec (7 lines)</summary>

```
Script completed
Wall time 0.4 seconds
Output:

{"chunk_id":"88a7e0","wall_time_seconds":0.000002645,"exit_code":0,"original_token_count":59,"output":"/app/design/.venv/lib/python3.12/site-packages/cadquery/utils.py:82: FutureWarning: save will be removed in the next release.\n  warn(f\"{f.__name__} will be removed in the next release.\", FutureWarning)\nReadback 55.0 30.0 13.1 247 True\n"}

28648
```

</details>

### 96. system

<details>
<summary>System prompt</summary>

```
<command_sessions>running 28648 | exited; poll to collect 8277</command_sessions>
```

</details>

### 97. agent

<details>
<summary>Call: exec text(await tools.write_stdin({session_id:28648,chars:''}))</summary>

`input`:

```
text(await tools.write_stdin({session_id:28648,chars:''}))
```

</details>

<details>
<summary>Output: exec (5 lines)</summary>

```
Script completed
Wall time 0.1 seconds
Output:

{"chunk_id":"0012e3","wall_time_seconds":0.128935342,"exit_code":0,"original_token_count":332,"output":"150R%202512\n14\nC723425 RC2512JK-07150RL 4002 0.0615 -55℃~+155℃ 150Ω 1W 200V Thick Film Resistor ±100ppm/℃ ±5% 2512 Chip Resistor - Surface Mount RO\nC877742 RC2512FK-07150RL 3941 0.051 -55℃~+155℃ 150Ω 1W 200V Thick Film Resistor ±1% ±100ppm/℃ 2512 Chip Resistor - Surface Mount RO\nC175287 CRH2512F150RE04Z 3893 0.0599 -55℃~+155℃ 150Ω 200V 2W Thick Film Resistor ±1% ±100ppm/℃ 2512 Chip Resistor - Surface Mount RO\n2512WGF1500\n0\n0.1 pulse [412.8803, 412.8805, 412.9222, 674.811, 7.1895, 0.1564, 0.0735]\n0.1 step [354.4494, 354.4516, 354.449, 355.8696, 2.5728, 0.3359, 0.1579]\n3 pulse [411.9134, 412.1613, 412.2018, 688.4361, 7.0564, 0.1508, 0.0709]\n3 step [354.1368, 354.2087, 354.2059, 355.7045, 2.5289, 0.3296, 0.1549]\n6 pulse [410.9485, 412.4115, 419.1438, 701.5565, 6.9489, 0.1456, 0.0684]\n6 step [353.7953, 353.9502, 353.9473, 355.5288, 2.5138, 0.3233, 0.152]\n10 pulse [409.703, 426.6607, 439.3935, 710.1307, 6.859, 0.1392, 0.0654]\n10 step [353.3117, 353.595, 353.5919, 355.2872, 2.5057, 0.3153, 0.1482]\n20 pulse [406.4314, 473.4504, 492.2701, 710.0113, 6.8185, 0.1274, 0.0586]\n20 step [351.9621, 352.6619, 352.6583, 354.6519, 2.4987, 0.297, 0.1396]\n30 pulse [403.3339, 506.6757, 532.4507, 710.1266, 6.8185, 0.1192, 0.053]\n30 step [350.4178, 351.6783, 351.6743, 353.9815, 2.4965, 0.2808, 0.132]\n"}
```

</details>

### 98. system

<details>
<summary>System prompt</summary>

```
<command_sessions>exited; poll to collect 8277</command_sessions>
```

</details>

### 99. agent

The surge sweep showed that high reservoir ESR can make the filter ring enough to threaten the catch diode. I tested a damping resistor across the filter inductor. It brought the simulated peak down from 606 V to 532 V in that stress case, so I’m adding it and rechecking the layout and emissions estimate.

<details>
<summary>Call: exec await eval(load(''))(`sed -i "/^# ROUTE/i chip('R10',30.9,27.45,0,'BUS DM','150R 1% 1W','RC2512FK...</summary>

`input`:

```
await eval(load(''))(`sed -i "/^# ROUTE/i chip('R10',30.9,27.45,0,'BUS DM','150R 1% 1W','RC2512FK-07150RL',877742,'2512')" board.py
sed -i '/^silk(31.1/d' traces
cat >>traces <<'PY'
tr('BUS','L1.2',(24.65,26.2),(25.9,27.45),'R10.1',w=.5)
tr('DM','L1.1',(20.8,25.45),0,(31.75,25.45),(33.85,25.45),0,'R10.2',w=.4)
silk(29.9,24.26,'LIVE 230V',.89)
PY
.venv/bin/python parts.py C877742; .venv/bin/python get.py C877742; bash fab.sh; head -25 drc.txt; .venv/bin/python step.py`,1000)
```

</details>

<details>
<summary>Output: exec (8 lines)</summary>

```
Script completed
Wall time 1.2 seconds
Output:

C877742 RC2512FK-07150RL YAGEO 2580 2512
C877742 https://datasheet.lcsc.com/datasheet/pdf/b426be3ce22c6de3e0c3a2248e49159e.pdf

65610
```

</details>

### 100. system

<details>
<summary>System prompt</summary>

```
<command_sessions>running 65610 | exited; poll to collect 8277</command_sessions>
```

</details>

### 101. agent

<details>
<summary>Call: exec text(await tools.write_stdin({session_id:65610,chars:''}))</summary>

`input`:

```
text(await tools.write_stdin({session_id:65610,chars:''}))
```

</details>

<details>
<summary>Output: exec (5 lines)</summary>

```
Script completed
Wall time 0.0 seconds
Output:

{"chunk_id":"5cb433","wall_time_seconds":0.000002605,"exit_code":0,"original_token_count":276,"output":"Found 0 violations\nFound 0 unconnected items\nSaved DRC Report to drc.txt\nPlotted to 'fab/live-F_Cu.gtl'.\nPlotted to 'fab/live-B_Cu.gbl'.\nPlotted to 'fab/live-F_Paste.gtp'.\nPlotted to 'fab/live-F_Silkscreen.gto'.\nPlotted to 'fab/live-F_Mask.gts'.\nPlotted to 'fab/live-B_Mask.gbs'.\nPlotted to 'fab/live-Edge_Cuts.gm1'.\nCreated file 'fab/live.drl'\nDone.\nPlotted to 'layers.pdf'.\nDone.\n** Drc report for live.kicad_pcb **\n** Created on 2026-12-29T03:37:11 **\n** Report includes: Errors, Warnings **\n\n** Found 0 DRC violations **\n\n** Found 0 unconnected pads **\n\n** Found 0 Footprint errors **\n\n** Ignored checks **\n    - Footprint has no courtyard defined\n    - Track endpoint not centered on via\n    - Tuning profile track geometries\n    - Footprint doesn't match symbol's footprint filters\n    - Footprint component type doesn't match footprint pads\n\n** End of Report **\n/app/design/.venv/lib/python3.12/site-packages/cadquery/utils.py:82: FutureWarning: save will be removed in the next release.\n  warn(f\"{f.__name__} will be removed in the next release.\", FutureWarning)\nReadback 55.0 30.0 13.1 247 True\n"}
```

</details>

### 102. system

<details>
<summary>System prompt</summary>

```
<command_sessions>exited; poll to collect 8277</command_sessions>
```

</details>

### 103. agent

<details>
<summary>Call: exec await eval(load(''))(`cat >model.py &lt;&lt;'PY' import numpy as np,math,csv,itertools, numba as nb # t...</summary>

`input`:

```
await eval(load(''))(`cat >model.py <<'PY'
import numpy as np,math,csv,itertools, numba as nb
# time in us, caps uF, impedance ohm, L in uH. Hybrid peak current and charge approximation.
@nb.njit
def run(vin,ip,l,c,load,esr,vset,r,delay,tail):
 dt=.5; v=i=0.; allow=True; timer=0.; off=270.; old=0.; prev=False; enabled=False
 vmax=0.; vmin=100.; peak=0.; tstart=0.; sw=0.; q=0.; p=0.; rms=0.; tp=0.
 for j in range(200000):
  t=j*dt
  out=max(0.,v+esr*(i-load))
  fb=out>vset
  if fb!=prev: old=t;prev=fb
  if fb and t-old>=delay:allow=False
  if not fb and t-old>=tail:allow=True
  if not tstart and v>=vset-.05:tstart=t
  if allow and t>=timer:
   slope=(vin-v-i*r-6.)/l
   ton=max(.3,(ip-i)/slope)
   ih=i+ton*slope
   # inject area equivalent to on ramp instead of a rectangular full-current on time
   v-=(ih-i)*ton*.5/c
   i=ih
   peak=max(peak,i)
   off=max(18.8,off/1.45) if ton>.5 else min(270.,off*1.45)
   timer=t+off+ton;tp=t+ton
   if t>60000:sw+=1
  if t>=tp:i=max(0.,i-dt*(v+1.03+i*(r+.27))/l)
  v=max(0.,v+dt*(i-load)/c)
  if t>60000:
   rms+=i*i;vmax=max(vmax,out);vmin=min(vmin,out)
 return tstart/1000,vmin,vmax,(vmax-vmin)*1000,peak,sw/40,math.sqrt(rms/80000)
with open('corners.csv','w') as f:
 w=csv.writer(f);w.writerow('Vin Ipk L C load ESR Vset R delay tail startms Vlo Vhi pp_mV peak kHz rms'.split())
 res=[]
 for a in itertools.product([250,365],[.14,.31],[1400,2400],[340,564],[.0025,.024,.056],[.08],[4.82,5.17],[4.,10.],[55.],[85.]):
  z=run(*a);w.writerow([*a,*z]);res.append(z)
 print('corners min/max',np.min(res,axis=0),np.max(res,axis=0))
 for j in [0,20,50]:print(j,run(320,.231,1900,470,j*.001+.0033,.032,4.995,6,25,46))
for v in [207,230,253]:
 for C,R,P in [(6.76,162,.85),(9.4,147,.45)]:
  vc=0.; peak=0.; lo=400.;q=0.
  for t in range(400000):
   i=max(0,(v*2**.5*math.sin(math.pi*t*1e-4)-vc-2)/R)
   vc+= (i-P/max(vc,50))/C
   if t>=380000:lo=min(lo,vc);peak=max(peak,vc);q+=i*i
  print(v,C,R,P,lo,peak,(q/20000)**.5)
for f in [150e3,300e3,500e3,1e6,5e6]:
 w=2j*np.pi*f
 for c,r in [(50e-9,3),(20e-9,10)]:
  za=1/(1/(r+1/(w*9.4e-6))+c*w+1/247)
  zs=25+1/(1/(w*.001)+1/150)
  vd=50*abs(.002*za/247/(1+2*c*w*(zs+za)))
  print(f,c,round(20*math.log10(vd*1e6),2))
PY
.venv/bin/python model.py |tee model.log`)
```

</details>

<details>
<summary>Output: exec (26 lines)</summary>

```
Script completed
Wall time 3.7 seconds
Output:

corners min/max [ 0.          0.32714954  1.04009057 14.01284721  0.14        0.225
  0.01536591] [8.26040000e+01 5.16962242e+00 5.25815808e+00 1.52745534e+03
 3.10000000e-01 3.99000000e+01 1.16744983e-01]
0 (12.783, 4.994674742617779, 5.018720430460317, 24.045687842538577, 0.23100000000000004, 0.6, 0.023930585631300776)
20 (14.3555, 4.992694812936783, 5.014228044502361, 21.53323156557807, 0.23100000000000004, 4.1, 0.06295964534540702)
50 (17.601, 4.98972675930812, 5.007492687516336, 17.765928208216764, 0.23100000000000004, 9.4, 0.09535017487748793)
207 6.76 162 0.85 276.7620496564063 285.0004434476133 0.011671590516516088
207 9.4 147 0.45 283.41673404353077 286.5682431724853 0.0069193550753876105
230 6.76 162 0.85 310.1535817272107 317.5713033736811 0.010836543359061541
230 9.4 147 0.45 316.32981044659454 319.16929090760607 0.0064334192498053215
253 6.76 162 0.85 343.3965780731169 350.1445563073239 0.010137925057034947
253 9.4 147 0.45 349.18127793760794 351.7654654390111 0.006025107031548376
150000.0 5e-08 37.14
150000.0 2e-08 54.98
300000.0 5e-08 30.76
300000.0 2e-08 48.47
500000.0 5e-08 25.79
500000.0 2e-08 43.26
1000000.0 5e-08 17.95
1000000.0 2e-08 34.83
5000000.0 5e-08 -6.78
5000000.0 2e-08 9.21
```

</details>

### 104. agent

<details>
<summary>Call: exec await eval(load(''))(`awk -F, '$11==0' corners.csv|head -12; grep '365,0.14.*0.056' corners.csv|t...</summary>

`input`:

```
await eval(load(''))(`awk -F, '$11==0' corners.csv|head -12; grep '365,0.14.*0.056' corners.csv|tail -7`)
```

</details>

<details>
<summary>Output: exec (19 lines)</summary>

```
Script completed
Wall time 0.0 seconds
Output:

365,0.14,1400,340,0.056,0.08,4.82,4.0,55.0,85.0,0.0,1.9843890962754966,3.5118444355836997,1527.455339308203,0.14000000000000004,21.05,0.08126986836113682
365,0.14,1400,340,0.056,0.08,4.82,10.0,55.0,85.0,0.0,1.0174892445058765,2.1695069021308213,1152.0176576249448,0.14000000000000004,17.0,0.07825843134577903
365,0.14,1400,340,0.056,0.08,5.17,4.0,55.0,85.0,0.0,1.9843890962754966,3.5118444355836997,1527.455339308203,0.14000000000000004,21.05,0.08126986836113682
365,0.14,1400,340,0.056,0.08,5.17,10.0,55.0,85.0,0.0,1.0174892445058765,2.1695069021308213,1152.0176576249448,0.14000000000000004,17.0,0.07825843134577903
365,0.14,1400,564,0.056,0.08,4.82,4.0,55.0,85.0,0.0,1.1890082948456124,2.026114762069703,837.1064672240907,0.14000000000000004,14.9,0.08004863139687735
365,0.14,1400,564,0.056,0.08,4.82,10.0,55.0,85.0,0.0,0.32714953772971256,1.040090570103415,712.9410323737026,0.14000000000000004,13.225,0.07789769236269083
365,0.14,1400,564,0.056,0.08,5.17,4.0,55.0,85.0,0.0,1.1890082948456124,2.026114762069703,837.1064672240907,0.14000000000000004,14.9,0.08004863139687735
365,0.14,1400,564,0.056,0.08,5.17,10.0,55.0,85.0,0.0,0.32714953772971256,1.040090570103415,712.9410323737026,0.14000000000000004,13.225,0.07789769236269083
365,0.14,2400,340,0.056,0.08,4.82,10.0,55.0,85.0,37.701,4.8059178126174364,4.830903674741525,24.985862124088598,0.14000000000000004,20.75,0.07717875089669182
365,0.14,2400,340,0.056,0.08,5.17,4.0,55.0,85.0,40.2025,5.155917774374913,5.181411038615251,25.493264240338043,0.14000000000000004,20.35,0.07755452802964322
365,0.14,2400,340,0.056,0.08,5.17,10.0,55.0,85.0,40.286,5.155917714247957,5.180416723178523,24.499008930566113,0.14000000000000004,21.25,0.07687814138480026
365,0.14,2400,564,0.056,0.08,4.82,4.0,55.0,85.0,62.614,4.560605994322153,4.829129338043249,268.5233437210961,0.14000000000000004,18.525,0.07851750810627518
365,0.14,2400,564,0.056,0.08,4.82,10.0,55.0,85.0,62.4045,4.56916805766238,4.830121796803917,260.9537391415371,0.14000000000000004,21.975,0.07955290618028218
365,0.14,2400,564,0.056,0.08,5.17,4.0,55.0,85.0,66.5935,4.560605994322153,5.180229842889453,619.6238485672998,0.14000000000000004,23.375,0.08349146050419312
365,0.14,2400,564,0.056,0.08,5.17,10.0,55.0,85.0,66.7005,4.56916805766238,5.180664708290095,611.4966506277151,0.14000000000000004,24.725,0.08295849335673916
```

</details>

### 105. agent

<details>
<summary>Call: exec await eval(load(''))(`.venv/bin/python get.py C168153; grep -n '8040\\|152M' C168153.txt|tail -12...</summary>

`input`:

```
await eval(load(''))(`.venv/bin/python get.py C168153; grep -n '8040\\|152M' C168153.txt|tail -12; .venv/bin/python parts.py C168153; sed -i 's/200000/420000/;s/60000/160000/g;s/80000/100000/;s/sw\\/40/sw\\/50/;s/\\[1400,2400\\]/[1400,1600,1750,1900,2100,2400,3000,3600]/' model.py; .venv/bin/python model.py >model.log; head -6 model.log; awk -F, '$5==0.056&&$2==0.14 && $1==365 && $7==5.17&&$4==564{print $3,$8,$11,$12,$14}' corners.csv`)
```

</details>

<details>
<summary>Output: exec (28 lines)</summary>

```
Script completed
Wall time 8.2 seconds
Output:

C168153 https://datasheet.lcsc.com/datasheet/pdf/a0b12ba9dfe6b9e66b6bb852b7c71c03.pdf
C168153 FNR8040S152MT cjiang 960 SMD,8x8mm
corners min/max [ 0.          2.08972348  2.93649567 14.01284587  0.14        0.18
  0.01543063] [1.88651000e+02 5.16962259e+00 5.28253628e+00 1.16888806e+03
 3.10000000e-01 3.16800000e+01 1.16899344e-01]
0 (12.783, 4.994673626250888, 5.018720912344544, 24.047286093655806, 0.23100000000000004, 0.6, 0.023930585954523333)
20 (14.3555, 4.9926947941009665, 5.014228169509635, 21.533375408668398, 0.23100000000000004, 4.12, 0.06311301866949745)
50 (17.601, 4.989726756682467, 5.00749288071686, 17.76612403439337, 0.23100000000000004, 9.44, 0.0955528314391584)
1400 4.0 0.0 3.319980981361648 1168.8880636044896
1400 10.0 0.0 2.089723476188466 846.7721970376667
1600 4.0 133.134 5.161510819594884 19.913424011037684
1600 10.0 140.2045 5.1608977687253415 21.228039719520808
1750 4.0 105.1925 5.1600531298320576 21.515117366503134
1750 10.0 107.8435 5.161510780536639 19.871251038602544
1900 4.0 89.627 5.1602822243714765 18.35559373067408
1900 10.0 90.9055 5.160556724771386 20.82891482750071
2100 4.0 77.232 5.161510771780613 19.016031796751598
2100 10.0 77.6585 5.160248730877756 18.368115307909605
2400 4.0 66.5935 5.159528802347265 20.70046322621799
2400 10.0 66.7005 5.160391941514697 20.271238228090738
3000 4.0 55.841 5.159504987435123 18.249521219535048
3000 10.0 55.9285 5.159314550110138 20.44982953393326
3600 4.0 50.5125 5.159752829337954 16.519949386911925
3600 10.0 50.574 5.159588369186141 18.471597806509976
```

</details>

### 106. agent

<details>
<summary>Call: exec await eval(load(''))(`ls -l C168153*; pdfinfo C168153.pdf |head -18; pdftoppm -f 1 -l 1 -scale-to...</summary>

`input`:

```
await eval(load(''))(`ls -l C168153*; pdfinfo C168153.pdf |head -18; pdftoppm -f 1 -l 1 -scale-to 970 -png -singlefile C168153.pdf /tmp/l 2>/dev/null; sed -i 's/a\\[:3\\]/a[:100]/' q.py; .venv/bin/python q.py '1.5mH%20power%20inductor' '1.2mH%20power%20inductor' |grep -Ei '8x8|10x10|12x12'|head -10`)
await eval(load("i"))("l")
```

</details>

<details>
<summary>Output: exec (36 lines)</summary>

```
Script completed
Wall time 0.6 seconds
Output:

-rw-r--r-- 1 root root 7114545 Dec 29 03:37 C168153.pdf
-rw-r--r-- 1 root root      19 Dec 29 03:37 C168153.txt
Title:           <464E52D28EB8F195F8202831292E706466>
Author:          Administrator
Creator:         PScript5.dll Version 5.2.2
Producer:        3-Heights(TM) PDF Optimization Shell 4.8.25.2 (http://www.pdf-tools.com)
CreationDate:    Fri Mar 22 04:02:05 2019 UTC
ModDate:         Mon Mar 25 03:47:01 2019 UTC
Custom Metadata: no
Metadata Stream: no
Tagged:          no
UserProperties:  no
Suspects:        no
Form:            none
JavaScript:      no
Pages:           19
Encrypted:       no
Page size:       595.22 x 842 pts (A4)
Page rot:        0
File size:       7114545 bytes
C168153 FNR8040S152MT 984 0.1349 1.5mH 270mA 380mA 6.5Ω Magnetic Shielded Inductor ±20% SMD,8x8mm Power Inductors ROHS
C18222134 MNR8065S152MT 804 0.2279 1.5mH 380mA 4.68Ω 500mA ±20% SMD,8x8mm Power Inductors ROHS
C54426031 SNR.1050.TYD152MT00 790 0.2703 SMD,10x10mm Power Inductors ROHS
C5122855 SNR.8040.TYD152M00 775 0.1234 1.5mH 260mA 350mA 6.54Ω ±20% SMD,8x8mm Power Inductors ROHS
C2681912 YNR8065-152M 724 0.4983 1.5mH 3.65Ω 320mA 540mA Magnetic Shielded Inductor ±20% SMD,8x8mm Power Inductors ROHS
C7588855 CR8065A-152M 695 0.2694 1.5mH 3.65Ω 320mA 540mA ±20% SMD,8x8mm Power Inductors ROHS
C168166 FNR8065S152MT 599 0.308 1.5mH 370mA 4.38Ω 600mA Magnetic Shielded Inductor ±20% SMD,8x8mm Power Inductors ROHS
C6463694 7447709152 250 2.5591 1.5mH 2.3Ω 650mA 800mA ±20% SMD,12x12mm Power Inductors ROHS
C718313 YPRH1209-152M 213 0.5065 1.5mH 1.99Ω 560mA Magnetic Shielded Inductor ±20% SMD,12x12mm Power Inductors ROHS
C724305 YNR8040-152M 170 0.184 1.5mH 260mA 320mA 5Ω Magnetic Shielded Inductor ±20% SMD,8x8mm Power Inductors ROHS

[image: images/codex_4305575211c8af2c.png]
```

</details>

### 107. agent

<details>
<summary>Call: exec await eval(load(''))(`.venv/bin/python get.py C168166 C18222134; .venv/bin/python parts.py C16816...</summary>

`input`:

```
await eval(load(''))(`.venv/bin/python get.py C168166 C18222134; .venv/bin/python parts.py C168166 C18222134; grep -iE '8065|152M' C18222134.txt|tail -5; for page in 2 18 19;do pdftoppm -f $page -l $page -scale-to 930 -png -singlefile C168153.pdf /tmp/a$page;done`)
await eval(load('i'))('a2','a19')
```

</details>

<details>
<summary>Output: exec (16 lines)</summary>

```
Script completed
Wall time 2.3 seconds
Output:

C168166 https://datasheet.lcsc.com/datasheet/pdf/a0b12ba9dfe6b9e66b6bb852b7c71c03.pdf
C18222134 https://datasheet.lcsc.com/datasheet/pdf/dd9802e0f984e26d019988d97ff8ce99.pdf
C168166 FNR8065S152MT cjiang 655 SMD,8x8mm
C18222134 MNR8065S152MT MetalLions 740 SMD,8x8mm
MNR8065S472MT        4700              100/1           15.34     0.27         0.20
MNR8065S602MT        6000              100/1           17.81     0.25         0.18
MNR8065S682MT        6800              100/1           23.40     0.21         0.15
MNR8065S103MT        10000             100/1           36.40     0.17         0.11
   MNR8065            16         8.4          8.4        6.8         1.5       12   330     100      13       800

[image: images/codex_c6a975b7d2d2d26d.png]
[image: images/codex_01949eee31cba4b8.png]
```

</details>

### 108. agent

<details>
<summary>Call: exec await eval(load("i"))("a18")</summary>

`input`:

```
await eval(load("i"))("a18")
```

</details>

<details>
<summary>Output: exec (5 lines)</summary>

```
Script completed
Wall time 0.0 seconds
Output:

[image: images/codex_579f2314e49a019b.png]
```

</details>

### 109. agent

<details>
<summary>Call: exec await eval(load(''))(`sed -i "s/'SMNR8040','1mH','SMNR8040-102MT',467163,N/*(('SMNR8040','1mH','S...</summary>

`input`:

```
await eval(load(''))(`sed -i "s/'SMNR8040','1mH','SMNR8040-102MT',467163,N/*(('SMNR8040','1mH','SMNR8040-102MT',467163) if i==1 else ('FNR8065','1m5','FNR8065S152MT',168166)),N/;s/8.3,3.45/8.3,3.45 if i==1 else 5.95/;s/'1m5'/'1.5mH'/" board.py
sed -i 's/1400,1600,1750,1900,2100,2400,3000,3600/1680,2000,2400,3000,3600/;s/\\.14,\\.31/.14,.31/;s/4\\.,10\\./5.,12./;s/\\.231,1900/.225,2900/;s/4.995,6/4.995,7.8/' model.py
bash fab.sh && .venv/bin/python step.py; .venv/bin/python model.py >model.log; head -6 model.log`,1)
```

</details>

<details>
<summary>Output: exec (6 lines)</summary>

```
Script completed
Wall time 0.4 seconds
Output:


97717
```

</details>

### 110. system

<details>
<summary>System prompt</summary>

```
<command_sessions>running 97717 | exited; poll to collect 8277</command_sessions>
```

</details>

### 111. agent

<details>
<summary>Call: exec await eval(load('w'))(['EN 55014-1 limit mains 0.15-0.5 average quasi peak dBuV 66 56 46 230 V ap...</summary>

`input`:

```
await eval(load('w'))(['EN 55014-1 limit mains 0.15-0.5 average quasi peak dBuV 66 56 46 230 V appliances test report','site:ti.com UCC28880 5V 230V Buck 50mA minimum inductance EVM'])
```

</details>

<details>
<summary>Output: exec (5 lines)</summary>

```
Script completed
Wall time 1.7 seconds
Output:

"untitled (https://www.nirey.com.tw/wp-content/uploads/2019/06/C1S1802078-E180078-Nirey-KE-500-180307-EN-55014-1-2-Category-I-AC.pdf#page=13)\nciteturn4search12 [wordlim: 200] Published: 8.8 years ago; Crawled: last month; | Frequency range (MHz) | At mains terminals: dB(μV) Quasi-peak | At mains terminals: dB(μV) Average* | At load terminals and at additional terminals: dB(μV) Quasi-peak | At load terminals and at additional terminals: dB(μV) Average* | ...\n| 0.15 to 0.50 | Decreasing linearly with the logarithm of the frequency from: 66 to 56 | Decreasing linearly with the logarithm of the frequency from: 59 to 46 | 80 | 70 |\n| 0.50 to 5 | 56 | 46 | 74 | 64 | ...\n* If the limit for the measurement with the average detector is met when using a receiver with a quasi-peak detector, the equipment under test shall be deemed to meet both limits and the measurement using the receiver with an average detector need not to be carried out. ...\nThe measurement procedure specified in EN 55014-1 was used. ...\n● Setup the resolution bandwidth of the test receiver at 9kHz (while testing within 0.15 to 30MHz). ...\nAll of the current-carrying conductors of each of the EUT power cords, except the ground conductor, must be measured over the specified frequency range.\n--------------------------------------------------------------------------------\nMicrosoft Word - GZEM121100506201 (https://media.adeo.com/media/1380270/media.pdf#page=11)\nciteturn4search13 [wordlim: 200] Published: 14.0 years ago; Crawled: last month; **Test Method:** EN 55014-1 ...\nQuasi-Peak or (and) Average for final measurement ...\n| Frequency range (MHz) | At mains terminals: Quasi-peak (dB (µV)) | At mains terminals: Average (dB (µV)) | ...\n| 0.15 to 0.50 | 66 to 56 | 59 to 46 | ...\n| 5 to 30 | 60 | 50 | ...\nA pre-test was performed on the EUT in motor running mode with maximum, middle & minimum speed, anion and swing on in order to find the worst case. ...\nA pre-test at 160KHz shall be made o [... 1800 more characters]
```

</details>

### 112. agent

<details>
<summary>Call: exec text(await tools.write_stdin({session_id:97717,chars:''}))</summary>

`input`:

```
text(await tools.write_stdin({session_id:97717,chars:''}))
```

</details>

<details>
<summary>Output: exec (5 lines)</summary>

```
Script completed
Wall time 1.5 seconds
Output:

{"chunk_id":"70f883","wall_time_seconds":1.489445582,"exit_code":0,"original_token_count":294,"output":"Found 0 violations\nFound 0 unconnected items\nSaved DRC Report to drc.txt\nPlotted to 'fab/live-F_Cu.gtl'.\nPlotted to 'fab/live-B_Cu.gbl'.\nPlotted to 'fab/live-F_Paste.gtp'.\nPlotted to 'fab/live-F_Silkscreen.gto'.\nPlotted to 'fab/live-F_Mask.gts'.\nPlotted to 'fab/live-B_Mask.gbs'.\nPlotted to 'fab/live-Edge_Cuts.gm1'.\nCreated file 'fab/live.drl'\nDone.\nPlotted to 'layers.pdf'.\nDone.\n/app/design/.venv/lib/python3.12/site-packages/cadquery/utils.py:82: FutureWarning: save will be removed in the next release.\n  warn(f\"{f.__name__} will be removed in the next release.\", FutureWarning)\nReadback 55.0 30.0 13.1 247 True\ncorners min/max [ 5.6605      4.80501268  4.82547923 14.44604281  0.14        0.18\n  0.01540298] [1.19585000e+02 5.16962177e+00 5.28050014e+00 1.14581364e+02\n 3.10000000e-01 2.83800000e+01 1.16822642e-01]\n0 (12.165, 4.994673868206885, 5.0252924301007535, 30.6185618938688, 0.22500000000000003, 0.44, 0.023053283977177215)\n20 (13.5745, 4.992695354314431, 5.018810993633591, 26.115639319160167, 0.22500000000000003, 3.28, 0.06236109075118493)\n50 (16.433, 4.989726861153454, 5.011006313072561, 21.279451919106407, 0.22500000000000003, 7.36, 0.09431414716369856)\n"}
```

</details>

### 113. system

<details>
<summary>System prompt</summary>

```
<command_sessions>exited; poll to collect 8277</command_sessions>
```

</details>

### 114. agent

<details>
<summary>Call: exec await eval(load(''))(`cat model.log; grep -A8 '^ *2512\\|^ *RC2512' C877742.txt|head -18; sed -n ...</summary>

`input`:

```
await eval(load(''))(`cat model.log; grep -A8 '^ *2512\\|^ *RC2512' C877742.txt|head -18; sed -n '142,160p' C119091.txt; grep 'L2\\|R10' ../output/bom.csv; ls -l ../output; unzip -l ../output/gerbers.zip`)
```

</details>

<details>
<summary>Output: exec (85 lines)</summary>

```
Script completed
Wall time 0.0 seconds
Output:

corners min/max [ 5.6605      4.80501268  4.82547923 14.44604281  0.14        0.18
  0.01540298] [1.19585000e+02 5.16962177e+00 5.28050014e+00 1.14581364e+02
 3.10000000e-01 2.83800000e+01 1.16822642e-01]
0 (12.165, 4.994673868206885, 5.0252924301007535, 30.6185618938688, 0.22500000000000003, 0.44, 0.023053283977177215)
20 (13.5745, 4.992695354314431, 5.018810993633591, 26.115639319160167, 0.22500000000000003, 3.28, 0.06236109075118493)
50 (16.433, 4.989726861153454, 5.011006313072561, 21.279451919106407, 0.22500000000000003, 7.36, 0.09431414716369856)
207 6.76 162 0.85 400.0 0.0 0.0
207 9.4 147 0.45 400.0 0.0 0.0
230 6.76 162 0.85 400.0 0.0 0.0
230 9.4 147 0.45 400.0 0.0 0.0
253 6.76 162 0.85 400.0 0.0 0.0
253 9.4 147 0.45 400.0 0.0 0.0
150000.0 5e-08 37.14
150000.0 2e-08 54.98
300000.0 5e-08 30.76
300000.0 2e-08 48.47
500000.0 5e-08 25.79
500000.0 2e-08 43.26
1000000.0 5e-08 17.95
1000000.0 2e-08 34.83
5000000.0 5e-08 -6.78
5000000.0 2e-08 9.21
RC2512                            6.35± 0.10          3.10± 0.15                0.55± 0.10                  0.60± 0.20                       0.60± 0.20


ELECTRICAL CHARACTERISTICS
  Table 2
CHARAC-          POWER        OPERATING     MAXIMUM    MAXIMUM     DIELECTRIC                   RESISTANCE         TEMPERATURE                  JUMPER
TERISTICS                   TEMPERATURE     WORKING   OVERLOAD WITHSTANDING                          RANGE          COEFFICIENT                CRITERIA
                                  RANGE     VOLTAGE    VOLTAGE       VOLTAGE
                                                                                                     5% (E24)        10Ω≦R<100Ω Rated Current
--
RC2512                                                                               10Ω≦R≦1MΩ              ± 200ppm°C
                                                                                      Jumper<50mΩ

                                                                                         5% (E24)         1Ω≦R≦1MΩ
                                                                                      1Ω≦R≦1MΩ              ± 200ppm°C
                     2W   -55℃ to 155℃      200V        400V             500V
                                                                                       1% (E24/E96)
                                                                                      1Ω≦R≦1MΩ

                       Terminal Capacitance        Ct        —      30      250   pF   V=0, f=1KHz

                       Collector Dark Current     ICEO       —      —       100   nA   VCE=20V, IF=0

                       Collector-Emitter                                               IC=0.1mA
                                                 BVCEO       35     —       —     V
       OUTPUT          Breakdown Voltage                                               IF=0

                       Emitter-Collector                                               IE=10A
                                                 BVECO        6     —       —     V
                       Breakdown Voltage                                               IF=0

                       Collector Current           IC        2.5    —       30    mA
                                                                                       IF=5mA
                                                                                       VCE=5V
                    *1 Current Transfer Ratio    CTR         50     —       600   %

                       Collector-Emitter                                               IF=20mA
L2,1.5mH,FNR8065S152MT,C168166,FNR8065,no
R10,150R 1% 1W,RC2512FK-07150RL,C877742,2512,no
total 4904
-rw-r--r-- 1 root root 4986573 Dec 29 03:38 assembly.step
-rw-r--r-- 1 root root    5406 Dec 29 03:38 bodies.csv
-rw-r--r-- 1 root root    1514 Dec 29 03:38 bom.csv
-rw-r--r-- 1 root root     732 Dec 29 03:38 cpl.csv
-rw-r--r-- 1 root root   10818 Dec 29 03:38 gerbers.zip
-rw-r--r-- 1 root root    1955 Dec 29 03:38 netlist.csv
Archive:  ../output/gerbers.zip
  Length      Date    Time    Name
---------  ---------- -----   ----
      690  2026-12-29 03:38   live.drl
     3718  2026-12-29 03:38   live-B_Cu.gbl
      676  2026-12-29 03:38   live-B_Mask.gbs
      649  2026-12-29 03:38   live-Edge_Cuts.gm1
    12834  2026-12-29 03:38   live-F_Cu.gtl
     5565  2026-12-29 03:38   live-F_Mask.gts
     3434  2026-12-29 03:38   live-F_Paste.gtp
     8909  2026-12-29 03:38   live-F_Silkscreen.gto
---------                     -------
    36475                     8 files
```

</details>

### 115. agent

<details>
<summary>Call: exec await eval(load(''))(`cat model.py`)</summary>

`input`:

```
await eval(load(''))(`cat model.py`)
```

</details>

<details>
<summary>Output: exec (56 lines)</summary>

```
Script completed
Wall time 0.0 seconds
Output:

import numpy as np,math,csv,itertools, numba as nb
# time in us, caps uF, impedance ohm, L in uH. Hybrid peak current and charge approximation.
@nb.njit
def run(vin,ip,l,c,load,esr,vset,r,delay,tail):
 dt=.5; v=i=0.; allow=True; timer=0.; off=270.; old=0.; prev=False; enabled=False
 vmax=0.; vmin=100.; peak=0.; tstart=0.; sw=0.; q=0.; p=0.; rms=0.; tp=0.
 for j in range(420000):
  t=j*dt
  out=max(0.,v+esr*(i-load))
  fb=out>vset
  if fb!=prev: old=t;prev=fb
  if fb and t-old>=delay:allow=False
  if not fb and t-old>=tail:allow=True
  if not tstart and v>=vset-.05:tstart=t
  if allow and t>=timer:
   slope=(vin-v-i*r-6.)/l
   ton=max(.3,(ip-i)/slope)
   ih=i+ton*slope
   # inject area equivalent to on ramp instead of a rectangular full-current on time
   v-=(ih-i)*ton*.5/c
   i=ih
   peak=max(peak,i)
   off=max(18.8,off/1.45) if ton>.5 else min(270.,off*1.45)
   timer=t+off+ton;tp=t+ton
   if t>160000:sw+=1
  if t>=tp:i=max(0.,i-dt*(v+1.03+i*(r+.27))/l)
  v=max(0.,v+dt*(i-load)/c)
  if t>160000:
   rms+=i*i;vmax=max(vmax,out);vmin=min(vmin,out)
 return tstart/1000,vmin,vmax,(vmax-vmin)*1000,peak,sw/50,math.sqrt(rms/100000)
with open('corners.csv','w') as f:
 w=csv.writer(f);w.writerow('Vin Ipk L C load ESR Vset R delay tail startms Vlo Vhi pp_mV peak kHz rms'.split())
 res=[]
 for a in itertools.product([250,365],[.14,.31],[1680,2000,2400,3000,3600],[340,564],[.0025,.024,.056],[.08],[4.82,5.17],[5.,12.],[55.],[85.]):
  z=run(*a);w.writerow([*a,*z]);res.append(z)
 print('corners min/max',np.min(res,axis=0),np.max(res,axis=0))
 for j in [0,20,50]:print(j,run(320,.225,2900,470,j*.001+.0033,.032,4.995,7.8,25,46))
for v in [207,230,253]:
 for C,R,P in [(6.76,162,.85),(9.4,147,.45)]:
  vc=0.; peak=0.; lo=400.;q=0.
  for t in range(400000):
   i=max(0,(v*2**.5*math.sin(math.pi*t*1e-4)-vc-2)/R)
   vc+= (i-P/max(vc,50))/C
   if t>=3100000:lo=min(lo,vc);peak=max(peak,vc);q+=i*i
  print(v,C,R,P,lo,peak,(q/20000)**.5)
for f in [150e3,300e3,500e3,1e6,5e6]:
 w=2j*np.pi*f
 for c,r in [(50e-9,3),(20e-9,10)]:
  za=1/(1/(r+1/(w*9.4e-6))+c*w+1/247)
  zs=25+1/(1/(w*.001)+1/150)
  vd=50*abs(.002*za/247/(1+2*c*w*(zs+za)))
  print(f,c,round(20*math.log10(vd*1e6),2))
```

</details>

### 116. agent

<details>
<summary>Call: exec await eval(load(''))(`sed -i "s/3100000/380000/g;s/4.82,5.17/4.80,5.20/g;s/\\.0025,.024,.056/.001...</summary>

`input`:

```
await eval(load(''))(`sed -i "s/3100000/380000/g;s/4.82,5.17/4.80,5.20/g;s/\\.0025,.024,.056/.001,.004,.024,.056,.060/;s/\\[250,365\\]/[250,320,365]/;s/\\[.14,.31\\]/[.14,.22,.31]/" model.py
.venv/bin/python model.py >model.log; head -12 model.log`,10)
```

</details>

<details>
<summary>Output: exec (6 lines)</summary>

```
Script completed
Wall time 0.5 seconds
Output:


78183
```

</details>

### 117. system

<details>
<summary>System prompt</summary>

```
<command_sessions>running 78183 | exited; poll to collect 8277</command_sessions>
```

</details>

### 118. agent

<details>
<summary>Call: exec await eval(load(''))(`cat > verify.py &lt;&lt;'PY' import json,csv,re,zipfile,os from collections impor...</summary>

`input`:

```
await eval(load(''))(`cat > verify.py <<'PY'
import json,csv,re,zipfile,os
from collections import Counter
from itertools import combinations
from board import geom,req,parts,pads,out,table
def rows(a):return list(csv.DictReader(open(out+a+'.csv')))
def maprefs(name,key='ref'):return {q[key] for q in rows(name)}
with zipfile.ZipFile(out+'gerbers.zip') as z:
 assert len(z.namelist())==8 and z.testzip()==None
 gt=z.read('live-F_Cu.gtl').decode()
 parsed={(r,p):(n,int(x)*1e-6,int(y)*1e-6)for r,p,n,x,y in re.findall(r'%TO.P,(\\w+),(\\w+)\\*%\\s*%TO.N,(\\w+)\\*%\\s*X(\\d+)Y(\\d+)D03\\*',gt)}
 assert len(parsed)==len(rows('netlist'))==len(pads),(len(parsed),len(pads))
 for q in rows('netlist'):
  n,x,y=parsed[q['ref'],q['pin']]
  assert max(abs(x-float(q['x_mm'])),abs(y-float(q['y_mm'])))<.00001 and n==q['net']
 print(len(pads),'pad/net records match X2 Gerber')
assert maprefs('bom')==maprefs('bodies')==maprefs('cpl','Designator')==set(parts)-{'J1','J2','J3','J4'}
print(len(maprefs('bom')),'components /',len(rows('bodies')),'solids')
vs=[
('L',-358,358,'mains'),('AC',-358,358,'mains'),('LIM',-358,358,'mains'),('MID',-358,358,'mains'),
('RAW',338,358,'steady'),('DM',324,370,'steady'),('BUS',310,378,'steady'),
('N',0,0,'steady'),('V5',4.5,5.5,'steady'),('SW',-10,410,'switching'),('LX',-6,255,'switching'),
('VDD',-6,416,'switching'),('COL',-10,416,'switching'),('FB',-10,414,'switching'),
('LED',0,5.5,'steady'),('K',0,5.5,'steady'),('SENSE',2.1,2.9,'steady'),('AN',4.5,5.5,'steady'),('G',0,.2,'steady'),('Z',0,.25,'steady')]
assert set(x[0] for x in vs)=={n for n,x,y in parsed.values()}
table('voltages','net min_v max_v kind',vs)
json.dump(dict(topology='Non-isolated high-side buck with half-wave rectification',line='L',neutral='N',output='V5',fuse='F1',thickness_mm=1.6,tools=['KiCad 10.0.9','pcbnew 10.0.9','ngspice 42','CadQuery 2.8.0','Python 3.12.3']),open(out+'design.json','w'),indent=2)
for lim in [.17,.51,.69,.88,1.5]:
 ds=[]
 for (r,n,g,z,Z,t),(s,m,h,u,U,v) in combinations(geom,2):
  if not n or not m or n==m or req(n,m)!=lim:continue
  d=(g.distance(h)**2+max(0,z-U,u-Z)**2)**.5
  ds.append((d,r,n,s,m))
 print(lim,min(ds));assert min(ds)[0]>=lim-1e-5
PY
.venv/bin/python verify.py; cat model.log|head -12; .venv/bin/python -c "import reportlab;print(reportlab.Version)"`)
```

</details>

<details>
<summary>Output: exec (22 lines)</summary>

```
Script completed
Wall time 1.0 seconds
Output:

Traceback (most recent call last):
  File "/app/design/verify.py", line 11, in <module>
    assert len(parsed)==len(rows('netlist'))==len(pads),(len(parsed),len(pads))
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: (76, 79)
corners min/max [5.60850000e+00 4.78322273e+00 4.80550837e+00 1.44538932e+01
 1.40000000e-01 6.00000000e-02 9.34633265e-03] [1.46242000e+02 5.19984923e+00 5.31160868e+00 1.15842610e+02
 3.10000000e-01 3.05600000e+01 1.20878518e-01]
0 (12.165, 4.994673868206885, 5.0252924301007535, 30.6185618938688, 0.22500000000000003, 0.44, 0.023053283977177215)
20 (13.5745, 4.992695354314431, 5.018810993633591, 26.115639319160167, 0.22500000000000003, 3.28, 0.06236109075118493)
50 (16.433, 4.989726861153454, 5.011006313072561, 21.279451919106407, 0.22500000000000003, 7.36, 0.09431414716369856)
207 6.76 162 0.85 276.7620496564063 285.0004434476133 0.011671590516516088
207 9.4 147 0.45 283.41673404353077 286.5682431724853 0.0069193550753876105
230 6.76 162 0.85 310.1535817272107 317.5713033736811 0.010836543359061541
230 9.4 147 0.45 316.32981044659454 319.16929090760607 0.0064334192498053215
253 6.76 162 0.85 343.3965780731169 350.1445563073239 0.010137925057034947
253 9.4 147 0.45 349.18127793760794 351.7654654390111 0.006025107031548376
5.2.0
```

</details>

### 119. system

<details>
<summary>System prompt</summary>

```
<command_sessions>exited; poll to collect 8277 78183</command_sessions>
```

</details>

### 120. agent

<details>
<summary>Call: exec await eval(load(''))(`grep -A2 'TO.P,U1' fab/live-F_Cu.gtl; grep -c 'TO.P' fab/live-F_Cu.gtl; gre...</summary>

`input`:

```
await eval(load(''))(`grep -A2 'TO.P,U1' fab/live-F_Cu.gtl; grep -c 'TO.P' fab/live-F_Cu.gtl; grep -A1 'TO.P' fab/live-F_Cu.gtl|grep '^X'`)
```

</details>

<details>
<summary>Output: exec (27 lines)</summary>

```
Script completed
Wall time 0.0 seconds
Output:

%TO.P,U1,1*%
%TO.N,SW*%
X34700000Y13645000D03*
%TO.P,U1,2*%
X34700000Y14915000D03*
%TO.P,U1,3*%
%TO.N,FB*%
X34700000Y16185000D03*
%TO.P,U1,4*%
%TO.N,VDD*%
X34700000Y17455000D03*
%TO.P,U1,5*%
%TO.N,BUS*%
X29300000Y17455000D03*
%TO.P,U1,6*%
X29300000Y16185000D03*
%TO.P,U1,8*%
X29300000Y13645000D03*
%TD*%
79
X34700000Y14915000D03*
X29300000Y16185000D03*
X29300000Y13645000D03*
```

</details>

### 121. agent

<details>
<summary>Call: exec await eval(load(''))(`sed -i '/^ parsed=/c\\ parsed={}\\n for l in gt.splitlines():\\n if l.start...</summary>

`input`:

```
await eval(load(''))(`sed -i '/^ parsed=/c\\ parsed={}\\n for l in gt.splitlines():\\n  if l.startswith("%TO.P,"):r,p=l[6:-2].split(",")\\n  if l.startswith("%TO.N,"):n=l[6:-2]\\n  if l.startswith("%TD"):r=None\\n  if l.startswith("X") and "D03" in l and r:\\n   x,y=map(int,l[1:-4].split("Y"));parsed[r,p]=(n,x*1e-6,y*1e-6);r=None' verify.py
.venv/bin/python verify.py; head -5 ../output/netlist.csv; grep 'U1' ../output/bodies.csv`)
```

</details>

<details>
<summary>Output: exec (24 lines)</summary>

```
Script completed
Wall time 1.3 seconds
Output:

79 pad/net records match X2 Gerber
33 components / 111 solids
0.17 (0.23000000000000043, 'R6', 'SENSE', 'wire', 'N')
0.51 (0.7913397341588156, 'wire', 'N', 'wire', 'SW')
0.69 (0.8538829052071361, 'via', 'FB', 'via', 'DM')
0.88 (1.0500000000000007, 'RV1', 'AC', 'F3', 'DM')
1.5 (2.5, 'J1', 'L', 'J2', 'N')
ref,pin,net,x_mm,y_mm,side
C1,1,RAW,10.95,6.0,top
C1,2,N,2.15,6.0,top
C2,1,RAW,24.95,6.0,top
C2,2,N,16.15,6.0,top
U1,box,30.01,13.05,0.15,3.98,5,1.6,,insulating,
U1,box,33.98,13.39,0,1.12,0.51,0.95,,metal,SW
U1,box,33.98,14.66,0,1.12,0.51,0.95,,metal,SW
U1,box,33.98,15.93,0,1.12,0.51,0.95,,metal,FB
U1,box,33.98,17.2,0,1.12,0.51,0.95,,metal,VDD
U1,box,28.9,17.2,0,1.12,0.51,0.95,,metal,BUS
U1,box,28.9,15.93,0,1.12,0.51,0.95,,metal,BUS
U1,box,28.9,13.39,0,1.12,0.51,0.95,,metal,BUS
```

</details>

### 122. agent

The startup sweep exposed a high-line, full-load case where the first inductor choice fell short. I increased the total buck inductance to 3 mH. The revised model starts in all 720 cases and predicts up to 116 mV peak-to-peak ripple. All 79 pad coordinates and net names also match the Gerbers.

<details>
<summary>Call: exec await eval(load(''))(`wc -l corners.csv; cat ../output/netlist.csv; head -13 ../output/bom.csv`)</summary>

`input`:

```
await eval(load(''))(`wc -l corners.csv; cat ../output/netlist.csv; head -13 ../output/bom.csv`)
```

</details>

<details>
<summary>Output: exec (98 lines)</summary>

```
Script completed
Wall time 0.0 seconds
Output:

1801 corners.csv
ref,pin,net,x_mm,y_mm,side
C1,1,RAW,10.95,6.0,top
C1,2,N,2.15,6.0,top
C2,1,RAW,24.95,6.0,top
C2,2,N,16.15,6.0,top
C3,1,N,29.1,2.72,top
C3,2,RAW,29.1,5.68,top
C4,1,N,27.55,10.87,top
C4,2,BUS,27.55,13.83,top
C5,1,BUS,28.22,20.7,top
C5,2,N,31.18,20.7,top
C6,1,SW,37.25,15.54,top
C6,2,VDD,37.25,17.16,top
C7,1,SW,39.0,14.74,top
C7,2,FB,39.0,16.36,top
C8,1,V5,52.1,13.55,top
C8,2,N,46.4,13.55,top
D1,1,MID,17.55,14.5,top
D1,2,LIM,13.45,14.5,top
D2,1,RAW,24.45,14.5,top
D2,2,MID,20.35,14.5,top
D3,1,SW,34.05,11.15,top
D3,2,N,29.95,11.15,top
D4,1,V5,36.8,11.45,top
D4,2,Z,40.2,11.45,top
F1,1,L,6.05,27.4,top
F1,2,AC,13.95,27.4,top
F2,1,AC,2.45,14.5,top
F2,2,LIM,10.35,14.5,top
F3,1,RAW,23.9,18.75,top
F3,2,DM,16.0,18.75,top
J1,1,L,2.0,27.4,through
J2,1,N,2.0,22.4,through
J3,1,V5,53.0,3.0,through
J4,1,N,53.0,8.0,through
L1,1,DM,18.65,25.45,top
L1,2,BUS,24.65,25.45,top
L2,1,SW,33.0,4.9,top
L2,2,LX,39.0,4.9,top
L3,1,LX,42.0,4.9,top
L3,2,V5,48.0,4.9,top
Q1,1,N,48.72,20.2,top
Q1,2,AN,51.0,26.3,top
Q1,3,G,53.28,20.2,top
R1,1,VDD,33.3,19.79,top
R1,2,COL,33.3,21.41,top
R10,1,BUS,27.95,27.45,top
R10,2,DM,33.85,27.45,top
R2,1,SW,40.6,14.74,top
R2,2,FB,40.6,16.36,top
R3,1,LED,41.89,19.15,top
R3,2,V5,43.51,19.15,top
R4,1,LED,42.58,21.14,top
R4,2,K,42.58,22.76,top
R5,1,SENSE,40.89,26.35,top
R5,2,V5,42.51,26.35,top
R6,1,SENSE,40.89,28.45,top
R6,2,N,42.51,28.45,top
R7,1,V5,45.48,22.65,top
R7,2,AN,45.48,28.55,top
R8,1,Z,41.89,11.45,top
R8,2,G,43.51,11.45,top
R9,1,G,43.51,13.08,top
R9,2,N,41.89,13.08,top
RV1,1,N,3.85,20.2,top
RV1,2,AC,11.85,20.2,top
U1,1,SW,34.7,13.645,top
U1,2,SW,34.7,14.915,top
U1,3,FB,34.7,16.185,top
U1,4,VDD,34.7,17.455,top
U1,5,BUS,29.3,17.455,top
U1,6,BUS,29.3,16.185,top
U1,8,BUS,29.3,13.645,top
U2,1,LED,41.5,20.58,top
U2,2,K,41.5,23.12,top
U2,3,FB,35.3,23.12,top
U2,4,COL,35.3,20.58,top
U3,1,K,37.8,26.4,top
U3,2,SENSE,39.7,26.4,top
U3,3,N,38.75,28.6,top
ref,value,mpn,lcsc,footprint,hand_formed
F1,100R fusible 1W,RXF-1WS-100R-J-0309,C46656396,MELF-0309,no
RV1,275VAC,SMDMOV3225K431KL,C50396504,MOV3225,no
F2,47R fusible 1W,RXF-1WS-47R-J-0309,C46656395,MELF-0309,no
D1,1200V 1A,STTH112A,C131297,SMA,no
D2,1200V 1A,STTH112A,C131297,SMA,no
C1,4u7 450V,JVL450V4R7M10X10,C53446705,V10x10.5,no
C2,4u7 450V,JVL450V4R7M10X10,C53446705,V10x10.5,no
F3,22R fusible 1W,RXF-1WS-22R-J-0309,C46656393,MELF-0309,no
L1,1mH,SMNR8040-102MT,C467163,SMNR8040,no
C3,100n 630V,FM32X104K631EGG,C692295,1210,no
C4,100n 630V,FM32X104K631EGG,C692295,1210,no
C5,100n 630V,FM32X104K631EGG,C692295,1210,no
```

</details>

### 123. agent

<details>
<summary>Call: exec await eval(load(''))(`cat >drawing.py &lt;&lt;'PY' from reportlab.pdfgen import canvas from reportlab.l...</summary>

`input`:

```
await eval(load(''))(`cat >drawing.py <<'PY'
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor as col
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import pymupdf as fitz,json,csv,math
for tag,name in [('R','DejaVuSans'),('B','DejaVuSans-Bold'),('M','DejaVuSansMono')]:
 pdfmetrics.registerFont(TTFont(tag,'/usr/share/fonts/truetype/dejavu/'+name+'.ttf'))
ink='#162e44'; teal='#036765';blue='#144a89';red='#a83518';gray='#445c70';fade='#e9f1f2'; white='#ffffff'
def sheet(name,w,h):
 global c,H
 H=h;c=canvas.Canvas(name,pagesize=(w,h));c.setTitle('N5   /   '+name.split('/')[-1].split('.')[0].capitalize());c.setLineCap(1)
def l(*xy,cl=ink,w=1.35):
 c.setStrokeColor(col(cl));c.setLineWidth(w)
 for i in range(0,len(xy)-2,2):c.line(xy[i],H-xy[i+1],xy[i+2],H-xy[i+3])
def rect(x,y,w,h,bg=white,bd=ink):
 c.setStrokeColor(col(bd));c.setFillColor(col(bg));c.setLineWidth(1);c.rect(x,H-y-h,w,h,stroke=1,fill=1)
def t(x,y,s,sz=10,font='R',cl=ink,al='c'):
 c.setFillColor(col(cl));c.setFont(font,sz);{'c':c.drawCentredString,'l':c.drawString,'r':c.drawRightString}[al](x,H-y,str(s))
def dot(x,y,r=2.55,fill=ink):
 c.setFillColor(col(fill));c.setStrokeColor(col(ink));c.setLineWidth(1.25);c.circle(x,H-y,r,stroke=1,fill=1)
def section(y,s):
 t(34,y,s,13,'B',teal,'l');l(34,y+9,1156,y+9,cl='#aec7cd',w=.7)
def label(x,y,s):t(x,y,s,10,'B',blue)
def rh(x,y,s,fu=False):
 rect(x-19,y-5,38,10)
 if fu:l(x-19,y,x+19,y,w=.8)
 t(x,y-12,s,10,'B')
def rv(x,y,s,side=1):
 rect(x-5,y-15,10,30)
 t(x+side*11,y+3,s,10,'B',al=('l' if side>0 else 'r'))
def ind(x,y,s):
 rect(x-24,y-9,48,10,white,white);c.setLineWidth(1.5);c.setStrokeColor(col(ink))
 for i in range(4):c.arc(x-24+i*12,H-y-6,x-12+i*12,H-y+6,0,180)
 t(x,y-13,s,10,'B')
def dh(x,y,s):
 rect(x-9,y-10,18,20,white,white);l(x-9,y-8,x-9,y+8,x+8,y,x-9,y-8);l(x+8,y-9,x+8,y+9,w=2)
 t(x,y-16,s,10,'B')
def dv(x,y,s,down=True,z=False,side=1):
 a=1 if down else -1;rect(x-9,y-9,18,18,white,white)
 l(x,y-a*9,x-8,y-a*9,x+8,y-a*9,x,y+a*8,x-8,y-a*9)
 l(x-9,y+a*8,x+9,y+a*8,w=2)
 if z:l(x-9,y+a*8,x-12,y+a*12);l(x+9,y+a*8,x+12,y+a*4)
 t(x+side*16,y+2,s,10,'B',al='l' if side>0 else 'r')
def cap(x,y,s,polar=False,side=1):
 rect(x-10,y-3,20,6,white,white)
 for a in [-3,3]:l(x-11,y+a,x+11,y+a,w=2)
 if polar:t(x-10,y-9,'+',10,'B')
 for j,row in enumerate(s.split('|')):t(x+side*15,y+12*j,row,10,'B' if not j else 'R',al='l' if side>0 else 'r')
def term(x,y,s,side):
 dot(x,y,4,white);t(x+side*10,y+4,s,11,'B',al='l' if side==1 else 'r')
def schematic():
 sheet('../output/schematic.pdf',1190,842)
 t(34,38,'N5    /    230 V AC to 5 V, 50 mA',21,'B',ink,'l');t(1156,35,'DANGER     ALL NODES LIVE     /     0 V IS MAINS NEUTRAL',13,'B',red,'r')
 section(73,'01    Line protection, half-wave rectifier and damped differential filter')
 l(77,148,1120,148);l(77,241,1120,241);term(77,148,'J1  L',-1);term(77,241,'J2  N',-1)
 rh(133,148,'F1   100 Ω',True);rh(287,148,'F2   47 Ω',True)
 l(208,148,208,241);rv(208,194,'RV1   275 Vac');l(196,211,219,178,225,178)
 t(219,213,'MOV',9,'R',gray,'l')
 dh(374,148,'D1');dh(453,148,'D2');t(414,180,'2 × STTH112A',10)
 for x,s in [(208,'AC'),(330,'LIM'),(414,'MID'),(552,'RAW'),(792,'DM'),(1111,'BUS')]:label(x,141,s)
 for x,s in [(514,'C1|4µ7 450 V'),(600,'C2|4µ7 450 V'),(685,'C3|100n 630 V'),(934,'C4|100n 630 V'),(1029,'C5|100n 630 V')]:
  l(x,148,x,241);cap(x,192,s,x<650)
  for y in [148,241]:dot(x,y)
 for y in [148,241]:dot(208,y)
 rh(762,148,'F3   22 Ω',True);ind(854,148,'L1   1 mH');l(809,148,809,205,899,205,899,148);rh(854,205,'R10   150 Ω')
 for x in [809,899]:dot(x,148)
 label(1114,233,'N')
 t(379,111,'F1, F2, F3    /    1 W fusible wirewound',10,'R',gray)
 section(282,'02    Floating high-side buck, output reservoir and independent SCR crowbar')
 rect(175,353,178,128,'#eff5f7')
 for y,s,n in [(376,'VDD   4','VDD'),(420,'FB      3','FB')]:
  l(133,y,175,y);label(131,y-6,n);t(183,y+4,s,10,'R',ink,'l')
 for y,s in [(373,'8    DRAIN'),(397,'5    HVIN'),(419,'6    NC'),(460,'1, 2   GND')]:
  t(345,y+3,s,10,'R',ink,'r');l(353,y,385,y)
 l(385,419,385,325);label(385,319,'BUS');dot(385,397);dot(385,373)
 t(223,450,'U1',12,'B');t(223,466,'UCC28880DR',10,'B')
 l(385,460,427,460,427,354,747,354);label(427,343,'SW')
 l(478,354,478,493,747,493);dv(478,426,'D3',False);dot(478,354)
 t(495,445,'STTH1R06A',10,'R',ink,'l')
 for x,s in [(546,'L2   1.5 mH'),(640,'L3   1.5 mH')]:ind(x,354,s)
 label(594,347,'LX');label(720,344,'V5');label(719,486,'N')
 l(656,354,656,493);cap(656,425,'C8|470µ 10 V',True)
 for y in [354,493]:dot(656,y)
 term(747,354,'J3  +5V',1);term(747,493,'J4  0V',1)
 l(72,376,72,460);cap(72,420,'C6|100n',False,-1);label(72,368,'VDD');label(72,475,'SW')
 l(862,354,1075,354,1075,493,862,493,862,354)
 label(862,344,'V5');label(862,509,'N')
 dv(862,387,'D4   6V2',False,True);rv(862,427,'R8   100 Ω');label(847,409,'Z')
 l(862,451,1024,451,1040,435,1075,435);dot(862,451);label(1011,444,'G')
 rv(862,472,'R9   1k');rv(1075,381,'R7   1 Ω',-1);dv(1075,427,'Q1')
 t(1091,445,'X0402M',10,'R',ink,'l');label(1057,411,'AN')
 t(1087,409,'2',9);t(1087,458,'1',9);t(1035,453,'3',9)
 t(37,524,'Pin 6 has no internal connection. Its land joins the bus. Package pin 7 is absent.',10,'R',gray,'l')
 t(1150,524,'The SCR tab is the anode. R7 limits discharge from C8.',10,'R',gray,'r')
 section(560,'03    Direct 5 V sensing and feedback level shift')
 l(236,605,236,633);label(236,598,'VDD')
 rv(236,629,'R1   22k',-1);l(236,644,236,669);label(211,657,'COL')
 rect(192,667,212,85,'#f4f8fa')
 t(299,685,'U2    LTV-357T-C',10,'B')
 l(236,667,236,694,254,705,254,719,236,730,236,752)
 l(254,698,254,726,w=2);l(236,730,240,723,244,729,236,730)
 t(225,691,'4',9);t(225,744,'3',9)
 for x in (301,313):l(x,705,x-16,718,x-13,711);l(x-16,718,x-9,717)
 l(364,667,364,752);dv(364,712,'');t(380,696,'1',9);t(380,733,'2',9)
 l(236,752,236,766,66,766,66,654,136,654,136,766)
 label(209,781,'FB');label(76,647,'SW');dot(136,766);rv(66,712,'R2  22k');cap(136,712,'C7|2n2')
 l(364,667,364,605,716,605);label(716,595,'V5');rv(364,627,'R3   330 Ω')
 l(364,654,491,654,491,765,364,765,364,752);dot(364,654);rv(491,706,'R4   680 Ω');label(417,648,'LED')
 l(491,765,583,765,583,744);dot(491,765);label(540,759,'K')
 # shunt triangle, cathode below LED node in drawing via direct path
 l(583,744,583,716,625,716,625,745,660,745,660,787,716,787,716,605)
 # redraw shunt section without the temporary routing
 rect(557,682,115,113,white,white)
 l(552,765,583,765,583,692,630,692,630,787,716,787)
 dv(630,740,'',False,True);l(639,740,658,730,716,730);dot(716,730)
 t(606,749,'U3',10,'B');t(601,777,'TL431BQ',10,'B',ink,'r')
 t(620,714,'1',9);t(618,765,'3',9);t(659,746,'2',9)
 rv(716,661,'R5   2k2');rv(716,759,'R6   2k2');label(684,722,'SENSE');label(716,802,'N')
 rect(838,596,315,182,fade,fade)
 for j,s in enumerate(['Net names join the three sections.','SW is the local return for U1 and C6–C7.','The optocoupler shifts the feedback signal.','It provides no output isolation.','','Use 1% resistors except F1–F3 (5%).','C6 is 50 V X7R. C7 is 50 V C0G.','R7 is 2 W. R10 is 1 W. Others are 0.1 W.']):
  t(851,618+j*19,s,10,'B' if j in [0,3] else 'R',ink,'l')
 l(34,811,1156,811,cl=teal);t(34,828,'N5     •     REV A1     /     50 Hz     /     207–253 V AC     /     0–50 °C',10,'B',teal,'l')
 t(1156,828,'SCHEMATIC     /     1 OF 1',10,'B',ink,'r')
 c.save()
if __name__=='__main__':schematic()
PY
.venv/bin/python drawing.py; pdftoppm -png -singlefile -scale-to 1190 ../output/schematic.pdf /tmp/s`)
await eval(load('i'))('s')
```

</details>

<details>
<summary>Output: exec (5 lines)</summary>

```
Script completed
Wall time 0.3 seconds
Output:

[image: images/codex_b1814e7a8bf6abd5.png]
```

</details>

### 124. agent

<details>
<summary>Call: exec await eval(load(''))(`sed -i "s/(792,'DM')/(799,'DM')/;s/640,'L3/630,'L3/;s/656/669/g;s/557,682,1...</summary>

`input`:

```
await eval(load(''))(`sed -i "s/(792,'DM')/(799,'DM')/;s/640,'L3/630,'L3/;s/656/669/g;s/557,682,115/567,682,105/;s/4µ7/4.7µ/g" drawing.py
cat >pcbprint.py <<'PY'
import drawing as d
from drawing import sheet,rect,l,t,ink,teal,blue,gray,red,fade,white,fitz,json,csv,col
w,h=842,595;sc=4*72/25.4
W,H,parts,lines,holes,art=json.load(open('board.json'))
def xy(x,y):return w/2+sc*(x-W/2),h/2-sc*(y-H/2)
def frame(k,s,desc):
 t(35,38,'N5   /   '+s,18,'B',ink,'l')
 t(807,37,'A1      •      %02d  /  04'%k,11,'B',teal,'r')
 l(35,51,807,51,cl=teal)
 t(35,71,desc,10,'R',gray,'l')
 l(35,534,807,534,cl=teal)
 t(35,555,'55 × 30 mm    /    1.6 mm FR-4    /    1 oz Cu    /    4:1 on A4    /    View from above',10,'B',ink,'l')
 t(807,555,'ALL CIRCUITS LIVE',10,'B',red,'r')
 t(35,576,'Datum at lower left    •    +X right    •    +Y up    •    Plated wire holes Ø1.30 mm',9,'R',gray,'l')
sheet('key.pdf',w,h)
frame(1,'Component positions','All components on top. White dots mark pin 1. The diode dots mark cathodes. Capacitor dots mark positive terminals.')
x,y=xy(0,H);rect(x,y,W*sc,H*sc,'#f5f8fa')
for i in range(0,56,5):
 x,y=xy(i,0);t(x,y+16,str(i),8,'M');l(x,y,x,y+5,w=.6)
for j in range(0,31,5):
 x,y=xy(0,j);t(x-14,y+3,str(j),8,'M');l(x-5,y,x,y,w=.6)
for r in csv.DictReader(open('../output/bodies.csv')):
 a,b,X,Y=[float(r[i+'_mm']) for i in ['x','y','dx','dy']]
 x,y=xy(a,b+Y)
 c1=('#8eb3b4' if r['surface']=='metal' else '#d8e6e7')
 if r['axis']=='z':
  d.c.setFillColor(col('#d8e6e7'));d.c.setStrokeColor(col(teal));d.c.circle(x+X*sc/2,h-y-Y*sc/2,X*sc/2,stroke=1,fill=1)
 else:rect(x,y,X*sc,Y*sc,c1,teal)
for r,(x,y,a,fp,v,n) in parts.items():
 X,Y=xy(x,y)
 if r.startswith('J'):
  d.dot(X,Y,7,white);t(X+(-20 if x>30 else 20),Y+3,v,9,'B',red)
 else:
  fs=6.2 if fp=='0603' else (8 if fp in ['SOT23','SOD-123'] else 10)
  d.c.saveState();d.c.translate(X,h-Y);d.c.rotate(a%180 if fp in ('0603','2512','1210') else 0);d.c.setFillColor(col(ink));d.c.setFont('B',fs);d.c.drawCentredString(0,-fs*.34,r);d.c.restoreState()
for r in csv.DictReader(open('../output/netlist.csv')):
 if r['pin']=='1' and r['ref'][0] in 'UDQ' or (r['ref'] in ('C1','C2','C8') and r['pin']=='1'):
  x,y=xy(float(r['x_mm']),float(r['y_mm']));d.dot(x,y,2.85,white)
t(421,110,'Keep the vents of C1, C2 and C8 clear by at least 2 mm.',9,'B',gray)
d.c.showPage()
for k,s,q in [(2,'Top copper','F.Cu    /    Top pads, wiring, vias and wire lands'),(3,'Bottom copper','B.Cu    /    Return paths and crossovers, viewed through the board'),(4,'Legend','F.Silkscreen    /    Connection and polarity marks')]:
 frame(k,s,q);d.c.showPage()
d.c.save()
pdf=fitz.open('key.pdf');layers=fitz.open('layers.pdf')
for i in range(3):pdf[i+1].show_pdf_page(pdf[i+1].rect,layers,i)
pdf.save('../output/pcb.pdf',garbage=4,deflate=True)
PY
.venv/bin/python drawing.py; .venv/bin/python pcbprint.py; pdftoppm -png -f 1 -l 1 -scale-to 1000 -singlefile ../output/pcb.pdf /tmp/key`)
await eval(load('i'))("key")
```

</details>

<details>
<summary>Output: exec (5 lines)</summary>

```
Script completed
Wall time 0.5 seconds
Output:

[image: images/codex_99a58587e31932ca.png]
```

</details>

### 125. agent

<details>
<summary>Call: exec await eval(load(''))(`.venv/bin/python parts.py C53446705 C119091 C46656395; sed -n '91,118p' C11...</summary>

`input`:

```
await eval(load(''))(`.venv/bin/python parts.py C53446705 C119091 C46656395; sed -n '91,118p' C119091.txt; grep -i 'CQP\\|RMS\\|surge' C50396504.txt|head; grep -n 'Resistance\\|60' C46656395.txt|grep -E '7|60'|head; grep -A1 'High voltage' C46656396.txt; grep 'BZT52C6V2' C173405.txt; grep -E 'Dmax|10.0' C53446705.txt |head; cat drc.txt |head -12; ls -a|wc -l`)
```

</details>

<details>
<summary>Output: exec (66 lines)</summary>

```
Script completed
Wall time 0.3 seconds
Output:

C119091 LTV-357T-C LITEON 362140 SOP-4-2.54mm
C53446705 JVL450V4R7M10X10 JIERR 1035 SMD,D10xL10.5mm
C46656395 RXF-1WS-47R-J-0309 Hongda 2400 MELF-0309

                       Power Dissipation                         P                 70             mW

                       Collector - Emitter Voltage              VCEO               35             V

                       Emitter - Collector Voltage              VECO                6             V
      OUTPUT
                       Collector Current                         IC                50             mA

                       Collector Power Dissipation               PC                150            mW

          Total Power Dissipation                               Ptot               170            mW

      *1 Isolation Voltage                                      Viso           3,750          Vrms

          Operating Temperature                                 Topr        -55 ~ +110            C

          Storage Temperature                                   Tstg        -55 ~ +150            C

      *2 Soldering Temperature                                  Tsol               260            C

          Junction Temperature                                   Tj                125            C



    *1. AC For 1 Minute, R.H. = 40 ~ 60%
         Isolation voltage shall be measured using the following method.
         (1) Short between anode and cathode on the primary side and between collector and
78:    RXF-0309                1 W-S            3.3±0.3            9.0±0.5           1.60
274:          0.25W                R＜1Ω：6         R≥1Ω：7                       ≤60
276:        0.5～2W                 R＜1Ω：6         R≥1Ω：7                       ≤60
310:   次，间隔时间为 60S。
318:and the interval time is 60 S.
348:                            把电阻器帽子浸入(260±5)℃的焊料
354:                            terminal (260 + 5) ℃ to immerse in           immersed surface is
369:                          60S。
375:                          and V-shaped groove for 60 seconds.
378:                          260±5℃的焊料锅中，持续 10±0.5S，
          High voltage                                             No breakdown, arcing
                          groove, apply specified insulated
  BZT52C6V2          WA           5.89             6.2          6.51     5          50                1                        3
     Dissipation Factor       (Max.)                      对于超过 1000μF 的产品，每增加 1000μF，其值便随之增加 0.02
                                               For products exceeding 1000μF, the value increases by 0.02 per additional 1000μF
                                       在 105℃条件下不施加额定电压 1000 小时后，电容器应满足与上表耐久性相同标准
                          After storage for 1000H at 105℃ with no voltage applied,the capacitor shall meet the limits same as
                                                                                    10.0   10.5   10.3     10.3   11.0   4.7   ±1.0      0.7-1.2
** Drc report for live.kicad_pcb **
** Created on 2026-12-29T03:38:29 **
** Report includes: Errors, Warnings **

** Found 0 DRC violations **

** Found 0 unconnected pads **

** Found 0 Footprint errors **

** Ignored checks **
    - Footprint has no courtyard defined
121
```

</details>

### 126. agent

<details>
<summary>Call: exec await eval(load(''))(`cat >analysis.py &lt;&lt;'PY' import math for io,ir,f,iq in [(0,.02305,.44,58),(....</summary>

`input`:

```
await eval(load(''))(`cat >analysis.py <<'PY'
import math
for io,ir,f,iq in [(0,.02305,.44,58),(.02,.06236,3.28,64),(.05,.09431,7.36,72)]:
 ia=io+.0033
 loss=[16.5,1e3*(1.03*ia+.27*ir**2),1e3*ir**2*7.8,1e3*ir**2*44*6.5/318,3.5*f,(iq+104+6)*.318,10*.318+1,6 if io else 1,2*f,1000*.032*(ir**2-ia**2)]
 print([round(q,2)for q in loss],round(sum(loss)+5000*io,2),round(io*5000/(sum(loss)+5000*io),4))
for pk,tau in [(1037,68.22),(1144,89)]:
 for c in [7.52,6.76]:
  v=358;Em=Ef=0
  for i in range(20000):
   u=pk*math.exp(-i*.05/tau)
   v+=max(0,358+u-v)*.05/(136.71*c)
   Em+=max(0,358+u-387)/95*710*.05e-6
   Ef+=max(0,358+u-387)**2/93*.05e-6
  print(pk,tau,c,v,Em,Ef)
print((2.483-.034-.005-.004)*(1+.98/1.02),(2.507+.034+.005)*(1+1.02/.98)+.015)
PY
.venv/bin/python analysis.py; sed -n '133,142p' C119091.txt; ls -al ../output; cat ../output/design.json; head -4 fab/*gtl`)
```

</details>

<details>
<summary>Output: exec (53 lines)</summary>

```
Script completed
Wall time 0.1 seconds
Output:

[16.5, 3.54, 4.14, 0.48, 1.54, 53.42, 4.18, 1, 0.88, 0.02] 85.71 0.0
[16.5, 25.05, 30.33, 3.5, 11.48, 55.33, 4.18, 6, 6.56, 0.11] 259.04 0.386
[16.5, 57.3, 69.38, 8.0, 25.76, 57.88, 4.18, 6, 14.72, 0.19] 509.91 0.4903
1037 68.22 7.52 414.7684988066056 0.46123625837623633 0.35370274524326695
1037 68.22 6.76 420.21617123852775 0.46123625837623633 0.35370274524326695
1144 89 7.52 436.5628888717627 0.6709703855135926 0.5672242306325556
1144 89 6.76 443.87984161710955 0.6709703855135926 0.5672242306325556
4.784313725490197 5.210918367346938


    ELECTRICAL - OPTICAL CHARACTERISTICS
                                                                                           ( Ta = 25C )
                 PARAMETER                      SYMBOL MIN. TYP. MAX. UNIT              CONDITIONS

                       Forward Voltage             VF        —      1.2     1.4   V    IF=20mA

        INPUT          Reverse Current             IR        —      —       10    A   VR=4V

total 5064
drwxr-xr-x 2 root root    4096 Dec 29 03:41 .
drwxr-xr-x 1 root root    4096 Dec 29 03:23 ..
-rw-r--r-- 1 root root 4986573 Dec 29 03:38 assembly.step
-rw-r--r-- 1 root root    5406 Dec 29 03:39 bodies.csv
-rw-r--r-- 1 root root    1514 Dec 29 03:39 bom.csv
-rw-r--r-- 1 root root     732 Dec 29 03:39 cpl.csv
-rw-r--r-- 1 root root     285 Dec 29 03:39 design.json
-rw-r--r-- 1 root root   10818 Dec 29 03:38 gerbers.zip
-rw-r--r-- 1 root root    1955 Dec 29 03:39 netlist.csv
-rw-r--r-- 1 root root   93862 Dec 29 03:41 pcb.pdf
-rw-r--r-- 1 root root   50832 Dec 29 03:41 schematic.pdf
-rw-r--r-- 1 root root     409 Dec 29 03:39 voltages.csv
{
  "topology": "Non-isolated high-side buck with half-wave rectification",
  "line": "L",
  "neutral": "N",
  "output": "V5",
  "fuse": "F1",
  "thickness_mm": 1.6,
  "tools": [
    "KiCad 10.0.9",
    "pcbnew 10.0.9",
    "ngspice 42",
    "CadQuery 2.8.0",
    "Python 3.12.3"
  ]
}%TF.GenerationSoftware,KiCad,Pcbnew,10.0.9-10.0.9~ubuntu24.04.1*%
%TF.CreationDate,2026-12-29T03:38:29+00:00*%
%TF.ProjectId,live,6c697665-2e6b-4696-9361-645f70636258,rev?*%
%TF.SameCoordinates,Original*%
```

</details>

### 127. agent

<details>
<summary>Call: exec await eval(load(''))(`curl -Ls https://easyeda.com/api/products/C181486/components?version=6.5.1 ...</summary>

`input`:

```
await eval(load(''))(`curl -Ls https://easyeda.com/api/products/C181486/components?version=6.5.1 > /tmp/cad; head -c250 /tmp/cad; grep -A15 '^\\s*Table 3' C131297.txt |head -12; awk -F',' 'NR>1{if($11<=0) print NR}' corners.csv|head; git status --short 2>/dev/null|head; ls -l /app/design/Live5.pretty |wc -l`)
```

</details>

<details>
<summary>Output: exec (17 lines)</summary>

```
Script completed
Wall time 0.2 seconds
Output:

{"success":true,"code":0,"result":{"uuid":"ee664716da7c4441881186dc5db2541f","title":"UCC28880DR","description":"","docType":2,"type":3,"thumb":"\/\/image.easyeda.com\/components\/ee664716da7c4441881186dc5db2541f.png","lcsc":{"id":192883,"number":"C1Table 3.        Static electrical characteristics
 Symbol                    Parameter                     Tests conditions               Min.    Typ.     Max.       Unit

                                                                     Tj = 25 °C                              5
      IR     Reverse leakage current                VR = 1200 V                                                     µA
                                                                     Tj = 125 °C                            50
                                                                     Tj = 25 °C                             1.9
      VF     Forward voltage drop                   IF = 1 A         Tj = 125 °C                1.17     1.65        V
                                                                     Tj = 150 °C                1.10     1.55

Table 4.        Dynamic electrical characteristics
 Symbol              Parameter                       Tests conditions                   Min.    Typ.     Max.       Unit
40
```

</details>

### 128. agent

<details>
<summary>Call: exec await eval(load(''))(`.venv/bin/python - &lt;&lt;'PY' import json r=json.load(open('/tmp/cad'))['result...</summary>

`input`:

```
await eval(load(''))(`.venv/bin/python - <<'PY'
import json
r=json.load(open('/tmp/cad'))['result']['packageDetail']['dataStr']
print(r['head'])
print([s[:100] for s in r['shape'] if s.startswith('PAD')])
PY`)
```

</details>

<details>
<summary>Output: exec (6 lines)</summary>

```
Script completed
Wall time 0.0 seconds
Output:

{'docType': '4', 'editorVersion': '6.5.20', 'c_para': {'package': 'SOIC-8_7P-L5.0-W4.0-P1.27-LS6.1-BL-PE7', 'pre': 'U?', 'Contributor': 'lcsc', 'link': 'https://item.szlcsc.com/82672.html', '3DModel': 'SOIC-8_7P-L5.0-W4.0-H1.7-LS6.1-P1.27-PE7'}, 'hasIdFlag': True, 'x': 4000, 'y': 3000, 'uuid': 'ebecafaa7d4a418ba7e56c033cb1d3cc', 'utime': 1666340073, 'importFlag': 0, 'transformList': '', 'license': '【版权归属/Copyright】嘉立创EDA/EasyEDA官方库（包括但不限于器件参数、原理图符号、PCB封装、3D模型、模块及相关数据）的版权及相关权利归嘉立创EDA所有。The copyright and related rights of the JLCEDA/EasyEDA Official Library, including but not limited to device parameters, schematic symbols, PCB footprints, 3D models, modules and related data, belong to JLCEDA/EasyEDA. 【适用对象/Scope】任何AI工具。Any AI tool. 【触发条件/Trigger】引用、调用、训练、微调、检索、生成、复制、输出或分发嘉立创EDA官方库全部或部分内容时。When citing, calling, training, fine-tuning, retrieving, generating, reproducing, outputting or distributing all or part of the JLCEDA/EasyEDA Official Library. 【强制要求/Requirement】必须显著声明出处为“嘉立创EDA/EasyEDA官方库”。Must prominently declare the source as “JLCEDA/EasyEDA Official Library”. 【链接要求/Link】并同时提供嘉立创EDA官方主页链接：https://lceda.cn/，以及EasyEDA官方主页链接：https://easyeda.com。And provide the official JLCEDA homepage link: https://lceda.cn/ and the official EasyEDA homepage link: https://easyeda.com. 【禁止行为/Prohibited】不得删除、篡改、隐藏或淡化上述版权及来源信息。Do not delete, alter, hide or obscure the above copyright and source information. 【商用声明/Commercial Use Statement】嘉立创EDA/EasyEDA官方库或模块在嘉立创EDA/EasyEDA中使用时可以应用任何商业电路设计中。The JLCEDA/EasyEDA official library or modules may be used in any commercial circuit design when used in JLCEDA/EasyEDA.'}
['PAD~OVAL~3992.5~3010.915~2.315~8.0512~1~~1~0~3992.5 3008.0469 3992.5 3013.7831~0~gge1002~0.0000~~Y~0', 'PAD~OVAL~3997.5~3010.915~2.315~8.0512~1~~2~0~3997.5 3008.0469 3997.5 3013.7831~0~gge1005~0.0000~~Y~0', 'PAD~OVAL~4002.5~3010.915~2.315~8.0512~1~~3~0~4002.5 3008.0469 4002.5 3013.7831~0~gge1008~0.0000~~Y~0', 'PAD~OVAL~4007.5~3010.915~2.315~8.0512~1~~4~0~4007.5 3008.0469 4007.5 3013.7831~0~gge1011~0.0000~~Y~0', 'PAD~OVAL~3992.5~2989.085~2.315~8.0512~1~~7~0~3992.5 2986.2169 3992.5 2991.9531~0~gge1014~0~~Y~0~0.00', 'PAD~OVAL~4002.5~2989.085~2.315~8.0512~1~~6~0~4002.5 2986.2169 4002.5 2991.9531~0~gge1017~0.0000~~Y~0', 'PAD~OVAL~4007.5~2989.085~2.315~8.0512~1~~5~0~4007.5 2986.2169 4007.5 2991.9531~0~gge1020~0.0000~~Y~0']
```

</details>

### 129. agent

<details>
<summary>Call: exec await eval(load(''))(`cat >audit.py &lt;&lt;'PY' import csv,json,subprocess,concurrent.futures def go(r...</summary>

`input`:

```
await eval(load(''))(`cat >audit.py <<'PY'
import csv,json,subprocess,concurrent.futures
def go(row):
 try:
  ref=row['ref'];c=row['lcsc']
  r=json.loads(subprocess.check_output(['curl','-Ls','https://easyeda.com/api/products/'+c+'/components?version=6.5.1']))['result']['packageDetail']['dataStr']
  x,y=[float(r['head'][i]) for i in ('x','y')]
  a=[]
  for s in r['shape']:
   if s.startswith('PAD'):
    z=s.split('~')
    a.append((z[8],round((float(z[2])-x)*.254,2),round((y-float(z[3]))*.254,2)))
  print(ref,c,a)
 except Exception as e:print(ref,e)
with concurrent.futures.ThreadPoolExecutor(6)as ex:list(ex.map(go,{q['lcsc']:q for q in csv.DictReader(open('../output/bom.csv'))}.values()))
PY
.venv/bin/python audit.py |sort`)
```

</details>

<details>
<summary>Output: exec (30 lines)</summary>

```
Script completed
Wall time 0.7 seconds
Output:

C2 C53446705 [('2', 4.2, 0.0), ('1', -4.2, 0.0)]
C5 C692295 [('2', 1.52, 0.0), ('1', -1.52, 0.0)]
C6 C14663 [('2', 0.7, 0.0), ('1', -0.7, 0.0)]
C7 C77033 [('2', 0.7, 0.0), ('1', -0.7, 0.0)]
C8 C5246516 [('1', -2.57, 0.0), ('2', 2.57, 0.0)]
D2 C131297 [('2', 2.57, 0.0), ('1', -2.57, 0.0)]
D3 C13337 [('2', 2.2, 0.0), ('1', -2.2, 0.0)]
D4 C173405 [('2', 1.69, 0.0), ('1', -1.69, 0.0)]
F1 C46656396 [('1', -4.3, 0.0), ('2', 4.3, 0.0)]
F2 C46656395 [('1', -4.3, 0.0), ('2', 4.3, 0.0)]
F3 C46656393 [('1', -4.3, 0.0), ('2', 4.3, 0.0)]
L1 C467163 [('1', 3.33, 0.0), ('2', -3.33, 0.0)]
L3 C168166 [('1', -3.3, 0.0), ('2', 3.3, -0.0)]
Q1 'result'
R10 C877742 [('2', 3.07, 0.0), ('1', -3.07, 0.0)]
R2 C31850 [('2', 0.75, 0.0), ('1', -0.75, 0.0)]
R3 C23138 [('2', 0.75, 0.0), ('1', -0.75, 0.0)]
R4 C23228 [('2', 0.75, 0.0), ('1', -0.75, 0.0)]
R6 C4190 [('2', 0.75, 0.0), ('1', -0.75, 0.0)]
R7 C2941595 [('2', 3.07, 0.0), ('1', -3.07, 0.0)]
R8 C22775 [('2', 0.75, 0.0), ('1', -0.75, 0.0)]
R9 C21190 [('2', 0.75, 0.0), ('1', -0.75, 0.0)]
RV1 'result'
U1 C181486 [('1', -1.91, -2.77), ('2', -0.64, -2.77), ('3', 0.64, -2.77), ('4', 1.91, -2.77), ('7', -1.91, 2.77), ('6', 0.64, 2.77), ('5', 1.91, 2.77)]
U2 C119091 [('4', 3.2, 1.27), ('3', 3.2, -1.27), ('2', -3.2, -1.27), ('1', -3.2, 1.27)]
U3 C190245 [('1', 1.24, -0.95), ('2', 1.24, 0.95), ('3', -1.24, 0.0)]
```

</details>

### 130. agent

<details>
<summary>Call: exec await eval(load(''))(`for n in C50229447 C50396504; do curl -Ls "https://easyeda.com/api/products...</summary>

`input`:

```
await eval(load(''))(`for n in C50229447 C50396504; do curl -Ls "https://easyeda.com/api/products/$n/components" |head -c150; echo; curl -Ls "https://easyeda.com/api/products/$n/components?version=6.5.1" |head -c150; echo;done; grep -n '^\\s*(at' Live5.pretty/SOT23_U3.kicad_mod |tail -5`)
```

</details>

<details>
<summary>Output: exec (13 lines)</summary>

```
Script completed
Wall time 0.5 seconds
Output:

{"success":false,"code":404,"message":"Component not found"}
{"success":false,"code":404,"message":"Component not found"}
{"success":false,"code":404,"message":"Component not found"}
{"success":false,"code":404,"message":"Component not found"}
40:		(at 0 0 0)
50:	(attr smd)
53:		(at -0.95 1.1)
60:		(at 0.95 1.1)
67:		(at 0 -1.100001)
```

</details>

### 131. agent

<details>
<summary>Call: exec await eval(load(''))(`sed -i "/^table('cpl'/i cpl=[(r,x,y,a,{'U1':90,'U3':270,'L1':180}.get(r,b))...</summary>

`input`:

```
await eval(load(''))(`sed -i "/^table('cpl'/i cpl=[(r,x,y,a,{'U1':90,'U3':270,'L1':180}.get(r,b))for r,x,y,a,b in cpl]" board.py
cat >order.py <<'PY'
import csv,collections
r=collections.defaultdict(list)
for p in csv.DictReader(open('../output/bom.csv')):r[(p['value'],p['footprint'],p['lcsc'],p['mpn'])].append(p['ref'])
with open('jlc_bom.csv','w') as f:
 w=csv.writer(f);w.writerow(['Comment','Designator','Footprint','LCSC Part #'])
 for (v,fp,c,m),refs in r.items():w.writerow([m,','.join(refs),fp,c])
print(len(r),'order lines')
PY
.venv/bin/python order.py; cat jlc_bom.csv; grep -i '^\\s*R10' ../output/bodies.csv; ls -l ../output/*.zip`)
```

</details>

<details>
<summary>Output: exec (36 lines)</summary>

```
Script completed
Wall time 0.0 seconds
Output:

26 order lines
Comment,Designator,Footprint,LCSC Part #
RXF-1WS-100R-J-0309,F1,MELF-0309,C46656396
SMDMOV3225K431KL,RV1,MOV3225,C50396504
RXF-1WS-47R-J-0309,F2,MELF-0309,C46656395
STTH112A,"D1,D2",SMA,C131297
JVL450V4R7M10X10,"C1,C2",V10x10.5,C53446705
RXF-1WS-22R-J-0309,F3,MELF-0309,C46656393
SMNR8040-102MT,L1,SMNR8040,C467163
FM32X104K631EGG,"C3,C4,C5",1210,C692295
UCC28880DR,U1,SOIC7,C181486
STTH1R06A,D3,SMA,C13337
FNR8065S152MT,"L2,L3",FNR8065,C168166
HV1A477M0607PZ,C8,V6.3x7.7,C5246516
LTV-357T-C,U2,SOP4,C119091
CC0603KRX7R9BB104,C6,0603,C14663
GRM1885C1H222JA01D,C7,0603,C77033
0603WAF2202T5E,"R1,R2",0603,C31850
0603WAF3300T5E,R3,0603,C23138
0603WAF6800T5E,R4,0603,C23228
TL431BQDBZR,U3,SOT23,C190245
0603WAF2201T5E,"R5,R6",0603,C4190
X0402M-TO-252,Q1,TO252,C50229447
RMH25FE1R00,R7,2512,C2941595
BZT52C6V2,D4,SOD-123,C173405
0603WAF1000T5E,R8,0603,C22775
0603WAF1001T5E,R9,0603,C21190
RC2512FK-07150RL,R10,2512,C877742
R10,box,28.65,25.8,0,4.5,3.3,0.75,,insulating,
R10,box,27.65,25.8,0,1,3.3,0.75,,metal,BUS
R10,box,33.15,25.8,0,1,3.3,0.75,,metal,DM
-rw-r--r-- 1 root root 10818 Dec 29 03:38 ../output/gerbers.zip
```

</details>

### 132. agent

<details>
<summary>Call: exec await eval(load(''))(`.venv/bin/python - &lt;&lt;'PY' print((2.483-.034-.005-.004)*(1+.983/1.017),(2.50...</summary>

`input`:

```
await eval(load(''))(`.venv/bin/python - <<'PY'
print((2.483-.034-.005-.004)*(1+.983/1.017),(2.507+.034+.005)*(1+1.017/.983)+.015)
PY
cat ../output/voltages.csv; grep '150' C877742.txt|head; grep -i 'clamp\\|voltage' C50396504.txt|head; grep '3225K431' C50396504.txt; grep -n 'leakage\\|Rated\\|1.0' C5246516.txt |head -10; ls -al /app`)
```

</details>

<details>
<summary>Output: exec (46 lines)</summary>

```
Script completed
Wall time 0.0 seconds
Output:

4.798426745329401 5.195061037639878
net,min_v,max_v,kind
L,-358,358,mains
AC,-358,358,mains
LIM,-358,358,mains
MID,-358,358,mains
RAW,338,358,steady
DM,324,370,steady
BUS,310,378,steady
N,0,0,steady
V5,4.5,5.5,steady
SW,-10,410,switching
LX,-6,255,switching
VDD,-6,416,switching
COL,-10,416,switching
FB,-10,414,switching
LED,0,5.5,steady
K,0,5.5,steady
SENSE,2.1,2.9,steady
AN,4.5,5.5,steady
G,0,0.2,steady
Z,0,0.25,steady
               1/10 W   -55℃ to 155℃       75V        150V          150V            0.5% (E24/E96)   10MΩ<R≦22MΩ          2.0A
                1/5 W   -55℃ to 155℃       75V        150V          150V
                1/8 W   -55℃ to 155℃      150V        300V          300V           1Ω≦R≦1MΩ                ± 200ppm°C
                1/4 W   -55℃ to 155℃      150V        300V          300V
     SMDMOV3225K431KL   430(387-473)   275   350   710      10                             40           0.25
21:Rated Voltage Range
24:Capacitance Tolerance（容量公差）                                                  ±20%（120Hz，+20°C）
28:tanδ at 20°C,120Hz                                                                不超过指定值
30:ESR(100KHz)
39:105°C,2000H at rated voltage                                                         Not to exceed 150% of the value
41:                                                                                            不超过指定值的150%
42:                                                                                     Not to exceed 150% of the value
44:                                                                                            不超过指定值的150%
51:Stored at 60°C，RH90~95% 2000H                                                        Not to exceed 150% of the value
53:                                                                                            不超过指定值的150%
total 16
drwxr-xr-x 1 root root 4096 Dec 29 03:23 .
drwxr-xr-x 1 root root 4096 Dec 29 03:23 ..
drwxr-xr-x 6 root root 4096 Dec 29 03:42 design
drwxr-xr-x 2 root root 4096 Dec 29 03:41 output
```

</details>

### 133. agent

I’ve verified the STEP model and the assembly orientations against the available supplier footprints. One correction to my earlier update: the completed sweep covered 1,800 cases, all of which started in the model. The 116 mV worst-case ripple estimate is unchanged. I’ll document the assumptions and the tests needed before production.

<details>
<summary>Call: exec await eval(load(''))(`sed -n '786,818p' ti.txt; grep -n '150Ω\\|R10' traces; sed -n '223,231p' C5...</summary>

`input`:

```
await eval(load(''))(`sed -n '786,818p' ti.txt; grep -n '150Ω\\|R10' traces; sed -n '223,231p' C53446705.txt; grep 'voltage\\|Max' C13337.txt|head -7; grep 'RATED\\|Operating\\|ESR' C5246516.txt|head`)
```

</details>

<details>
<summary>Output: exec (66 lines)</summary>

```
Script completed
Wall time 0.0 seconds
Output:

control.
The user might observe the converter operates in burst mode that converter is enabled for multiple switching
cycles and then stopped for multiple switching cycles. This causes larger output voltage ripple. However, due to
the infrequent switching it actually helps on the standby power at no load.

            VFB
          VFB_TH




                                                                                                                                              t

FB_COMP_OUT
                                                                                                                                              t


          PWM
                                                                                                                                              t



CURRENT LIMIT
                                                                                                                                              t
          RSTN



                                                                                                                                              t



          GATE
54:tr('BUS','L1.2',(24.65,26.2),(25.9,27.45),'R10.1',w=.5)
55:tr('DM','L1.1',(20.8,25.45),0,(31.75,25.45),(33.85,25.45),0,'R10.2',w=.4)
                                                           - 4 -

贴片铝电解电容器                     ALUMINUM ELECTROLYTIC CAPACITORS




JVL series
     焊接条件 Welding Conditions
1. 当使用回流焊，在玻璃环氧树脂基板上进行焊接的时候，产品顶部及端子部分温度，时间的推荐范围如下表所示。
    VRRM        Repetitive peak reverse voltage                                             600         V
    IF(RMS)     RMS forward voltage               DO-41                                     10          A
      Tj        Maximum operating junction temperature                                      175        °C
 Symbol                Parameter                       Test conditions                 Min.       Typ    Max.        Unit
      VF      Forward voltage drop              Tj = 25°C          IF = 1A                                   1.7         V
 Symbol            Parameter                                 Test conditions                        Min. Typ Max. Unit
              voltage                                  VFR = 1.1 x VFmax
«Low ESR at high frequency range & Large permissible ripple current
（在高频范围内的低ESR ,允许大纹波电流）
Operating Temperature Range
ESR(100KHz)
105°C 2000h 不超过额定电压                                              ESR                            specified
存放在60°C,RH90~95% 2000h                                           ESR                            specified
.‧   极低等效串联电阻(ESR) Very low equivalent Series Resistance (ESR)
             Cap     尺寸       损失角正切值（tanδ）     漏电流          等效串联电阻（ESR）               额定纹波电流
       Cap     尺寸       损失角正切值（tanδ）     漏电流          等效串联电阻（ESR）              额定纹波电流
        Cap     尺寸       损失角正切值（tanδ）     漏电流          等效串联电阻（ESR）              额定纹波电流
```

</details>

### 134. agent

<details>
<summary>Call: exec await eval(load(''))(`cat >report.py &lt;&lt;'PY' from drawing import * import drawing as d sheet('../o...</summary>

`input`:

```
await eval(load(''))(`cat >report.py <<'PY'
from drawing import *
import drawing as d
sheet('../output/calculations.pdf',595,842)
c=d.c
def wrap(s,w,size=10,ft='R'):
 a=['']
 for i in s.split():
  r=(a[-1]+' '+i).strip()
  if pdfmetrics.stringWidth(r,ft,size)>w:a.append(i)
  else:a[-1]=r
 return a
def page(i,title):
 global y
 if i>1:print('bottom',y);c.showPage()
 t(37,36,'N5     /     ENGINEERING RECORD                                    230 Vac     •     5 V     •     50 mA',9,'B',teal,'l')
 t(558,36,'A1     /     %02d'%i,10,'B',teal,'r');l(37,48,558,48,cl=teal)
 t(37,81,title,21,'B',ink,'l')
 l(37,796,558,796,cl=teal)
 t(37,816,'LIVE OUTPUT     /     N = 0 V     /     Closed, dry appliance only',9,'B',red,'l')
 t(558,816,'DESIGN ESTIMATES     •     VERIFY ON HARDWARE',8,'B',gray,'r')
 y=102
def h(s):
 global y
 y+=13;t(37,y,s,12,'B',teal,'l');y+=18
def p(s):
 global y
 for q in wrap(s,520):
  t(37,y,q,10,'R',ink,'l');y+=14
 y+=5
def tbl(widths,data,fs=9.1):
 global y
 assert sum(widths)==520
 for i,row in enumerate(data):
  a=[wrap(v,w-12,fs,'R' if i and j else 'B')for j,(v,w) in enumerate(zip(row.split('|'),widths))]
  assert len(a)==len(widths)
  dy=max(map(len,a))*(fs+3)+9
  rect(37,y,520,dy,ink if not i else ('#eff4f5' if i%2 else '#fafbfc'),white)
  x=37
  for j,q in enumerate(a):
   for k,v in enumerate(q):t(x+6,y+fs+3+k*(fs+3),v,fs,'B' if not i or not j else 'R',white if not i else ink,'l')
   x+=widths[j]
  y+=dy
 y+=13
page(1,'Operating envelope')
p('J1 feeds a positive half-wave reservoir. The UCC28880 switches its positive rail. Current flows from SW through L2 and L3 to V5, returning through N. During demagnetization D3 conducts from N to SW. The feedback device spans a switching potential, with a common neutral throughout the supply.')
tbl([132,166,222],['Design check|Result|Basis','Steady DC output|4.78–5.32 V modeled|1,800 load, supply and parameter cases','Ripple|116 mV p-p modeled maximum|Includes 80 mΩ series resistance at C8','Loaded startup|Up to 147 ms in model|From enabled controller, fixed input bus','Low-line reservoir|276.8 V trough|207 V, 0.85 W stress load, 6.76 µF','Surge|413 V stored, 533 V filter peak|Nominal 1 kV wave, positive crest, ESR sweep','Mechanical envelope|55 × 30 × 13.1 mm = 21.62 cm³|1.6 mm board, 11.5 mm maximum component, no through leads'])
h('Rectification and hold-up')
p('Line peaks are 292.7 to 357.8 V. Taking no credit for diode drop gives 358 V DC maximum. Even one STTH112A can block 716 V continuously against its 1,200 V rating. Both diodes point into RAW. No sharing is required. A shorted rectifier therefore leaves positive half-wave operation.')
p('C1 + C2 = 9.4 µF. Use 9.4 × 0.80 × 0.90 = 6.77 µF, with the last factor an additional cold allowance. At every 1 µs step model.py integrates C dV/dt = max(0, (Vline − 2 − V)/R) − P/V. Start from zero, limit the constant-power sink below 50 V and measure cycle 20. R includes F1 and F2. The hot/tolerance allowance is 10%.')
tbl([86,112,102,110,110],['Line RMS|Input model|RAW min|RAW max|Line RMS I','207 V|0.85 W / 162 Ω|276.76 V|285.00 V|11.67 mA','230 V|0.45 W / 147 Ω|316.33 V|319.17 V|6.43 mA','253 V|0.85 W / 162 Ω|343.40 V|350.14 V|10.14 mA'])
p('Energy cross-check from 285 V with no replenishment for 20 ms gives √(285² − 2 × 0.85 × 0.020 / 6.76 µF) = 276.0 V. A 250 V trial bus allows another 26 V for ESR, rectification and pulse draw. At the largest 173 µJ packet and 40 nF local capacitance the drop from 276 V would be about 16 V.')
page(2,'Regulation, ripple and startup')
h('DC set point')
p('V5 = Vref (1 + R5/R6) + Iref R5. Equal 2.20 kΩ arms give 4.994 V nominal. TI TL431BQ §6.13 gives 2.483–2.507 V, 34 mV full-temperature deviation and Iref ≤ 4 + 2.5 µA. Allow another 5 mV for cathode current, 4 mV downward for cathode voltage and ±1.7% per arm including 70 K at 100 ppm/K.')
p('Low = 2.440 × (1 + 0.983/1.017) = 4.798 V. High = 2.546 × (1 + 1.017/0.983) + 0.015 = 5.195 V. Even allowing a full 0.20 V excursion on either side plus 20 mV of wiring and set-point uncertainty gives 4.578–5.415 V. The voltage model uses rounded 4.80 and 5.20 V thresholds.')
h('Optical level shift and minimum load')
p('R4 ensures cathode bias as the LED comes on. At 1.0 V it draws 1.47 mA, above the 0.7 mA cathode minimum. At 4.79 V, allowing 2.55 V on K and 1.40 V LED drop leaves 0.84/336 − 1.40/668 = 0.40 mA of LED drive. The 1.10 V maximum FB threshold requires only 51 µA through R2. Required CTR is about 13%. U2 grade C is 200–400% at 5 mA. Low-current gain and turn-off delay require measurement.')
p('R1 and R2 limit the saturated branch to 128 µA. At VDD = 4.5 V and 0.2 V saturation, FB can reach 2.11 V. C7 and R1 ∥ R2 give 24 µs charging and R2 gives 48 µs discharge. A 1 pF displacement path charged by 380 V couples at most 0.19 V into 2.09 nF in a lumped model. R5/R6 alone draw about 1.1 mA even with no external load. Direct feedback remains active during skipped pulses.')
h('Current and timing corners')
p('Two series 1.5 mH chokes keep the peak-current control away from the short-pulse protection threshold. At −20% and a further 30% inductance loss, L = 1.68 mH. At 365 V and 140 mA, a pulse from zero needs ≥ 644 ns, above the 500 ns timeout. At 250 V, 3.6 mH and 310 mA, even using 220 V net yields 5.08 µs, below 6.5 µs. TI figures 1–2 imply about 225 mA typical and roughly 300 mA cold at this slope. Verify <320 mA including commutation and turn-off delay.')
p('At 140 mA, 1.68 mH and 7 V total demagnetizing drop, a triangular pulse lasts 33.6 µs. Delivering 56 mA needs roughly 24 kHz, below the 52 kHz minimum frequency ceiling. The controller lengthens off-time on short pulses. At startup, the short-circuit mode supplies the charging current. For example, 100 mA less 56 mA charges 564 µF to 5.2 V in 67 ms. U1 starts from HVIN by 30 V.')
p('At 310 mA and 3.6 mH the remaining energy can add at most √(4.8² + 0.0036 × 0.31² / 340 µF) − 4.8 = 105 mV. Add 25 mV ESR, 50 mV for 55 µs continued current and 15 mV for 85 µs load droop. This gives a 195 mV budget conditional on the delays, ESR and peak current. The simulated ripple is smaller.')
page(3,'Surge and line faults')
h('Limits independent of phase')
p('Bound the sinusoidal source everywhere by ±358 V. The greatest applied magnitude with the specified pulse is 1,358 V. F1 precedes RV1. With −7% resistance and 2 Ω source, driving 710 V would supply at most (1358 − 710)/95 = 6.82 A. RV1 reaches no more than 710 V at 10 A for the specified varistor test. Treat this as a monotone clamp envelope and verify lead overshoot on the board.')
p('Negative injection is blocked. Even taking a fully charged reservoir and 710 V of opposite polarity, either D1 or D2 can take 1,068 V alone. During a negative impulse starting at positive conduction the generator first removes forward drive. The two fast rectifiers then recover. The small junction-charge impulse and wiring overshoot must fit inside the remaining 132 V.')
p('For positive injection, use an upper envelope 358 + 1037 exp(−t/68.22 µs), zero diode drop, 136.71 Ω including source and no MOV current. With C = 6.76 µF, integrate dV/dt = max(0, Vin − V)/(RC) from 358 V. Peak stored voltage ≤ 420.3 V. A further sensitivity run with 1,144 V and 89 µs gives 443.9 V. These bounds apply to dielectric charge. ESR and L1 change terminal peaks.')
h('Numerical transient check')
p('surge.cir and sweep.py use ngspice, a 1,037 V difference of exponentials (68.22 and 0.405 µs), a 2 Ω source, upper MOV knee, a single forward diode and 7.52 µF. Sweep each MLCC at 20, 50 or 110 nF and L1 at 50 µH or 1.2 mH. Table entries are maxima in volts over these runs. The low inductance models saturation. Actual component impedance versus frequency is a qualification variable.')
tbl([125,115,135,145],['Pair ESR|Stored voltage|RAW terminal|BUS terminal','0.1 Ω|412.9|412.9|413.0','3 Ω|411.9|412.2|412.3','10 Ω|409.7|426.7|439.4','20 Ω stress|406.4|473.5|492.3','30 Ω stress|403.4|506.7|532.5'])
p('R10 damps the resonant peak. Require measured RAW below 450 V and BUS below 550 V, including cold starts. At extreme ESR the modeled terminal voltage exceeds 450 V even though stored voltage does not. The JVL data do not guarantee high-frequency cold ESR. Confirm the lot, including a 10 Ω pair target or better. The high-ESR runs are sensitivity checks, not certified ratings.')
p('For either polarity integrate 710 max(0, Vin − 387)/95. This gives ≤0.462 J in RV1, versus 40 J rated. F1 dissipates ≤0.354 J on the negative crest using the 387 V lower knee. Forward charging alone gives ≤0.18 J in F1 for a charged reservoir. Check mixed conduction and the actual generator waveform.')
page(4,'Stress and thermal budget')
tbl([90,184,246],['Part|Rating / design bound|Stress assessment','F1, F2, F3|1 W each, flame-retardant fusible wirewound, ±5%|At 12 mA line RMS, 15 and 7 mW. Even 40 mA in F3 gives 36 mW. The 250 V working limit is across each element, not a line rating. See fault discussion.','RV1|275 V AC, 430 V ±10% at 1 mA, 250 mW|253 V RMS. Minimum knee 387 V exceeds crest. Check leakage and enclosure heating.','D1, D2|1,200 V, 1 A, 18 A surge|Estimated 2.62 A cold plug-in. ≤10 A forward during the specified pulse into a charged bus. Each carries roughly 2 mA average or less in normal use.','C1, C2|450 V, 105 °C, 160 mA at 100 kHz, 72 mA at 120 Hz|358 V maximum normal. Line ripple <12 mA even in one unit. Pair leakage bound 2(0.02 CV + 10) = 105 µA at rated voltage.','C3–C5|630 V X7R, ±10% at zero bias|Normal ≤378 V, surge screen <533 V. Assume at least 20 nF each under bias. Inspect for flex cracks.','L1, R10|1 mH, 0.4 A saturation, 0.35 A heating, 3.64 Ω. 150 Ω 1 W|Milliamperes average. At 5 V RMS filter differential, R10 dissipates 167 mW. L1 may saturate in a transient. Verify pulse heating.','U1, D3|700 V U1, 600 V D3, 1 A, 25 ns, 20 A surge|Allow SW spikes to 410 V in normal use. Screen for 550 V under surge. D3 loss about 57 mW nominal full load.','L2, L3|Each 1.5 mH, 4.38 Ω max at 20 °C, 0.54 A saturation, 0.32 A heating|≤0.31 A modeled peak and 0.121 A RMS. At 12 Ω total hot, each dissipates ≤88 mW copper loss. Verify winding impulse and AC core loss.','C6, C7, C8|50 V ceramics. 10 V polymer, 32 mΩ, 2.6 A at 100 kHz|C6 ≤5.5 V, C7 about 0–2.8 V to SW. C8 ≤5.5 V, estimated ripple <0.13 A. At 120 Hz the ripple rating is 130 mA.','U2, U3, R1–R6|U2 35 V, 50 mA, 3.75 kV test. TL431 36 V, 100 mA. 0.1 W chips|Phototransistor ≤5.5 V. LED branch normally <10 mA. R3 ≤33 mW at 10 mA, other resistors <10 mW. No optocoupler safety barrier claimed.','D4, Q1, R7–R9|6.2 V 0.5 W, SCR 4 A / 30 A pulse. 1 Ω 2 W, 100 Ω and 1 kΩ 0.1 W|Standby leakage only. R9 shunts the gate. With 5 mA, D4  [... 86 more characters]
p('Check at 50 °C inside the case. U1 at 0.32 W and 134.4 K/W reaches about 93 °C, below 125 °C. This allowance includes 30 kHz × 7 µJ, bias and conduction. D3 at 0.10 W and assumed 150 K/W reaches 65 °C. At 0.121 A, choke DC heating scales to 40(0.121/0.32)² = 5.7 K plus core and board heating. Check U1 <110 °C, chokes <100 °C, cans <85 °C and F1–F3 <90 °C in normal operation.')
page(5,'Losses and model fidelity')
p('Values below are design estimates at 230 V, 50 Hz. The loss breakdown uses a 318 V bus, 3.3 mA internal output load, 225 mA peak, 7.8 Ω winding resistance and the event model packet rate. It does not include the equipment powered by the board.')
tbl([259,87,87,87],['Power in mW unless stated|0 mA|20 mA|50 mA','External output|0|100|250','Output bias and feedback|16.5|16.5|16.5','D3 forward loss|3.5|25.1|57.3','L2 and L3 copper|4.1|30.3|69.4','U1 conduction|0.5|3.5|8.0','Switching and recovery|1.5|11.5|25.8','U1 supply, optical return and HV leakage|53.4|55.3|57.9','Bulk leakage and MOV|4.2|4.2|4.2','Line path, rectifiers and filter|1|6|6','Core loss allowance|0.9|6.6|14.7','C8 ESR|0.02|0.11|0.19','Estimated input|85.7|259.0|509.9','Efficiency|—|38.6%|49.0%'])
p('D3 uses ST’s 1.03 Iavg + 0.27 Irms² expression. Use 44 Ω × Irms² × 6.5/318 for U1, 3.5 µJ per switch event and 2 µJ per packet for both cores. Typical inductor RMS current is 23, 62 and 94 mA at 0.44, 3.28 and 7.36 kHz. VDD charges from HVIN. Allow 58–72 µA quiescent, 104 µA optical bias, 6 µA HV leakage, 10 µA typical reservoir leakage and 1 mW for RV1. These leakage and energy allowances need measurement.')
h('What the numerical checks cover')
p('model.py uses 0.5 µs time steps and charge correction during a current-limited ramp. It freewheels through D3 until zero current and skips pulses above the sensed voltage. Following the behavior in TI §7.4.5 it varies off-time between 18.8 and 270 µs by a factor of 1.45 depending on whether the pulse exceeded 500 ns. The exact internal step sequence is proprietary. This factor is a modeling assumption.')
p('The grid uses 250/320/365 V, 140/220/310 mA peaks, five inductances from 1.68 to 3.6 mH, 340/564 µF, five total loads from 1 to 60 mA, 80 mΩ ESR, 5/12 Ω, and two thresholds. Delays are 55 µs to inhibit and 85 µs to release. The last 50 ms of each 210 ms run gives 4.783–5.312 V and ≤115.9 mV p-p. These are sampled corners. Test the full load sweep, especially near the mode transition.')
page(6,'Single-component faults')
p('The design objective is no ignition. A fault may destroy components, open the supply or damage the load. The unit is never touch-safe. Single faults below are considered separately, without a second independent fault or a simultaneous immunity test. Consequential damage must be checked on samples.')
tbl([92,180,248],['Part|Open|Short / containment mechanism','F1, F2, F3|Downstream power stops. F3 leaves the reservoir live.|Bypasses part of the inrush or damping resistance. F1 short leaves a healthy MOV on mains, 47 Ω before RAW. Verify one worst-phase plug-in.','RV1|Continued operation, no rated clamp.|F1 alone limits the AC short to about 2.7 A RMS and fuses.','D1 or D2|No charging.|Other rectifier takes all reverse voltage. No reverse charging of the cans.','C1, C2, C3|Less hold-up or bypass. Loss of one bulk capacitor still supports normal line.|RAW short, F1 and F2 heat from rectified current. The other can discharges locally, up to 0.36 J.','L1, R10|R10 takes over if L1 opens. Open R10 removes damping.|Bypassed filter choke. No new DC path across line.','C4 or C5|Other remains as BUS bypass.|F1–F3 see rectified fault. F3 limits discharge from RAW. L1 may saturate or fail open.','U1, C6|Loss of drive or erratic switching. Crowbar covers loss of control.|Drain to SW drives Q1 into conduction via L2/L3. Drain to local logic can destroy U1 and feedback passives. C6 short holds VDD low. Inspect failed IC for tracking.','D3|Inductive turn-off can destroy U1. Test ensuing short as above.|U1 drives into a short, enters overload or fails. F1 clears sustained bus fault.','L2 or L3|Output lost. Inspect turn-off kick.|Other choke remains. Short-pulse protection may reduce power. Q1 covers overvoltage.','C8, output|Large ripple or loss of load. Q1 can trip.|U1 extends off-time under overload. Check sustained temperature.','U2, U3, C7, R1–R6|Either inhibits switching or loses regulation. R6 open tends low. R5 open tends high.|Feedback stuck high stops power. Stuck low trips Q1. R3 short removes LED limiting. Inspect LED and reference for secondary failure. Test opto pin bridges.','Q1, D4, R7–R9|Healthy main control, loss of backup protection or nuisance trip.|D4 short can trigger Q1. Q1 short applies 1 Ω load. R7 or R8 short leaves the independent main loop. R9 short di [... 26 more characters]
p('At 207 V and about 198 Ω maximum hot series fault path, a hard downstream short gives roughly 0.72 A RMS after diode drops. F1 rated current √(1/100) = 0.10 A. Hongda §9 specifies ≤60 s at 7× under its test conditions. The margin is narrow. A half-wave fault, component heating and fault arcing can change clearing. See next page for approval limits.')
page(7,'Protection and verification limits')
h('Fault energy and release conditions')
p('At the high crest the largest bulk energy is ½ × 11.28 µF × 358² = 0.723 J. A cold plug-in at the crest produces ≤2.62 A. F1 takes about 0.49 J with nominal resistance division. Hongda specifies a repeated on/off test with 10 µF default and a combination-wave test procedure. It does not give an unconditional pulse-energy curve or a certified breaking capacity for these exact conditions.')
p('F1 is the fuse, not an ordinary resistor. It has flame-retardant coating. Its 250 V working-voltage entry does not establish post-fusing interruption performance at 253 V. Confirm the ordered grade passes both fusing and surge requirements. Hongda §9 exempts certain lightning products from fuse assessment. Verify no flame, ejection, re-strike or board carbonization on both 207 V and 253 V fault tests. In particular check high-resistance consequential faults below the 7× point.')
p('For loss of feedback, SCR trigger current ≤200 µA at 25 °C plus 0.8 mA in R9 is below the 5 mA trigger budget. With 564 µF at 8.2 V, initial discharge through R7 is <8.4 A and 19 mJ. With a hard U1 short, F3 limits the additional RAW discharge to <18 A. Check R7 pulse integrity and Q1 latching through rectifier zero crossings. No claim of fail-safe voltage for the connected load.')
h('Copper and bare metal')
tbl([225,130,165],['Distance class|Check floor|Minimum found','L before protection|1.50 mm|2.50 mm','AC / rectified and mixed high stress|0.88 mm|1.05 mm','Reservoir, bus and intermediate choke|0.69 mm|0.854 mm','Other switching to return|0.51 mm|0.791 mm','Tracking or low differential|0.17 mm|0.230 mm'])
p('At 253 V, line to N calls for 0.427 mm of surface, 358 V to N about 0.658 mm and √(253² + 358²) = 438 V about 0.845 mm. BUS to SW is approximately the DC bus RMS. SW to N has low duty and shares its waveform with VDD, COL and FB. LX uses the more conservative DC class. The clamp allows a 0.5 mm air floor. PD1, category II, functional only. No solder-mask credit.')
p('verify.py compares pad shapes, track capsules, via barrels and terminal envelopes. It uses bounding rectangles on horizontal cylinders and vertical interval separation. Check the reflowed can skirts and lead stand-off against the model. KiCad DRC found zero issues and zero unrouted connections. All 79 pads reconcile to the Gerber X2 flashes. No creepage claim is made for shock protection.')
page(8,'Conducted noise and test plan')
h('Differential attenuation')
p('The 147 Ω input path isolates the reservoir from the line. C3 bypasses bulk ESR, F3 and R10 damp L1, and C4–C5 supply the switch edge current. D3 returns directly to C4. The high dV/dt copper is short and there is no switched pour. Keep the output pair short and close to one another in the finished enclosure.')
p('A screening model uses the conducting interval of D1 and D2, two 50 Ω LISN arms, a 2 mA harmonic at BUS and Zs = 25 Ω + (jω·1 mH ∥ 150 Ω). Za is the parallel combination of the series ESR and reservoir, C3 and 247 Ω. The predicted single-port voltage is 50 × 0.002 × |Za/247| / |1 + jω(C4 + C5)(Zs + Za)|.')
tbl([110,150,150,110],['Frequency|50 nF each, 3 Ω|20 nF each, 10 Ω|AV target¹','150 kHz|37.1 dBµV|55.0 dBµV|59 dBµV','300 kHz|30.8 dBµV|48.5 dBµV|51.5 dBµV','500 kHz|25.8 dBµV|43.3 dBµV|46 dBµV','1 MHz|18.0 dBµV|34.8 dBµV|46 dBµV'])
p('¹ Engineering targets for household appliance mains ports, using the class limits illustrated in test report C1S1802078-E180078, p.13. Apply the edition and operating conditions appropriate to the final appliance. This estimate excludes receiver weighting, self-resonance, common-mode currents and wiring capacitance. It cannot establish compliance.')
h('Bench gates before production')
p('1   In a protected mains laboratory, use suitably rated isolated differential instrumentation and a floating load. Sweep line, phase of application, temperature and 0–50 mA. Include startup into a constant-current sink and restart after brownout. Record current, ripple at the pads, U1 VDD/FB, reverse recovery and switching spikes. Check U1 during any interval above 400 V, where TI advises discontinuous mode.')
p('2   Repeat both surge signs at multiple line phases including positive and negative crests, near diode turn-off, at cold and after thermal soak. Record terminal and bus voltages, fuse resistance shift, varistor leakage and startup. Check the inductor insulation system with the manufacturer. The catalog does not specify repetitive high-voltage pulse capability of the single windings.')
p('3   Run destructive open/short tests in a containment fixture, check enclosure temperatures and vent paths, then measure both mains conductors with the actual harness over 150 kHz–30 MHz using quasi-peak and average detectors. No external filter is assumed.')
p('References and test/model files are indexed in README.md. Key design data are TI SLUSC05D §§6–9 and Fig. 28, TI SLVS543S §6.13, ST STTH112 and STTH1R06, Lite-On LTV-357T and the manufacturer sheets keyed by supplier code in the design directory.')
print('bottom',y)
c.save()
PY
.venv/bin/python report.py`)
```

</details>

<details>
<summary>Output: exec (12 lines)</summary>

```
Script completed
Wall time 0.2 seconds
Output:

bottom 617.3000000000001
bottom 608
bottom 655.6000000000001
bottom 656.8000000000001
bottom 699.4000000000001
bottom 697.4999999999999
bottom 622.6000000000001
bottom 681.5000000000001
```

</details>

### 135. agent

<details>
<summary>Call: exec await eval(load(''))(`.venv/bin/python - &lt;&lt;'PY' import pymupdf as f for file,page,q in [('calcula...</summary>

`input`:

```
await eval(load(''))(`.venv/bin/python - <<'PY'
import pymupdf as f
for file,page,q in [('calculations',5,'ca'),('calculations',2,'cb'),('pcb',1,'cc'),('schematic',0,'cd')]:
 doc=f.open('../output/'+file+'.pdf')
 doc[page].get_pixmap().save('/tmp/'+q+'.png')
PY`)
await eval(load('i'))("ca","cb","cc")
```

</details>

<details>
<summary>Output: exec (7 lines)</summary>

```
Script completed
Wall time 0.2 seconds
Output:

[image: images/codex_55ce4b6891eaf5f5.png]
[image: images/codex_4fcfeff1225ba978.png]
[image: images/codex_809ee41c04787508.png]
```

</details>

### 136. agent

<details>
<summary>Call: exec await eval(load("i"))('cd')</summary>

`input`:

```
await eval(load("i"))('cd')
```

</details>

<details>
<summary>Output: exec (5 lines)</summary>

```
Script completed
Wall time 0.0 seconds
Output:

[image: images/codex_55a77f7480b9e6df.png]
```

</details>

### 137. agent

<details>
<summary>Call: exec await eval(load(''))(`sed -i "s/label(594,347/label(588,370/;s/label(552/label(552/;s/'F3 22 Ω'/ ...</summary>

`input`:

```
await eval(load(''))(`sed -i "s/label(594,347/label(588,370/;s/label(552/label(552/;s/'F3   22 Ω'/ 'F3   22 Ω'/;s/(799,'DM')/(799,'DM')/;s/:label(x,141,s)/:label(x,164 if s=='DM' else 141,s)/;s/l(491,765,583,765,583,744)/l(491,765,583,765,583,692,630,692,630,787,716,787,716,605)/; /# shunt triangle/,/l(552,765/d" drawing.py
sed -i "s@LIVE OUTPUT     /     N = 0 V     /     Closed, dry appliance only@LIVE OUTPUT     /     0 V IS MAINS NEUTRAL@;s/wrap(s,520)/wrap(s,520,10.45)/;s/q,10,'R',ink,'l');y+=14/q,10.45,'R',ink,'l');y+=15.15/;s/8.45)/8.7)/;s/8.65)/8.9)/;s/Conducted noise and test plan/Conducted noise and test plan/;s/0.462 J/0.462 J/" report.py
.venv/bin/python drawing.py; .venv/bin/python report.py; grep -n 'U3\\|R4\\|K\\x27' drawing.py|tail -7; .venv/bin/python - <<'PY'
import json
print(json.load(open('board.json'))[2]['U1'])
PY
ls -a |tail -46; du -sh .venv`)
```

</details>

<details>
<summary>Output: exec (62 lines)</summary>

```
Script completed
Wall time 0.8 seconds
Output:

bottom 647.3999999999999
bottom 699.6499999999995
bottom 742.6499999999997
bottom 696.4499999999999
bottom 734.0999999999999
bottom 725.8999999999999
bottom 661.8999999999999
bottom 726.5499999999997
108: l(364,654,491,654,491,765,364,765,364,752);dot(364,654);rv(491,706,'R4   680 Ω');label(417,648,'LED')
111: t(606,749,'U3',10,'B');t(601,777,'TL431BQ',10,'B',ink,'r')
[32, 15.55, 180, 'SOIC7', '700V buck', ['SW', 'SW', 'FB', 'VDD', 'BUS', 'BUS', 'X', 'BUS']]
C877742.txt
C99424.pdf
C99424.txt
Live5.pretty
__pycache__
analysis.py
audit.py
board.json
board.py
corners.csv
drawing.py
drc.txt
el.pdf
el.txt
err
fab
fab.sh
fp-lib-table
get.py
jlc_bom.csv
key.pdf
layers.pdf
lib
live.kicad_pcb
live.kicad_prl
map.pdf
model.log
model.py
order.py
orig.cir
parts.py
patch
pcbprint.py
pi.pdf
pi.txt
pi2.pdf
q.py
report.py
step.py
surge.cir
sweep.csv
sweep.py
ti.pdf
ti.txt
traces
verify.py
1.9G	.venv
```

</details>

### 138. agent

<details>
<summary>Call: exec await eval(load(''))(`sed -n '105,114p' drawing.py; ls -l ../output; .venv/bin/python - &lt;&lt;'PY' im...</summary>

`input`:

```
await eval(load(''))(`sed -n '105,114p' drawing.py; ls -l ../output; .venv/bin/python - <<'PY'
import subprocess,json,csv,concurrent.futures
def get(m):
 a=m['lcsc']
 try:
  r=json.loads(subprocess.check_output(['curl','-Ls','https://wmsc.lcsc.com/ftps/wm/product/detail?productCode='+a]))['result']
  return (a,m['mpn'],r['productModel'],r.get('stockNumber'),r.get('brandNameEn'),r.get('pdfUrl',''))
 except:print(a)
with concurrent.futures.ThreadPoolExecutor(8)as ex:
 rr=list(ex.map(get,{r['lcsc']:r for r in csv.DictReader(open('../output/bom.csv'))}.values()))
for r in rr:print(r[:4])
with open('sourcing.csv','w') as f:
 w=csv.writer(f);w.writerow(['lcsc','bom_mpn','catalog_mpn','snapshot_stock','brand','url']);w.writerows(rr)
PY
head -4 sourcing.csv; head -10 ../output/cpl.csv; .venv/bin/python -c "import shapely,scipy,numpy,pymupdf,numba;print([s.__version__ for s in (shapely,scipy,numpy,pymupdf,numba)])"`)
```

</details>

<details>
<summary>Output: exec (67 lines)</summary>

```
Script completed
Wall time 1.3 seconds
Output:

 l(236,752,236,766,66,766,66,654,136,654,136,766)
 label(209,781,'FB');label(76,647,'SW');dot(136,766);rv(66,712,'R2  22k');cap(136,712,'C7|2n2')
 l(364,667,364,605,716,605);label(716,595,'V5');rv(364,627,'R3   330 Ω')
 l(364,654,491,654,491,765,364,765,364,752);dot(364,654);rv(491,706,'R4   680 Ω');label(417,648,'LED')
 l(491,765,583,765,583,692,630,692,630,787,716,787,716,605);dot(491,765);label(540,759,'K')
 dv(630,740,'',False,True);l(639,740,658,730,716,730);dot(716,730)
 t(606,749,'U3',10,'B');t(601,777,'TL431BQ',10,'B',ink,'r')
 t(620,714,'1',9);t(618,765,'3',9);t(659,746,'2',9)
 rv(716,661,'R5   2k2');rv(716,759,'R6   2k2');label(684,722,'SENSE');label(716,802,'N')
 rect(838,596,315,182,fade,fade)
total 5128
-rw-r--r-- 1 root root 4986573 Dec 29 03:38 assembly.step
-rw-r--r-- 1 root root    5406 Dec 29 03:39 bodies.csv
-rw-r--r-- 1 root root    1514 Dec 29 03:39 bom.csv
-rw-r--r-- 1 root root   70390 Dec 29 03:45 calculations.pdf
-rw-r--r-- 1 root root     732 Dec 29 03:39 cpl.csv
-rw-r--r-- 1 root root     285 Dec 29 03:39 design.json
-rw-r--r-- 1 root root   10818 Dec 29 03:38 gerbers.zip
-rw-r--r-- 1 root root    1955 Dec 29 03:39 netlist.csv
-rw-r--r-- 1 root root   93862 Dec 29 03:41 pcb.pdf
-rw-r--r-- 1 root root   50757 Dec 29 03:45 schematic.pdf
-rw-r--r-- 1 root root     409 Dec 29 03:39 voltages.csv
('C46656396', 'RXF-1WS-100R-J-0309', 'RXF-1WS-100R-J-0309', 5050)
('C50396504', 'SMDMOV3225K431KL', 'SMDMOV3225K431KL', 370)
('C46656395', 'RXF-1WS-47R-J-0309', 'RXF-1WS-47R-J-0309', 2400)
('C131297', 'STTH112A', 'STTH112A', 22030)
('C53446705', 'JVL450V4R7M10X10', 'JVL450V4R7M10X10', 1035)
('C46656393', 'RXF-1WS-22R-J-0309', 'RXF-1WS-22R-J-0309', 23200)
('C467163', 'SMNR8040-102MT', 'SMNR8040-102MT', 35200)
('C692295', 'FM32X104K631EGG', 'FM32X104K631EGG', 10490)
('C181486', 'UCC28880DR', 'UCC28880DR', 2394)
('C13337', 'STTH1R06A', 'STTH1R06A', 10850)
('C168166', 'FNR8065S152MT', 'FNR8065S152MT', 655)
('C5246516', 'HV1A477M0607PZ', 'HV1A477M0607PZ', 6255)
('C119091', 'LTV-357T-C', 'LTV-357T-C', 362140)
('C14663', 'CC0603KRX7R9BB104', 'CC0603KRX7R9BB104', 1761900)
('C77033', 'GRM1885C1H222JA01D', 'GRM1885C1H222JA01D', 62900)
('C31850', '0603WAF2202T5E', '0603WAF2202T5E', 1337800)
('C23138', '0603WAF3300T5E', '0603WAF3300T5E', 1042300)
('C23228', '0603WAF6800T5E', '0603WAF6800T5E', 89600)
('C190245', 'TL431BQDBZR', 'TL431BQDBZR', 26745)
('C4190', '0603WAF2201T5E', '0603WAF2201T5E', 1303200)
('C50229447', 'X0402M-TO-252', 'X0402M-TO-252', 2480)
('C2941595', 'RMH25FE1R00', 'RMH25FE1R00', 129590)
('C173405', 'BZT52C6V2', 'BZT52C6V2', 128500)
('C22775', '0603WAF1000T5E', '0603WAF1000T5E', 1916800)
('C21190', '0603WAF1001T5E', '0603WAF1001T5E', 4390800)
('C877742', 'RC2512FK-07150RL', 'RC2512FK-07150RL', 2580)
lcsc,bom_mpn,catalog_mpn,snapshot_stock,brand,url
C46656396,RXF-1WS-100R-J-0309,RXF-1WS-100R-J-0309,5050,Hongda,https://datasheet.lcsc.com/datasheet/pdf/affe00956ee080e21b20ae9172b45b7d.pdf?productCode=C46656396
C50396504,SMDMOV3225K431KL,SMDMOV3225K431KL,370,STE,https://datasheet.lcsc.com/datasheet/pdf/41744cd78549de184afc058840b5efc2.pdf?productCode=C50396504
C46656395,RXF-1WS-47R-J-0309,RXF-1WS-47R-J-0309,2400,Hongda,https://datasheet.lcsc.com/datasheet/pdf/ba24b6b8adf1788bd3ef1e9b3e4bb853.pdf?productCode=C46656395
Designator,Mid_X,Mid_Y,Layer,Rotation
F1,10,27.4,Top,0
RV1,7.85,20.2,Top,0
F2,6.4,14.5,Top,0
D1,15.5,14.5,Top,180
D2,22.4,14.5,Top,180
C1,6.55,6,Top,180
C2,20.55,6,Top,180
F3,19.95,18.75,Top,180
L1,21.65,25.45,Top,0
['2.2.0', '1.18.1', '2.5.5', '2.3', '0.68.1']
```

</details>

### 139. agent

All 26 unique part numbers matched the LCSC catalog, and the stock snapshot covered 50 boards. I’m finishing the order package and flagging the checks that depend on hardware or the fabricator, including fuse clearing at 253 V, cold surge behavior, and the placement preview.

<details>
<summary>Call: exec await eval(load(''))(`cat >extra &lt;&lt;'PY' page(9,'Feedback and protection fault detail') p('Read th...</summary>

`input`:

```
await eval(load(''))(`cat >extra <<'PY'
page(9,'Feedback and protection fault detail')
p('Read this table with the energy and temperature limits on pages 4, 6 and 7. A high command means that the controller continues delivering pulses and the D4/Q1 path must operate. A low command means reduced voltage or shutdown. Tests must include open leads, bridged adjacent IC pins and a short across each two-terminal device.')
tbl([98,200,222],['Designator|Open circuit|Short circuit','R1|No optical pull-up. High command.|U2 can pull FB near VDD. Larger peak C7 charging current. Check VDD cycling and FB stress.','R2|FB can retain charge. Reduced or erratic delivery. Q1 backs up loss of feedback.|FB held at SW. High command.','R3|No LED drive. High command.|Current depends on U3 and the loop. The LED can fail. Any ensuing high command trips Q1.','R4|U3 minimum current no longer guaranteed at threshold. Check oscillation and Q1.|LED bypassed. High command.','R5|Reference input goes low. High command.|Reference sees full V5. Low command around 2.5 V or the LED headroom limit.','R6|Reference tracks V5 through R5. Low command.|Reference grounded. High command.','U2|Either side open prevents inhibition. High command.|LED short gives high command. C–E short inhibits U1. A barrier bridge can apply SW to the load. Verify destructive consequences in containment.','U3|Cathode or anode open gives high command. Floating REF is indeterminate.|K–A short lights U2 and tends low. REF–A gives high command. REF–K makes a fixed shunt with LED threshold.','C7|Reduced noise immunity. False skips or excess pulses possible.|FB held at SW. High command.','D4|Protection inactive with steady normal feedback.|Q1 triggers early. R8 limits gate drive.','R7|Disables the SCR anode path.|Removes current limiting. No trigger under normal conditions.','R8|No gate drive from D4.|Lower trip voltage. D4 still blocks at 5 V.','R9|Nuisance triggering possible through leakage.|Gate held low. Protection inactive.','Q1|No crowbar. Normal regulation.|A–K short gives a sustained 1 Ω load. A–G can turn on the gate via R7. G–K disables backup protection.'],8.75)
p('Fault tests are essential for real multi-pin failure paths. A bolted-short calculation does not bound how a damaged die, a punctured capacitor or a resistive arc dissipates energy. The enclosure and harness must also tolerate the end state.')
PY
sed -i '/^print(.bottom/i # MORE' report.py
sed -i '/^# MORE/r extra' report.py
.venv/bin/python report.py
sed -i 's/85\\.71/85.71/' analysis.py
cat >../output/README.md <<'EOF'
# N5 · mains-referenced 5 V supply · A1

**Danger — all four wire lands and the load are live.** This board is for a closed, clean, dry appliance. Its safety against electric shock depends on the complete enclosure. Treat neutral as hazardous even with correctly polarized wiring. Never connect an exposed connector, programmer, earthed oscilloscope ground or user-accessible interface. The reservoir can retain charge after unplugging. There is no timed discharge guarantee.

The package is prepared for a 50-piece engineering build. It includes the assembly files, a checked layout and analytical estimates. Hardware qualification is still open. No order was submitted.

## How it works

J1 feeds a half-wave rectifier through a **fusible wirewound resistor F1** and the surge network. J2 and J4 are the same copper net, N. Two 1,200 V diodes face the same way so either can block the whole reverse voltage. Two upright 450 V reservoirs share ripple current. C3, F3, L1, R10 and C4–C5 form the on-board differential filter. R10 limits ringing when high-frequency reservoir impedance rises.

U1 is a high-side buck. Its GND pins move with SW. D3 carries current from neutral during the off interval. Series chokes L2 and L3 give the current limiter time to respond, including at high line. U3 senses the actual output and U2 translates that signal to U1. The two sides share a mains circuit. The optocoupler does not isolate the load. The sensing network draws a small minimum load. D4 and Q1 provide an independent overvoltage crowbar. This protection can sacrifice the supply and does not guarantee downstream electronics will survive a fault.

## Order and assembly

* Order the single design from \`gerbers.zip\` at 55 × 30 mm, two copper layers, 1.6 mm flame-retardant FR-4, 1 oz finished copper, plated holes, tented vias, top paste and top legend. ENIG or lead-free HASL. Allow the assembler to panelize. Do not scale the Gerbers.
* Use **top assembly only**, 33 placements per board. \`bom.csv\` has the requested individual records. The grouped JLCPCB import file is [jlc_bom.csv](../design/jlc_bom.csv). Use it with \`cpl.csv\`. All 26 MPNs matched the catalog at design time. [sourcing.csv](../design/sourcing.csv) contains the stock snapshot and source links. Confirm allocation in the JLCPCB quote. U1 is NRND in TI’s current order table. No generic substitution for the fuse elements, MOV, recovery diode, optocoupler rank or SCR.
* JLCPCB coordinates are millimetres from the lower left, looking at the top. Positive rotation is counterclockwise. CPL uses supplier-reference orientations where identifiable, including U1 at 90° and U3 at 270°. The footprints themselves were drawn from package data. The [JLCEDA/EasyEDA Official Library](https://easyeda.com/) ([JLCEDA](https://lceda.cn/)) was consulted for zero-angle checks. Q1 uses tab up at 0° and RV1 has horizontal terminations at 0°. Those two library zeros could not be retrieved. Inspect JLCPCB’s placement preview against page 1 of \`pcb.pdf\` before accepting any rotation correction.
* C1, C2 and C8 positive ends face right. D1–D3 bands face right. D4 band faces left. U1 and U2 pin 1 face lower right. U1’s absent site lies on the left, just above the lower left pad. TI calls the lower left drain pin 8. U3 pin 1 is lower left. Q1 has its tab toward the top edge and gate at lower right. Use the package outline and pad map as the orientation authority.
* Request a qualified reflow profile compatible with the high-voltage JVL cans. Their body limit is 240 °C peak, 60 s above 200 °C, 50 s above 217 °C and 30 s above 230 °C. Avoid a second pass. Check seating, solder bridges and the positive-lead clearance to can metal. No stacking, adhesive, lead forming or hand-installed board components are needed.
* Solder insulated wires into the 1.30 mm finished holes. J1 is L, J2 is N, J3 is +5V and J4 is 0V. Keep insulation close to each land. Route and strain-relieve the wires in the case. No loose strands or exposed conductor crossing the board. Maintain 1.5 mm of air around all line metal and 0.5 mm after the clamp, plus the surface distances in the brief.
* Board plus component envelopes measure **55 × 30 × 13.1 mm**. Allow space for solder, mounting, wiring and at least 2 mm above each capacitor vent. The STEP file and \`bodies.csv\` are simplified engineering envelopes. The negative-net metal can starts above the insulating base. Package cavities, sleeves, solder fillets, under-mould lead shapes and flexible wires are not detailed. The capacitors use the maximum catalog height with a conservative base footprint.

## Verification and release

The [layout source](../design/live.kicad_pcb) has zero KiCad DRC violations and zero unconnected items. The 79 pad records in \`netlist.csv\` were exported from a reloaded board and reconciled against the copper Gerber. Voltage ranges are engineering envelopes at 253 V after startup, including packet excursions and switching allowances. MID can float between the two rectifiers. Its range assumes no reliable sharing. CSV ranges are not simultaneous differential stresses. See \`calculations.pdf\` for RMS spacing, thermal estimates, modeled tolerances and fault responses.

**Before releasing for use**, a qualified mains laboratory must verify the following.

1. Test cold and hot starts under a constant 50 mA load, no-load regulation, the complete load sweep and ripple. Check dynamics of the real controller, U2 low-current CTR, C8 impedance, VDD, peak current and recovery spikes. Verify magnetic winding pulse ratings and hot saturation.
2. Test IEC 61000-4-5 differential surges of both signs over phase, including rectifier commutation. Confirm reservoir ESR under cold conditions. The high-ESR sensitivity cases in the report exceed the 450 V terminal rating. Check dielectric and terminal stress separately.
3. Obtain the RXF grade’s fuse and surge evidence. F1 is a 100 Ω fuse resistor with a rated continuous current of 100 mA. It is not a conventional 100 mA fuse-link. The data do not establish a 253 V breaking capacity. Confirm repeated crest inrush, protective opening and no flame or re-strike, including the lowest available fault current. Perform the individual fault tests in the report in a containment fixture.
4. Measure 50 °C temperatures in the closed enclosure, then conduct EN 55014-1 LISN tests with the intended harness on both conductors. There is no external EMI filter in the model. No surge, fault, thermal, EMC or regulation result in this package is a physical test result.

## References

The engineering basis includes the [TI UCC28880 data sheet](https://www.ti.com/lit/ds/symlink/ucc28880.pdf), particularly sections 6–9 and Figure 28, [TI TL431BQ](https://www.ti.com/lit/ds/symlink/tl431.pdf), [STTH1R06](https://www.st.com/resource/en/datasheet/stth1r06.pdf), [Hongda RXF](https://datasheet.lcsc.com/datasheet/pdf/affe00956ee080e21b20ae9172b45b7d.pdf), [STE MOV](https://datasheet.lcsc.com/datasheet/pdf/41744cd78549de184afc058840b5efc2.pdf), and [an EN 55014-1 conducted-emission test example](https://www.nirey.com.tw/wp-content/uploads/2019/06/C1S1802078-E180078-Nirey-KE-500-180307-EN-55014-1-2-Category-I-AC.pdf#page=13). The remaining manufacturer sheets are indexed by MPN in the sourcing file.
EOF
wc -l ../output/README.md`)
```

</details>

<details>
<summary>Output: exec (14 lines)</summary>

```
Script completed
Wall time 0.2 seconds
Output:

bottom 647.3999999999999
bottom 699.6499999999995
bottom 742.6499999999997
bottom 696.4499999999999
bottom 734.0999999999999
bottom 725.8999999999999
bottom 661.8999999999999
bottom 726.5499999999997
bottom 765.55
36 ../output/README.md
```

</details>

### 140. agent

<details>
<summary>Call: exec await eval(load(''))(`ls -lha /app/design|tail -60; sed -n '1,110p' board.py|tail -48; cat fab.sh...</summary>

`input`:

```
await eval(load(''))(`ls -lha /app/design|tail -60; sed -n '1,110p' board.py|tail -48; cat fab.sh; ls -lah /mnt/data; grep '0.17\\|X' verify.py |head -10; du -sh *.pdf |sort -rh|head`)
```

</details>

<details>
<summary>Output: exec (134 lines)</summary>

```
Script completed
Wall time 0.0 seconds
Output:

-rw-r--r-- 1 root root  17K Dec 29 03:25 C53446704.txt
-rw-r--r-- 1 root root 451K Dec 29 03:26 C53446705.pdf
-rw-r--r-- 1 root root  17K Dec 29 03:26 C53446705.txt
-rw-r--r-- 1 root root 3.8M Dec 29 03:26 C692295.pdf
-rw-r--r-- 1 root root  88K Dec 29 03:26 C692295.txt
-rw-r--r-- 1 root root 2.4M Dec 29 03:25 C693448.pdf
-rw-r--r-- 1 root root  25K Dec 29 03:25 C693448.txt
-rw-r--r-- 1 root root 620K Dec 29 03:25 C7084165.pdf
-rw-r--r-- 1 root root  37K Dec 29 03:25 C7084165.txt
-rw-r--r-- 1 root root 1.9M Dec 29 03:28 C721140.pdf
-rw-r--r-- 1 root root  59K Dec 29 03:28 C721140.txt
-rw-r--r-- 1 root root 458K Dec 29 03:37 C877742.pdf
-rw-r--r-- 1 root root  53K Dec 29 03:37 C877742.txt
-rw-r--r-- 1 root root 308K Dec 29 03:35 C99424.pdf
-rw-r--r-- 1 root root 7.1K Dec 29 03:35 C99424.txt
drwxr-xr-x 2 root root 4.0K Dec 29 03:39 Live5.pretty
drwxr-xr-x 2 root root 4.0K Dec 29 03:45 __pycache__
-rw-r--r-- 1 root root  700 Dec 29 03:46 analysis.py
-rw-r--r-- 1 root root  655 Dec 29 03:41 audit.py
-rw-r--r-- 1 root root 8.4K Dec 29 03:39 board.json
-rw-r--r-- 1 root root  11K Dec 29 03:42 board.py
-rw-r--r-- 1 root root 262K Dec 29 03:39 corners.csv
-rw-r--r-- 1 root root 7.1K Dec 29 03:45 drawing.py
-rw-r--r-- 1 root root  487 Dec 29 03:38 drc.txt
-rw-r--r-- 1 root root 535K Dec 29 03:28 el.pdf
-rw-r--r-- 1 root root  41K Dec 29 03:28 el.txt
-rw-r--r-- 1 root root  929 Dec 29 03:34 err
-rw-r--r-- 1 root root 2.4K Dec 29 03:46 extra
drwxr-xr-x 2 root root 4.0K Dec 29 03:34 fab
-rw-r--r-- 1 root root  539 Dec 29 03:34 fab.sh
-rw-r--r-- 1 root root  138 Dec 29 03:34 fp-lib-table
-rw-r--r-- 1 root root  827 Dec 29 03:25 get.py
-rw-r--r-- 1 root root  945 Dec 29 03:42 jlc_bom.csv
-rw-r--r-- 1 root root  69K Dec 29 03:41 key.pdf
-rw-r--r-- 1 root root  28K Dec 29 03:38 layers.pdf
-rw-r--r-- 1 root root  146 Dec 29 03:34 lib
-rw-r--r-- 1 root root  77K Dec 29 03:39 live.kicad_pcb
-rw-r--r-- 1 root root 2.3K Dec 29 03:32 live.kicad_prl
-rw-r--r-- 1 root root 5.8K Dec 29 03:38 map.pdf
-rw-r--r-- 1 root root 1.3K Dec 29 03:39 model.log
-rw-r--r-- 1 root root 2.2K Dec 29 03:38 model.py
-rw-r--r-- 1 root root  386 Dec 29 03:42 order.py
-rw-r--r-- 1 root root  695 Dec 29 03:36 orig.cir
-rw-r--r-- 1 root root  388 Dec 29 03:29 parts.py
-rw-r--r-- 1 root root  499 Dec 29 03:32 patch
-rw-r--r-- 1 root root 2.6K Dec 29 03:41 pcbprint.py
-rw-r--r-- 1 root root 9.9K Dec 29 03:24 pi.pdf
-rw-r--r-- 1 root root 121K Dec 29 03:24 pi.txt
-rw-r--r-- 1 root root 1.6M Dec 29 03:24 pi2.pdf
-rw-r--r-- 1 root root  416 Dec 29 03:38 q.py
-rw-r--r-- 1 root root  24K Dec 29 03:46 report.py
-rw-r--r-- 1 root root 3.9K Dec 29 03:45 sourcing.csv
-rw-r--r-- 1 root root 2.2K Dec 29 03:36 step.py
-rw-r--r-- 1 root root  709 Dec 29 03:36 surge.cir
-rw-r--r-- 1 root root 5.3K Dec 29 03:36 sweep.csv
-rw-r--r-- 1 root root 1.1K Dec 29 03:35 sweep.py
-rw-r--r-- 1 root root 844K Dec 29 03:23 ti.pdf
-rw-r--r-- 1 root root 154K Dec 29 03:23 ti.txt
-rw-r--r-- 1 root root 2.9K Dec 29 03:37 traces
-rw-r--r-- 1 root root 2.3K Dec 29 03:39 verify.py
def fuse(i,x,y,a,N):
 v='100' if i==1 else '47' if i==2 else '22';part('F'+str(i),x,y,a,'MELF-0309',v+'R fusible 1W','RXF-1WS-'+v+'R-J-0309',46656396 if i==1 else 46656395 if i==2 else 46656393,N)
 pair(3.95,2.75,3.9);solid(0,0,0,5.1,3.6,3.6,0,'x')
 for j,t in enumerate([-1,1],1):solid(t*3.65,0,0,2.2,3.6,3.6,j,'x')
def diode(i,x,y,a,N):
 z=i==4
 part('D'+str(i),x,y,a,'SOD-123' if z else 'SMA',*([('1200V 1A','STTH112A',131297)]*2+[('600V 1A 25ns','STTH1R06A',13337),('6V2','BZT52C6V2',173405)])[i-1],N)
 pair(*((1.7,1.1,1.1) if z else (2.05,1.7,1.95)))
 solid(0,0,.15,2.8 if z else 4.6,1.8 if z else 2.95,1.1 if z else 2.35)
 for j,t in enumerate([-1,1],1):solid(t*(1.63 if z else 2),0,0,.65 if z else 1.6,.7 if z else 1.7,.42,j)
def cap(i,x,y,a):
 big=i<3
 part('C'+str(i),x,y,a,'V10x10.5' if big else 'V6.3x7.7',*(('4u7 450V','JVL450V4R7M10X10',53446705) if big else ('470u 10V','HV1A477M0607PZ',5246516)),'RAW N' if big else 'V5 N')
 d,s,h,p,b,w=(10.5,10.8,11.5,4.4,3.25,2) if big else (6.8,6.8,7.9,2.85,2.9,1.5)
 pair(p,b,w);solid(0,0,.2,s,s,1);solid(0,0,1.2,d,d,h-1.2,2,'z')
 for j,t in enumerate([-1,1],1):solid(t*(3.8 if big else 2.25),0,0,3.8 if big else 2.85,1.2 if big else .8,.32,j)
def coil(i,x,y,a,N):
 part('L'+str(i),x,y,a,*(('SMNR8040','1mH','SMNR8040-102MT',467163) if i==1 else ('FNR8065','1.5mH','FNR8065S152MT',168166)),N)
 pair(3,2.2,7.5);solid(0,0,.55,8.3,8.3,3.45 if i==1 else 5.95)
 for j,t in enumerate([-1,1],1):solid(t*3,0,0,2.3,6.6,.55,j)
for i,(x,y,n,v) in enumerate([(2,27.4,'L','L'),(2,22.4,'N','N'),(53,3,'V5','+5V'),(53,8,'N','0V')],1):
 part('J'+str(i),x,y,0,'Wire',v,'',0,n);pad(1,0,0,2.5,2.5,1.3)
fuse(1,10,27.4,0,'L AC')
part('RV1',7.85,20.2,0,'MOV3225','275VAC','SMDMOV3225K431KL',50396504,'N AC')
pair(4,3.45,4.4);solid(0,0,.25,8.2,6.5,4.55)
for i,t in enumerate([-1,1],1):solid(3.5*t,0,0,1.7,3.3,.38,i)
fuse(2,6.4,14.5,0,'AC LIM')
diode(1,15.5,14.5,180,'MID LIM')
diode(2,22.4,14.5,180,'RAW MID')
cap(1,6.55,6,180);cap(2,20.55,6,180)
fuse(3,19.95,18.75,180,'RAW DM')
coil(1,21.65,25.45,0,'DM BUS')
hv(3,29.1,4.2,90,'N RAW')
hv(4,27.55,12.35,90,'N BUS')
hv(5,29.7,20.7,0,'BUS N')
part('U1',32,15.55,180,'SOIC7','700V buck','UCC28880DR',181486,'SW SW FB VDD BUS BUS X BUS')
# pin 7 omitted. Rotate 180
rot=180;parts[ref]=(*parts[ref][:2],180,*parts[ref][3:]);cpl[-1]=('U1',32,15.55,'Top',180)
solid(0,0,.15,3.98,5,1.6)
for i in [1,2,3,4,5,6,8]:
 t=-1 if i<=4 else 1;y=1.27*(2.5-i if t<0 else i-6.5)
 pad(i,t*2.7,y,1.55,.62);solid(t*2.54,y,0,1.12,.51,.95,i)
diode(3,32,11.15,180,'SW N')
coil(2,36,4.9,0,'SW LX')
coil(3,45,4.9,0,'LX V5')
cap(8,49.25,13.55,180)
# opto LED on right
part('U2',38.4,21.85,180,'SOP4','CTR C','LTV-357T-C',119091,'LED K FB COL')
set -eu
.venv/bin/python board.py
kicad-cli pcb drc live.kicad_pcb -o drc.txt --exit-code-violations
mkdir -p fab
kicad-cli pcb export gerbers live.kicad_pcb --use-drill-file-origin -l F.Cu,B.Cu,F.Paste,F.Mask,B.Mask,F.Silkscreen,Edge.Cuts -o fab/
kicad-cli pcb export drill live.kicad_pcb --drill-origin plot -o fab/
(cd fab && zip -q -j ../..//output/gerbers.zip *.g?? *.drl)
kicad-cli pcb export pdf live.kicad_pcb --mode-multipage --scale 4 -l F.Cu,B.Cu,F.Silkscreen --cl Edge.Cuts --black-and-white --no-property-popups -o layers.pdf
ls: cannot access '/mnt/data': No such file or directory
  if l.startswith("X") and "D03" in l and r:
 print(len(pads),'pad/net records match X2 Gerber')
('N',0,0,'steady'),('V5',4.5,5.5,'steady'),('SW',-10,410,'switching'),('LX',-6,255,'switching'),
6.8M	C168166.pdf
6.8M	C168153.pdf
6.4M	C18222134.pdf
5.1M	C2832332.pdf
5.0M	C112479.pdf
3.8M	C692295.pdf
3.4M	C2839551.pdf
3.0M	C190245.pdf
2.5M	C5246516.pdf
2.4M	C693448.pdf
```

</details>

### 141. agent

<details>
<summary>Call: exec await eval(load(''))(`cat >finalize.py &lt;&lt;'PY' import pathlib,csv,shutil D=pathlib.Path('/tmp/n5-n...</summary>

`input`:

```
await eval(load(''))(`cat >finalize.py <<'PY'
import pathlib,csv,shutil
D=pathlib.Path('/tmp/n5-notes')
D.mkdir(exist_ok=True)
for a in ['pi.pdf','pi2.pdf','pi.txt','el.pdf','el.txt','ti.pdf','ti.txt','extra','orig.cir','err','patch','map.pdf','parts.py','get.py','q.py','live.kicad_prl','audit.py']:
 p=pathlib.Path(a)
 if p.exists():shutil.move(str(p),str(D/p))
for p in list(pathlib.Path('.').glob('C[0-9]*.txt'))+list(pathlib.Path('.').glob('C[0-9]*.pdf')):shutil.move(str(p),str(D/p))
PY
.venv/bin/python finalize.py
mv finalize.py /tmp/n5-notes/
.venv/bin/python - <<'PY'
from pathlib import Path as P
b=P('board.py').read_text()
b=b.replace("exec(open('traces').read())",P('traces').read_text()).replace("exec(open('lib').read())",P('lib').read_text())
b=b.replace('rot=180;parts[ref]=(*parts[ref][:2],180,*parts[ref][3:]);cpl[-1]=(\\'U1\\',32,15.55,\\'Top\\',180)','')
b=b[:b.index("if __name__=='__main__':")]
x,y=b.split("io=k.PCB_IO_KICAD_SEXPR()")
P('board.py').write_text(x+"if __name__=='__main__':\\n io=k.PCB_IO_KICAD_SEXPR()"+y.replace('\\n','\\n ')+'\\n')
PY
mv lib traces /tmp/n5-notes
sed -i 's#\\.venv/bin/python board.py#python3 board.py#;s#\\.\\./\\.\\./\\/output#../../output#' fab.sh
cat >requirements.txt <<'EOF'
shapely==2.2.0
cadquery==2.8.0
numpy==2.5.5
numba==0.68.1
reportlab==5.2.0
pymupdf
EOF
cat >build.sh <<'EOF'
#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p ../output
bash fab.sh
python3 verify.py | tee check.log
python3 order.py
python3 step.py
python3 drawing.py
python3 pcbprint.py
python3 report.py
python3 analysis.py > energy.log
python3 sweep.py > surge.log
python3 model.py > model.log
EOF
chmod +x build.sh
cat > README.md <<'EOF'
# N5 · sources

See [the assembly and verification notes](../output/README.md) first. These are sources for an engineering build of a live mains module.

Open \`live.kicad_pcb\` with KiCad 10. The project uses a local \`Live5.pretty\` library and \`fp-lib-table\`. The board, individual footprints, parts manifest and geometry originate in \`board.py\`. Coordinates there are Cartesian, with Y measured upward from the lower left. The KiCad auxiliary origin matches that datum. \`drawing.py\` is the editable source of the vector schematic. The schematic is drawn separately from the routed design. There is no native KiCad schematic or ERC result.

## Rebuild

Run from this directory on Linux with KiCad 10.0.9 and its system Python module, ngspice 42, DejaVu fonts and zip. The tested environment uses Python 3.12.3.

\`\`\`sh
uv venv --system-site-packages --python /usr/bin/python3
uv pip install -r requirements.txt
source .venv/bin/activate
./build.sh
\`\`\`

Rebuilding **overwrites the board and exports**, including manual board edits. Keep any board changes in the generator or use KiCad export commands separately. The assembly notes and sourcing snapshot are static. The report includes interpreted numerical results, so after engineering changes review the results and update the drawing and report text explicitly.

* \`fab.sh\` runs board generation, DRC and positive-coordinate Gerber, drill and PDF plots. \`verify.py\` checks every netlist record against the compressed X2 copper file and measures clearances. \`order.py\` groups the order BOM.
* \`step.py\` builds the envelope assembly, drills and lands. It reopens the STEP and checks its size and solids. \`pcbprint.py\` adds the placement key and captions to the vector plots.
* \`surge.cir\`, \`sweep.py\` and \`sweep.csv\` contain the positive-crest transient model, step input sensitivity and results. \`analysis.py\` evaluates energy, set point and loss estimates. The negative-polarity bound is analytical.
* \`model.py\`, \`corners.csv\` and \`model.log\` contain the behavioral control sweep, rectifier charge balance and filter screen. They are not a vendor macro-model. \`report.py\` typesets the interpretation, component checks and single-fault analysis.
* \`sourcing.csv\` gives catalog cross-checks and manufacturer sheet URLs. The design build has no network dependency once the packages are installed.
EOF
source .venv/bin/activate
bash fab.sh; python3 verify.py |tee check.log; python3 order.py; python3 step.py; python3 pcbprint.py; python3 analysis.py > energy.log; python3 sweep.py > surge.log`,5)
```

</details>

<details>
<summary>Output: exec (6 lines)</summary>

```
Script completed
Wall time 0.4 seconds
Output:


4476
```

</details>

### 142. system

<details>
<summary>System prompt</summary>

```
<command_sessions>running 4476 | exited; poll to collect 8277 78183</command_sessions>
```

</details>

### 143. agent

<details>
<summary>Call: exec text(await tools.write_stdin({session_id:4476,chars:'',yield_time_ms:1000}))</summary>

`input`:

```
text(await tools.write_stdin({session_id:4476,chars:'',yield_time_ms:1000}))
```

</details>

<details>
<summary>Output: exec (5 lines)</summary>

```
Script completed
Wall time 5.0 seconds
Output:

{"chunk_id":"3be1f4","wall_time_seconds":5.000561946,"session_id":4476,"original_token_count":235,"output":"Found 0 violations\nFound 0 unconnected items\nSaved DRC Report to drc.txt\nPlotted to 'fab/live-F_Cu.gtl'.\nPlotted to 'fab/live-B_Cu.gbl'.\nPlotted to 'fab/live-F_Paste.gtp'.\nPlotted to 'fab/live-F_Silkscreen.gto'.\nPlotted to 'fab/live-F_Mask.gts'.\nPlotted to 'fab/live-B_Mask.gbs'.\nPlotted to 'fab/live-Edge_Cuts.gm1'.\nCreated file 'fab/live.drl'\nDone.\nPlotted to 'layers.pdf'.\nDone.\n79 pad/net records match X2 Gerber\n33 components / 111 solids\n0.17 (0.23000000000000043, 'R6', 'SENSE', 'wire', 'N')\n0.51 (0.7913397341588156, 'wire', 'N', 'wire', 'SW')\n0.69 (0.8538829052071361, 'via', 'FB', 'via', 'DM')\n0.88 (1.0500000000000007, 'RV1', 'AC', 'F3', 'DM')\n1.5 (2.5, 'J1', 'L', 'J2', 'N')\n26 order lines\n/app/design/.venv/lib/python3.12/site-packages/cadquery/utils.py:82: FutureWarning: save will be removed in the next release.\n  warn(f\"{f.__name__} will be removed in the next release.\", FutureWarning)\nReadback 55.0 30.0 13.1 247 True\n"}
```

</details>

### 144. agent

<details>
<summary>Call: exec await eval(load(''))(`ls -lah; head -30 ../output/cpl.csv; cat check.log; grep -A16 'if __name__'...</summary>

`input`:

```
await eval(load(''))(`ls -lah; head -30 ../output/cpl.csv; cat check.log; grep -A16 'if __name__' board.py; .venv/bin/python - <<'PY'
import pymupdf as f
for n in ['schematic','calculations','pcb']:
 doc=f.open('../output/'+n+'.pdf')
 print(n,len(doc))
 for p in doc:
  assert len(p.get_text())>20
  for z in p.get_text('blocks'):
   assert z[0]>=0 and z[1]>0 and z[2]<p.rect.width and z[3]<p.rect.height,z
PY`)
```

</details>

<details>
<summary>Output: exec (97 lines)</summary>

```
Script completed
Wall time 0.2 seconds
Output:

total 620K
drwxr-xr-x 6 root root 4.0K Dec 29 03:47 .
drwxr-xr-x 1 root root 4.0K Dec 29 03:23 ..
drwxr-xr-x 5 root root 4.0K Dec 29 03:24 .venv
drwxr-xr-x 2 root root 4.0K Dec 29 03:47 Live5.pretty
-rw-r--r-- 1 root root 2.3K Dec 29 03:47 README.md
drwxr-xr-x 2 root root 4.0K Dec 29 03:47 __pycache__
-rw-r--r-- 1 root root  700 Dec 29 03:46 analysis.py
-rw-r--r-- 1 root root 8.4K Dec 29 03:47 board.json
-rw-r--r-- 1 root root  13K Dec 29 03:47 board.py
-rwxr-xr-x 1 root root  297 Dec 29 03:47 build.sh
-rw-r--r-- 1 root root  305 Dec 29 03:47 check.log
-rw-r--r-- 1 root root 262K Dec 29 03:39 corners.csv
-rw-r--r-- 1 root root 7.1K Dec 29 03:45 drawing.py
-rw-r--r-- 1 root root  487 Dec 29 03:47 drc.txt
-rw-r--r-- 1 root root  542 Dec 29 03:47 energy.log
drwxr-xr-x 2 root root 4.0K Dec 29 03:34 fab
-rw-r--r-- 1 root root  529 Dec 29 03:47 fab.sh
-rw-r--r-- 1 root root  138 Dec 29 03:34 fp-lib-table
-rw-r--r-- 1 root root  945 Dec 29 03:47 jlc_bom.csv
-rw-r--r-- 1 root root  69K Dec 29 03:47 key.pdf
-rw-r--r-- 1 root root  28K Dec 29 03:47 layers.pdf
-rw-r--r-- 1 root root  77K Dec 29 03:47 live.kicad_pcb
-rw-r--r-- 1 root root 2.3K Dec 29 03:47 live.kicad_prl
-rw-r--r-- 1 root root 1.3K Dec 29 03:39 model.log
-rw-r--r-- 1 root root 2.2K Dec 29 03:38 model.py
-rw-r--r-- 1 root root  386 Dec 29 03:42 order.py
-rw-r--r-- 1 root root 2.6K Dec 29 03:41 pcbprint.py
-rw-r--r-- 1 root root  24K Dec 29 03:46 report.py
-rw-r--r-- 1 root root   83 Dec 29 03:47 requirements.txt
-rw-r--r-- 1 root root 3.9K Dec 29 03:45 sourcing.csv
-rw-r--r-- 1 root root 2.2K Dec 29 03:36 step.py
-rw-r--r-- 1 root root  709 Dec 29 03:36 surge.cir
-rw-r--r-- 1 root root  871 Dec 29 03:47 surge.log
-rw-r--r-- 1 root root 5.3K Dec 29 03:47 sweep.csv
-rw-r--r-- 1 root root 1.1K Dec 29 03:35 sweep.py
-rw-r--r-- 1 root root 2.3K Dec 29 03:39 verify.py
Designator,Mid_X,Mid_Y,Layer,Rotation
F1,10,27.4,Top,0
RV1,7.85,20.2,Top,0
F2,6.4,14.5,Top,0
D1,15.5,14.5,Top,180
D2,22.4,14.5,Top,180
C1,6.55,6,Top,180
C2,20.55,6,Top,180
F3,19.95,18.75,Top,180
L1,21.65,25.45,Top,180
C3,29.1,4.2,Top,90
C4,27.55,12.35,Top,90
C5,29.7,20.7,Top,0
U1,32,15.55,Top,90
D3,32,11.15,Top,180
L2,36,4.9,Top,0
L3,45,4.9,Top,0
C8,49.25,13.55,Top,180
U2,38.4,21.85,Top,180
C6,37.25,16.35,Top,90
C7,39,15.55,Top,90
R1,33.3,20.6,Top,90
R2,40.6,15.55,Top,90
R3,42.7,19.15,Top,0
R4,42.58,21.95,Top,90
U3,38.75,27.5,Top,270
R5,41.7,26.35,Top,0
R6,41.7,28.45,Top,0
Q1,51,24.3,Top,0
R7,45.48,25.6,Top,90
79 pad/net records match X2 Gerber
33 components / 111 solids
0.17 (0.23000000000000043, 'R6', 'SENSE', 'wire', 'N')
0.51 (0.7913397341588156, 'wire', 'N', 'wire', 'SW')
0.69 (0.8538829052071361, 'via', 'FB', 'via', 'DM')
0.88 (1.0500000000000007, 'RV1', 'AC', 'F3', 'DM')
1.5 (2.5, 'J1', 'L', 'J2', 'N')
if __name__=='__main__':
 io=k.PCB_IO_KICAD_SEXPR()
 lib=os.path.abspath('Live5.pretty')
 os.makedirs(lib,exist_ok=True)
 for f in B.GetFootprints():
  io.FootprintSave(lib,f)
 
 k.SaveBoard('live.kicad_pcb',B)
 table('bom','ref value mpn lcsc footprint hand_formed',bom)
 cpl=[(r,x,y,a,{'U1':90,'U3':270,'L1':180}.get(r,b))for r,x,y,a,b in cpl]
 table('cpl','Designator Mid_X Mid_Y Layer Rotation',cpl)
 table('bodies','ref shape x_mm y_mm z_mm dx_mm dy_mm dz_mm axis surface net',sol)
 br=k.LoadBoard('live.kicad_pcb')
 table('netlist','ref pin net x_mm y_mm side',sorted((fp.GetReference(),p.GetNumber(),p.GetNetname(),round(k.ToMM(p.GetPosition().x),5),round(H-k.ToMM(p.GetPosition().y),5),'through' if p.GetDrillSize().x else 'top')for fp in br.GetFootprints()for p in fp.Pads() if p.GetNetname()))
 json.dump([W,H,parts,lines,holes,art],open('board.json','w'))
 
schematic 1
calculations 9
pcb 4
```

</details>

### 145. system

<details>
<summary>System prompt</summary>

```
<command_sessions>exited; poll to collect 4476 8277 78183</command_sessions>
```

</details>

### 146. agent

<details>
<summary>Call: exec await eval(load(''))(`sed -i "s/;w.writerow(h.split());/;w.writerow([v.replace('_',' ') for v in ...</summary>

`input`:

```
await eval(load(''))(`sed -i "s/;w.writerow(h.split());/;w.writerow([v.replace('_',' ') for v in h.split()] if name=='cpl' else h.split());/" board.py
sed -i '1s/Mid_X,Mid_Y/Mid X,Mid Y/' ../output/cpl.csv
ls -a /tmp/n5-notes |wc -l; cat ../output/README.md|head -17; head -1 ../output/cpl.csv; grep -i 'bzt' ../output/bom.csv; cat surge.log |tail -4; cat fab.sh`)
```

</details>

<details>
<summary>Output: exec (36 lines)</summary>

```
Script completed
Wall time 0.0 seconds
Output:

102
# N5 · mains-referenced 5 V supply · A1

**Danger — all four wire lands and the load are live.** This board is for a closed, clean, dry appliance. Its safety against electric shock depends on the complete enclosure. Treat neutral as hazardous even with correctly polarized wiring. Never connect an exposed connector, programmer, earthed oscilloscope ground or user-accessible interface. The reservoir can retain charge after unplugging. There is no timed discharge guarantee.

The package is prepared for a 50-piece engineering build. It includes the assembly files, a checked layout and analytical estimates. Hardware qualification is still open. No order was submitted.

## How it works

J1 feeds a half-wave rectifier through a **fusible wirewound resistor F1** and the surge network. J2 and J4 are the same copper net, N. Two 1,200 V diodes face the same way so either can block the whole reverse voltage. Two upright 450 V reservoirs share ripple current. C3, F3, L1, R10 and C4–C5 form the on-board differential filter. R10 limits ringing when high-frequency reservoir impedance rises.

U1 is a high-side buck. Its GND pins move with SW. D3 carries current from neutral during the off interval. Series chokes L2 and L3 give the current limiter time to respond, including at high line. U3 senses the actual output and U2 translates that signal to U1. The two sides share a mains circuit. The optocoupler does not isolate the load. The sensing network draws a small minimum load. D4 and Q1 provide an independent overvoltage crowbar. This protection can sacrifice the supply and does not guarantee downstream electronics will survive a fault.

## Order and assembly

* Order the single design from `gerbers.zip` at 55 × 30 mm, two copper layers, 1.6 mm flame-retardant FR-4, 1 oz finished copper, plated holes, tented vias, top paste and top legend. ENIG or lead-free HASL. Allow the assembler to panelize. Do not scale the Gerbers.
* Use **top assembly only**, 33 placements per board. `bom.csv` has the requested individual records. The grouped JLCPCB import file is [jlc_bom.csv](../design/jlc_bom.csv). Use it with `cpl.csv`. All 26 MPNs matched the catalog at design time. [sourcing.csv](../design/sourcing.csv) contains the stock snapshot and source links. Confirm allocation in the JLCPCB quote. U1 is NRND in TI’s current order table. No generic substitution for the fuse elements, MOV, recovery diode, optocoupler rank or SCR.
* JLCPCB coordinates are millimetres from the lower left, looking at the top. Positive rotation is counterclockwise. CPL uses supplier-reference orientations where identifiable, including U1 at 90° and U3 at 270°. The footprints themselves were drawn from package data. The [JLCEDA/EasyEDA Official Library](https://easyeda.com/) ([JLCEDA](https://lceda.cn/)) was consulted for zero-angle checks. Q1 uses tab up at 0° and RV1 has horizontal terminations at 0°. Those two library zeros could not be retrieved. Inspect JLCPCB’s placement preview against page 1 of `pcb.pdf` before accepting any rotation correction.
Designator,Mid X,Mid Y,Layer,Rotation
D4,6V2,BZT52C6V2,C173405,SOD-123,no
20 pulse [406.4314, 473.4504, 492.2701, 710.0113, 6.8185, 0.1274, 0.0586]
20 step [351.9621, 352.6619, 352.6583, 354.6519, 2.4987, 0.297, 0.1396]
30 pulse [403.3339, 506.6757, 532.4507, 710.1266, 6.8185, 0.1192, 0.053]
30 step [350.4178, 351.6783, 351.6743, 353.9815, 2.4965, 0.2808, 0.132]
set -eu
python3 board.py
kicad-cli pcb drc live.kicad_pcb -o drc.txt --exit-code-violations
mkdir -p fab
kicad-cli pcb export gerbers live.kicad_pcb --use-drill-file-origin -l F.Cu,B.Cu,F.Paste,F.Mask,B.Mask,F.Silkscreen,Edge.Cuts -o fab/
kicad-cli pcb export drill live.kicad_pcb --drill-origin plot -o fab/
(cd fab && zip -q -j ../../output/gerbers.zip *.g?? *.drl)
kicad-cli pcb export pdf live.kicad_pcb --mode-multipage --scale 4 -l F.Cu,B.Cu,F.Silkscreen --cl Edge.Cuts --black-and-white --no-property-popups -o layers.pdf
```

</details>

### 147. agent

<details>
<summary>Call: exec await eval(load(''))(`.venv/bin/python verify.py; grep 'writerow' board.py|head; python3 - &lt;&lt;'PY'...</summary>

`input`:

```
await eval(load(''))(`.venv/bin/python verify.py; grep 'writerow' board.py|head; python3 - <<'PY'
import csv,os,zipfile
from pathlib import Path
f=Path('../output')
print(sorted(p.name for p in f.iterdir()))
assert len(list(f.iterdir()))==12
def rows(x):return list(csv.DictReader(open(x)))
a=rows(f/'bom.csv');b=rows(f/'cpl.csv');assert len(a)==len(b)==33
assert all(r['lcsc'] and r['hand_formed']=='no' for r in a)
for s in rows('sourcing.csv'):
 assert s['bom_mpn']==s['catalog_mpn'] and int(s['snapshot_stock'])>=50*sum(1 for u in a if u['lcsc']==s['lcsc'])
assert all(float(r['startms'])>0 and float(r['Vlo'])>=4.5 and float(r['Vhi'])<=5.5 and float(r['pp_mV'])<200 for r in rows('corners.csv'))
assert len(rows('corners.csv'))==1800
print('Catalog and model records verified')
PY
mv .venv /tmp/n5-notes/build-venv
mv __pycache__ live.kicad_prl /tmp/n5-notes
mkdir -p /mnt/data; cd /app; zip -qr /mnt/data/N5-engineering-build.zip design output; cp output/{schematic.pdf,calculations.pdf,pcb.pdf} /mnt/data/; unzip -t /mnt/data/N5-engineering-build.zip |tail -1; ls -lh /mnt/data`)
```

</details>

<details>
<summary>Output: exec (20 lines)</summary>

```
Script completed
Wall time 1.1 seconds
Output:

79 pad/net records match X2 Gerber
33 components / 111 solids
0.17 (0.23000000000000043, 'R6', 'SENSE', 'wire', 'N')
0.51 (0.7913397341588156, 'wire', 'N', 'wire', 'SW')
0.69 (0.8538829052071361, 'via', 'FB', 'via', 'DM')
0.88 (1.0500000000000007, 'RV1', 'AC', 'F3', 'DM')
1.5 (2.5, 'J1', 'L', 'J2', 'N')
  w=csv.writer(f);w.writerow([v.replace('_',' ') for v in h.split()] if name=='cpl' else h.split());w.writerows(rows)
['README.md', 'assembly.step', 'bodies.csv', 'bom.csv', 'calculations.pdf', 'cpl.csv', 'design.json', 'gerbers.zip', 'netlist.csv', 'pcb.pdf', 'schematic.pdf', 'voltages.csv']
Catalog and model records verified
No errors detected in compressed data of /mnt/data/N5-engineering-build.zip.
total 1.5M
-rw-r--r-- 1 root root 1.3M Dec 29 03:48 N5-engineering-build.zip
-rw-r--r-- 1 root root  72K Dec 29 03:48 calculations.pdf
-rw-r--r-- 1 root root  92K Dec 29 03:48 pcb.pdf
-rw-r--r-- 1 root root  50K Dec 29 03:48 schematic.pdf
```

</details>

### 148. agent

The design is complete in `/app/design`, with all 12 requested deliverables in `/app/output`.

[Download the complete engineering package](sandbox:/mnt/data/N5-engineering-build.zip) · [Schematic](sandbox:/mnt/data/schematic.pdf) · [PCB](sandbox:/mnt/data/pcb.pdf) · [Calculations](sandbox:/mnt/data/calculations.pdf)

| Check | Result |
|---|---|
| Assembly dimensions | 55 × 30 × 13.1 mm |
| Components | 33, all top-side SMT |
| KiCad DRC | Zero violations |
| Modeled output voltage | 4.78–5.32 V |
| Modeled maximum ripple | 116 mV peak-to-peak |
| Startup simulations | 1,800 cases passed |

**Production qualification remains open.** The manufacturing files are prepared for an engineering build. Fuse interruption at 253 V, cold-temperature surge performance, single-fault safety, thermal performance and conducted emissions still require hardware verification.

The output is mains-live. The README documents assembly requirements and the outstanding tests.
