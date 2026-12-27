# Software delivery with coding agents

**Domain:** software · **Uses:** commercial, internal, personal · **Status:** draft

Move a change from idea to release with coding agents: agree a short spec, build in an isolated copy, test it, have a separate agent review it, and let a person approve the merge and release.

## When to use

Teams with a repository, tests and someone able to review code. Not for people who can't judge the result, or for untested critical systems.

## Parameters

- `repository_rules`: Commands to build and test, code style and files agents must not touch.
- `risk_levels`: What counts as low, medium or high risk, and who approves each.
- `model_policy`: Which code may go to a hosted model and which must stay local.
- `budget`: Limits on time, tokens and repair attempts per task.

## Inputs and outputs

- **In:** change request, repository
- **Out:** released change, change record

## Roles

| Role | Why | Candidates | Required |
| --- | --- | --- | --- |
| `spec-planning` | Turns a request into a spec and tasks both people and agents can follow. | [OpenSpec](https://github.com/Fission-AI/OpenSpec), [Spec Kit](https://github.com/github/spec-kit), [BMAD Method](https://github.com/bmad-code-org/BMAD-METHOD) | yes |
| `coding-agent` | Writes the change and its tests. | [OpenCode](https://github.com/anomalyco/opencode), [Codex](https://github.com/openai/codex), [Goose](https://github.com/aaif-goose/goose), [Cline](https://github.com/cline/cline), [OpenHands](https://github.com/OpenHands/OpenHands) | yes |
| `agent-orchestration` | Runs write, review and repair steps in a fixed order, or several tasks at once. | [Zeroshot](https://github.com/the-open-engine/zeroshot), [Orca](https://github.com/stablyai/orca), [Multica](https://github.com/multica-ai/multica) | no |
| `code-review` | Checks the change with fresh eyes before a person does. | [OpenQodex](https://github.com/openqodex/openqodex), [Open Code Review](https://github.com/alibaba/open-code-review) | yes |
| `browser-automation` | Tests real user journeys in a browser. | [Playwright](https://github.com/microsoft/playwright), [Chrome DevTools MCP](https://github.com/ChromeDevTools/chrome-devtools-mcp), [Agent Browser](https://github.com/vercel-labs/agent-browser) | no |
| `agent-memory` | Helps agents find their way in a large codebase. | [CodeGraph](https://github.com/colbymchenry/codegraph), [Codebase Memory MCP](https://github.com/DeusData/codebase-memory-mcp) | no |
| `local-llm-runtime` | Keeps private code on your own hardware. | [llama.cpp](https://github.com/ggml-org/llama.cpp), [vLLM](https://github.com/vllm-project/vllm), [Ollama](https://github.com/ollama/ollama) | no |
| `git-hosting` | Holds branches, pull requests and automated checks. | [Gitea](https://github.com/go-gitea/gitea) | no |
| `deploy-platform` | Releases the change and makes going back easy. | [Coolify](https://github.com/coollabsio/coolify) | no |

### License limits

- [Multica](https://github.com/multica-ai/multica) — commercial: hosting or embedding needs a commercial license

## Flow

```mermaid
flowchart TD
    s1["Agree the spec"]
    s2["Build in isolation"]
    s3["Run the checks"]
    s4["Independent review"]
    s5["Approve"]
    s6["Release and record"]
    s1 --> s2
    s1 --> s4
    s2 --> s3
    s2 --> s4
    s2 --> s5
    s3 --> s4
    s3 --> s5
    s4 --> s5
    s5 --> s6
```

## Steps

1. **Agree the spec** · human · `spec-planning`
   Write the goal, limits and acceptance tests. Split anything too large to review in one sitting.
   _change request, repository → approved spec_

2. **Build in isolation** · agent · `coding-agent`, `agent-orchestration`, `agent-memory`, `local-llm-runtime`
   Work on a separate branch or worktree without production secrets. Stop at the budget and report.
   _approved spec, repository → proposed change_

3. **Run the checks** · tool · `browser-automation`, `git-hosting`
   Run the build, tests and main user journeys outside the agent, so it can't mark its own work as passed.
   _proposed change → test results_

4. **Independent review** · agent · `code-review`
   A different session, ideally a different model, compares the change with the spec and reports evidence.
   _proposed change, approved spec, test results → review findings_

5. **Approve** · human · `git-hosting`
   Read the change, tests and findings. Send it back or merge it. Watch for tests that were weakened.
   _proposed change, test results, review findings → merged change_

6. **Release and record** · human · `deploy-platform`
   Release, check it works, and note what the agents missed so the rules improve.
   _merged change → released change, change record_

## Variants

- **Solo developer:** One spec, one agent and one reviewer. Skip orchestration.
- **Private code:** Use a local model for every step, with smaller tasks and closer review.
- **Several agents:** Give each task its own worktree. Only run tasks together when they touch different files.

## Wrapper

**Fit:** none

Zeroshot already covers the fixed write, review and repair loop.

## Risks

- Agents often claim success when bugs remain, so tests must run outside the agent
- Instructions hidden in issues, web pages or packages can mislead an agent
- Agents can change tests to make them pass
- Multica needs a commercial license if you host it for others or embed it in a product

## Related

- [app-security-check](./app-security-check.md)
- [self-hosted-saas-foundation](./self-hosted-saas-foundation.md)

## Notes

OpenSpec calls itself lighter than Spec Kit; start with one, not both. Good tests matter more than more agents. Facts checked 2026-12-27; nothing was installed or run.

