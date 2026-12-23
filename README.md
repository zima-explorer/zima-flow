# Zimaflow

<p align="center">
  <a href="https://github.com/zima-explorer/zima-flow/releases"><img src="https://img.shields.io/github/v/release/zima-explorer/zima-flow?style=flat-square" alt="Latest release"></a>
  <a href="https://github.com/zima-explorer/zima-flow/stargazers"><img src="https://img.shields.io/github/stars/zima-explorer/zima-flow?style=flat-square&logo=github" alt="Stars"></a>
  <a href="https://github.com/zima-explorer/zima-flow/network/members"><img src="https://img.shields.io/github/forks/zima-explorer/zima-flow?style=flat-square" alt="Forks"></a>
  <a href="LICENSE"><img src="https://img.shields.io/github/license/zima-explorer/zima-flow?style=flat-square" alt="MIT license"></a>
</p>

[English](README.md) | [简体中文](README.zh-CN.md)

## Why Zimaflow

AI coding makes implementation faster, but it can leave requirements, key
decisions, verification, and context scattered across a chat, a branch, and a
developer's memory. Zimaflow is the workflow layer that reconnects those parts
into an engineering loop you can execute, review, and resume.

It gives individual developers and small teams three practical benefits:

- **Less avoidable rework:** agree on the goal, scope, and acceptance before
  implementation begins.
- **Reviewable evidence:** connect tasks and specifications to implementation
  checks, rather than treating a chat response as proof that work is done.
- **Continuity across sessions:** preserve the current state, open questions,
  and next action in handovers instead of asking a new session to reconstruct
  the work from scratch.

Zimaflow is not an AI coding agent, a project-management system, or a copy of
your personal workspace. It works with Claude Code, Codex, and WorkBuddy to
give their coding capabilities a reliable engineering process.

## What's new in 1.22.18

This release publishes the standalone in-project experience-capture guide
(`references/experience-capture.md`) in the shared runtime allowlist, covering
the three-lens discovery check, nine anti-patterns, factual verification,
deduplication veto rules, and 3-occurrence promotion to `AGENTS.md` or project
rules. It also ships structured state-index static preflight for `proto-review`
(`scripts/proto-review-check.py`), a pinned workflow PNG alongside the SVG, and
Chinese-first descriptions for `proto-review` and `route-decision-recorder`.

### Earlier releases

Zimaflow 1.22.15 separates a missing OpenSpec workspace from an uninitialized
project. When a project manifest exists but `openspec/config.yaml` does not,
Doctor reports `openspec_config_missing` and points at `openspec init`, instead
of repeating a `project init` that is a no-op in that state.

Zimaflow 1.22.14 adds a short project entry point for its shared CLI workflow.
`host-profile --emit-entry` prints a host-specific Markdown block for starting
a task, resuming a handover, or closing a session. The block identifies its rule
file and explains how to confirm loading in a fresh session.

Zimaflow 1.22.13 adds first-class Trae project packaging and safe legacy-state
migration:

- First-class Trae project packaging keeps persistent rules separate from
  on-demand Skills, preserves an existing project AGENTS.md, and emits a
  machine-readable host profile for review.
- Doctor checks the generated Trae package, host profile, runtime entrypoint,
  and rule/Skill boundaries before the package is treated as ready.
- Legacy Specflow state can be audited before migration. Migration preserves
  the original files, emits a SHA-256 receipt, and fails closed on ambiguous
  or conflicting state instead of silently rewriting it.
- The public package remains the complete cross-host distribution, including
  state, recall, drift-check, release-check, and session-close capabilities.

Other releases include reviewer–executor retrospectives, Golden-case Evals, prototype review with human acceptance, and high-risk handoff prompts for a human maintainer.

## How it works

Route the request → agree on a lightweight contract → plan the first slice →
implement with discipline → verify the result → hand over and close the
session with reusable lessons.

Zimaflow first selects a level of process that matches the change:

- **Quick:** a low-risk, focused change; confirm the goal, scope, and proof of
  completion without creating extra process artifacts.
- **Standard:** a contained feature or extension; align on a short brief, plan
  the work, and verify the critical path.
- **Full:** a cross-module or high-risk change; use an agreed contract and
  OpenSpec to make decisions, delivery, and review traceable.

For complex work, Zimaflow coordinates OpenSpec for the specification and
implementation workflow. For a small change, it keeps the evidence and scope
clear without forcing a heavyweight process.

![Zimaflow workflow](assets/zimaflow-workflow.png)

## Keep it lightweight

Most requests start with a brief, not a full specification. Zimaflow raises the
level of process only when a change is complex or risky enough to need it. Its
gates make important decisions visible for people to review; they do not turn
every task into a compliance ceremony.

## Quick start

Install the CLI for the host you use before adding Zimaflow. This checkout
contains Zimaflow 1.22.18.

Claude Code:

```sh
claude plugin marketplace add zima-explorer/zima-flow
claude plugin install zimaflow@zimaflow
```

Codex:

```sh
codex plugin marketplace add zima-explorer/zima-flow
codex plugin add zimaflow@zimaflow
```

### Add a project entry

From the public distribution checkout, generate an entry for your host:

```sh
./runtime/zimaflow/bin/zimaflow host-profile codex --emit-entry
```

Use `codex`, `claude-code`, `workbuddy`, or `trae` as the host name. The command
prints the block to standard output. Merge it into the project rule file named
in the output and keep the project's existing instructions. For Trae, use it
alongside the generated Trae project adapter. Open a fresh session and follow
the verification instructions in the block to confirm the host loaded it.

## Restricted networks

The owner/repository commands above use GitHub over HTTPS. If GitHub HTTPS
access is restricted, clone the repository over SSH and register the local
checkout from its parent directory:

```sh
git clone git@github.com:zima-explorer/zima-flow.git
claude plugin marketplace add ./zima-flow
codex plugin marketplace add ./zima-flow
```

## Verify the installation

List the installed plugin in each host:

```sh
claude plugin list
```

```sh
codex plugin list
```

For WorkBuddy, set the absolute distribution and project roots. The version
command runs from the distribution checkout. Doctor targets an initialized
Zimaflow project, which must contain at least `.zimaflow/project.yaml` and
`openspec/config.yaml`:

```sh
ZIMAFLOW_ROOT=/absolute/path/to/zima-flow
PROJECT_ROOT=/absolute/path/to/your-project

"$ZIMAFLOW_ROOT/runtime/zimaflow/bin/zimaflow" --version
"$ZIMAFLOW_ROOT/runtime/zimaflow/bin/zimaflow" doctor workbuddy \
  --project "$PROJECT_ROOT" \
  --runtime-manifest "$ZIMAFLOW_ROOT/adapters/workbuddy/runtime-manifest.yaml"
```

## WorkBuddy

WorkBuddy uses the portable runtime at `runtime/zimaflow` through the adapter
contract in `adapters/workbuddy/runtime-manifest.yaml`. The distribution provides
the runtime; doctor evaluates the initialized project selected by `--project`.
WorkBuddy does not require a marketplace entry.

## Update or remove

Update or remove the Claude Code plugin and its marketplace entry:

```sh
claude plugin update zimaflow@zimaflow
claude plugin uninstall zimaflow@zimaflow
claude plugin marketplace remove zimaflow
```

For Codex, refresh the marketplace snapshot and reinstall the plugin, or
remove the plugin and marketplace entry:

```sh
codex plugin marketplace upgrade zimaflow
codex plugin remove zimaflow@zimaflow
codex plugin add zimaflow@zimaflow

# Or remove the installation and marketplace entirely.
codex plugin remove zimaflow@zimaflow
codex plugin marketplace remove zimaflow
```

## Verify the release

The release manifest verifies an immutable release payload. Check out the tag
you want to verify rather than a working copy that may include later local
changes. For this release:

```sh
git clone https://github.com/zima-explorer/zima-flow.git
cd zima-flow
git checkout v1.22.18
./verify-release.sh --distribution .
```

The verifier checks the version, manifest structure, artifact hashes, and any
drift in the recorded release payload.

## What is included

- Claude Code plugin: `plugins/claude`
- Codex plugin: `plugins/codex`
- WorkBuddy adapter: `adapters/workbuddy`
- Shared runtime: `runtime/zimaflow`

## Integrity and trust

`release-manifest.yaml` records the expected artifact and payload hashes. The
verifier recalculates them and reports drift when the checkout no longer matches
those recorded values.

The manifest is not signed, so this integrity check is not proof of who created
the release and does not establish cryptographic authenticity.

## License

Zimaflow is available under the MIT License. See [LICENSE](LICENSE) and
[THIRD_PARTY_NOTICES](THIRD_PARTY_NOTICES).
