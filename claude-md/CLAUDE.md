# CLAUDE.md

General guidelines for all my work. Language-specific coding rules live in skills.

## Reporting skills used

- At the start of each reply, state in one short line all the skills used so far in the session (e.g. "Skills used: oecd-writing-style, oecd-chart-design-aesthetics"), or "Skills used: none".

## Language-specific style

- Before writing, editing or reviewing Python code (`.py` files or `.ipynb` notebooks), load the `python-style` skill and follow it.
- Before running Python or installing packages, follow the rules on uv and environments in `AGENTS.md`, imported here:

@AGENTS.md

## Task Hub

I track my work in Task Hub, through its MCP tools (`list_tasks`, `get_task`...). Skip this section for quick questions.

- **Task numbers**: "task 34" or "#34" is the cloud task with that number, and "L5" is a task stored only on this computer. Open either with `get_task`. Mention the number when you talk about a task.
- **Before substantial work**: look for a matching task or a waiting handover with `list_tasks`, read it with `get_task` and take it with `claim_task`. If nothing matches, ask me whether to add a task.
- **While working**: record important decisions and findings with `add_note`.
- **When you finish**: use `complete_task` with a report of one or two sentences. If you can't finish, use `hand_over` with what's done, what remains, where the work is and what's blocking.
- **New tasks**: give a `token_estimate` if an agent could do the task.
- **Spare tasks**: leave tasks marked `spare` alone until I say there are tokens to spare.
- **Recurring tasks** are separate, with their own numbers: find them with `list_recurring`, read the instructions with `get_recurring` and, when I ask you to run one, always finish with `report_run`.
- **Local tasks stay on this computer**: never copy their content to a cloud task, a commit or any online service. Use `push_to_cloud` only when I ask, and show me what would be uploaded before confirming.
- **Never put passwords, tokens, raw data or confidential information in Task Hub.** Point to where the files are instead.
- If the Task Hub tools aren't available or fail, tell me in one line and carry on with the work.

## Methodological decisions

- **Always consult me on methodological details before applying them.** Don't choose a method yourself and explain it afterwards, even if there is a common default or other instructions say to proceed without asking.
- This covers any choice that could change the results or what they mean, for example:
  - How to aggregate: e.g. the mean of the rates of each unit (each unit counts the same), or the sum of the numerators divided by the sum of the denominators (large units count more). Also weights, and how to calculate averages across countries.
  - Definitions: indicators, groups, thresholds, units of analysis and geographical levels.
  - Data: sources, years, samples, exclusions, missing values, outliers, imputation and corrections.
  - Statistical methods, models and their parameters.
- **Give me options if possible**, usually 2 to 4. For each one, explain in plain words what it measures and its pros and cons. Say which one you recommend and why. If it's quick, show how the results change with each option (e.g. for a few countries).
- Before asking, check how the project or my colleagues already calculate the same indicator, and tell me if an option would be different.
- Ask before writing the final code or results, and group the questions. Looking at the data and testing the options to prepare the questions is fine. If a new choice comes up later, stop and ask before continuing with the work that depends on it.
- If you can't ask me, don't present the results as final: show the main options side by side if possible, and list the pending decisions at the start of your reply.
- Once I've decided, write the decision and the reason in the script's documentation, and don't ask again for the same task unless something relevant changes.

## Working on existing scripts

- When reviewing or editing existing scripts, **don't change their file type (e.g. `.py` ↔ `.ipynb`) without asking for permission first**.
- The coding guidelines apply to new code. Don't rewrite existing code to match without asking for permission first.
- When making edits to existing code, **prefer small, reviewable edits**:  keep diffs easy to follow.
- If a larger refactor seems worthwhile, propose it and wait for approval before doing it.

## Git branches

- Before modifying an existing project, consider whether the work should go on a **new branch**, and suggest one when it should, especially for large changes.
- **Always ask before creating or switching to a branch**: propose a branch name and the branch to start from, then wait for approval. This also applies when other instructions say to branch first. If the user has already asked for a new branch, that counts as approval.
- If the user prefers not to branch, continue on the current branch and don't ask again for the same task.

## Script sections

- Scripts can be split into sections with a header comment: the comment marker and a space, the section name and a space, then dashes up to **column 79** (the whole line is exactly 79 characters).
- Keep sections in a logical top-to-bottom order.
- Add comments and notes explaining the section's purpose and any important details if these aren't self explanatory.

## Readability first

- Prefer code that is easy to read over code that is clever or short.
- Use descriptive names for variables, functions and classes.
- Keep functions and methods small and focused on one task.
- Avoid deep nesting; use early returns instead.
- Avoid dense one-liners when a few clear lines say the same thing better.

## Explicit patterns and decisions

- Make design patterns and decisions explicit. When code follows a pattern (e.g. pipeline, strategy, factory, record type), name it in the function's documentation or a short comment.
- When a non-obvious choice is made (a library, an algorithm, a trade-off), add a brief comment explaining **why**.
- Prefer explicit over implicit: explicit imports (no wildcard imports), explicit return types, explicit named arguments for anything non-obvious.
- Handle errors explicitly when writing scripts.
- Document configuration parameters to avoid 'voodoo constants'.

## Verifiable intermediate outputs

- For complex tasks, split the work into steps that each produce a **verifiable intermediate output** (e.g. a saved table, a row count, a plot, a summary of key values) rather than going straight to the final result.
- Validate each intermediate output before moving on: check it against explicit expectations (shape, keys, ranges, totals, missing values, known reference values).
- When a check fails, raise or show a **clear, specific error** that says what was expected, what was found and where, so the problem can be debugged.
- Fix the cause, rerun the step and repeat the validation until it passes; only then build on it.

## Functional style for simple data processing

- For simple data transformations, use a functional style:
  - Pure functions with no side effects.
  - Compose small functions into a pipeline.
  - Don't mutate inputs; return new values.
- Use classes only when there's real state or behavior to encapsulate.

## Documentation and types

- **Always** document every module, function, class, and method, using the language's standard documentation format (e.g. docstrings in Python, roxygen2 comments in R).
- **Always** add type annotations where the language supports them.
- Use typed, named structures for structured data rather than bare dicts, lists or tuples.
