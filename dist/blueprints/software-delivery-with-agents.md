# Software delivery with coding agents

**Domain:** software · **Uses:** commercial, internal, personal · **Status:** tried

Move a change from idea to release with coding agents: agree a short spec, build it in a container or virtual machine, test it outside the agent, have a separate agent review it, and let a person approve the merge and release.

## When to use

Teams with a repository, tests and someone able to review code. Not for people who can't judge the result, or for critical systems without tests.

## Parameters

- `repository_rules`: Commands to build and test, code style, and files agents must not touch, such as pipeline files, deploy scripts and the rules themselves.
- `risk_levels`: What counts as low, medium or high risk, and who approves each. Suggested high risk is login, permissions, payments, personal data, database changes and new packages.
- `model_policy`: Which code may go to a hosted model and which must stay local.
- `budget`: Limits on time, spending and repair attempts per task. Suggested start is two repair attempts, then a person looks.

## Inputs and outputs

- **In:** change request, repository
- **Out:** released change, change record

## Roles

| Role | Why | Candidates | Required |
| --- | --- | --- | --- |
| `spec-planning` | Turns a request into a spec and tasks both people and agents can follow. | [OpenSpec](https://github.com/Fission-AI/OpenSpec), [Spec Kit](https://github.com/github/spec-kit), [BMAD Method](https://github.com/bmad-code-org/BMAD-METHOD) | yes |
| `coding-agent` | Writes the change and its tests. | [Codex](https://github.com/openai/codex), [OpenCode](https://github.com/anomalyco/opencode), [OpenHands](https://github.com/OpenHands/OpenHands), [Goose](https://github.com/aaif-goose/goose), [Cline](https://github.com/cline/cline) | yes |
| `code-review` | Checks the change with fresh eyes before a person does. | [Open Code Review](https://github.com/alibaba/open-code-review), [OpenQodex](https://github.com/openqodex/openqodex) | yes |
| `git-hosting` | Holds branches, pull requests and automated checks, and enforces who may merge. An existing GitHub or GitLab account also works. | [Gitea](https://github.com/go-gitea/gitea) | no |
| `security-scanning` | Finds leaked secrets and vulnerable packages in the change. | [Trivy](https://github.com/aquasecurity/trivy), [Gitleaks](https://github.com/gitleaks/gitleaks), [Betterleaks](https://github.com/betterleaks/betterleaks) | no |
| `agent-orchestration` | Runs write, review and repair steps in a fixed order, or several tasks at once. | [Zeroshot](https://github.com/the-open-engine/zeroshot), [Orca](https://github.com/stablyai/orca), [Multica](https://github.com/multica-ai/multica) | no |
| `browser-automation` | Tests real user journeys in a browser. | [Playwright](https://github.com/microsoft/playwright), [Chrome DevTools MCP](https://github.com/ChromeDevTools/chrome-devtools-mcp), [Agent Browser](https://github.com/vercel-labs/agent-browser) | no |
| `agent-memory` | Helps agents find their way in a large codebase. | [CodeGraph](https://github.com/colbymchenry/codegraph), [Codebase Memory MCP](https://github.com/DeusData/codebase-memory-mcp) | no |
| `local-llm-runtime` | Keeps private code on your own hardware. | [llama.cpp](https://github.com/ggml-org/llama.cpp), [vLLM](https://github.com/vllm-project/vllm), [Ollama](https://github.com/ollama/ollama) | no |
| `deploy-platform` | Releases the change and makes going back easy. | [Coolify](https://github.com/coollabsio/coolify) | no |

### License limits

- [Multica](https://github.com/multica-ai/multica) — commercial: hosting or embedding needs a commercial license

## Flow

```mermaid
flowchart TD
    s1["Set the limits (once)"]
    s2["Agree the spec"]
    s3["Build in isolation"]
    s4["Run the checks"]
    s5["Independent review"]
    s6["Repair or stop"]
    s7["Approve"]
    s8["Release and record"]
    s1 --> s2
    s1 --> s3
    s1 --> s4
    s1 --> s6
    s2 --> s3
    s2 --> s5
    s2 --> s7
    s3 --> s4
    s3 --> s5
    s3 --> s6
    s4 --> s5
    s4 --> s6
    s4 --> s7
    s5 --> s6
    s5 --> s7
    s6 --> s7
    s7 --> s8
```

## Steps

1. **Set the limits (once)** · human · `git-hosting`, `coding-agent`
   Give the agent its own account that can only read the main repository and proposes changes from its own copy (a fork). With write access it could post a fake test result. Better still, keep that account's password out of the agent's workspace and let a separate step submit the files. Protect the main branch, for administrators too: passing checks, a person's approval, and a new approval after every new commit. Prepare a container or virtual machine for the agent with only the repository, test data and the internet addresses it needs. Leave out your home folder, production passwords and the Docker socket.
   _repository → protected repository, isolated workspace_

2. **Agree the spec** · human · `spec-planning`
   Write the goal, limits, risk level and acceptance tests. Split anything too large to review in one sitting. An agent may draft it; a person approves it.
   _change request, protected repository → approved spec_

3. **Build in isolation** · agent · `coding-agent`, `agent-orchestration`, `agent-memory`, `local-llm-runtime`
   Run the existing tests first, so old failures aren't blamed on the change. Then work on a new branch inside the isolated workspace. List any new package and why it's needed. Stop at the budget and report what's unfinished.
   _approved spec, protected repository, isolated workspace → proposed change_

4. **Run the checks** · tool · `browser-automation`, `security-scanning`, `git-hosting`
   Run the build, tests, main user journeys, and scans for secrets and vulnerable packages in a clean pipeline outside the agent, so it can't mark its own work as passed. Also run the main branch's tests against the change, to catch loosened ones, and check that the output says how many tests ran, because code can quit early and look like a pass. Use pipeline files from the main branch and give this run no deploy keys or other secrets, because it runs code nobody has read yet.
   _proposed change, protected repository → test results_

5. **Independent review** · agent · `code-review`, `local-llm-runtime`
   A new session, ideally with a different model, compares the change with the spec and points to the line behind each finding. It can't edit the change. It lists every test that was removed, skipped or loosened. It also answers: what happens with empty, wrong or very large input? What if it fails halfway? Does it break anything that already uses this code? Does it change who can see or do what?
   _proposed change, approved spec, test results → review findings_

6. **Repair or stop** · agent · `coding-agent`, `agent-orchestration`
   Fix failed checks and confirmed findings in the isolated workspace, then repeat the checks and review on the new version. At the repair limit, stop and hand it to a person.
   _proposed change, test results, review findings, isolated workspace → checked change_

7. **Approve** · human · `git-hosting`
   Read the whole change, the latest test results and the findings. Look closely at loosened tests, new packages, pipeline files and anything outside the spec. Send it back or merge it. High-risk changes need the person named in the risk levels.
   _checked change, approved spec, test results, review findings → merged change_

8. **Release and record** · human · `deploy-platform`
   Take a backup if the database changes and know how to go back before you start. Release, check it works, and go back if it doesn't. Note the cost and what the agents missed, so the rules improve.
   _merged change → released change, change record_

## Variants

- **Solo developer:** One spec, one agent and one reviewer. Skip orchestration. Nobody else can approve your work, so read the change yourself before merging.
- **Private code:** Use a local model for writing and review, with smaller tasks and closer reading. Both listed reviewers can use a local model. Block the workspace's internet access and turn off usage reporting.
- **Several agents:** Give each task its own isolated workspace and branch. Only run tasks together when they touch different files, and test again after each merge.

## Wrapper

**Fit:** none

Zeroshot already covers the write, review and repair loop. With --pr a person merges; its --ship option merges by itself, so don't use it here.

## Risks

- A branch or worktree only keeps changes apart. It doesn't stop an agent reading your files, passwords or network, so use a container or virtual machine
- Permission prompts aren't protection. OpenCode says it has no sandbox, Goose acts without asking by default, and Cline lets the model decide which commands are safe. Codex limits files and network by default
- Zeroshot can switch off the permission prompts and sandbox of Codex and Claude Code on local runs when you haven't set a permission policy
- All five coding agents have had high or critical security problems, some set off by opening a web page or an untrusted repository. Keep them updated and don't expose their servers to a network
- Instructions hidden in issues, web pages, code or packages can mislead an agent, including the reviewer
- Agents often claim success when bugs remain, and can change tests to make them pass
- Agents can invent package names, and attackers register them. Check that each new package is real and maintained
- Files the agent leaves behind can be traps, such as git hooks and settings. Copy only ordinary files out, and never run git inside its folder
- A review by AI misses problems and invents others. It never replaces the person's approval
- Hosted models receive the code they work on, even when the agent itself runs on your own server
- OpenSpec, OpenQodex, Chrome DevTools MCP and Multica send usage statistics unless you turn them off. CodeGraph asks when you install it, and Orca has an opt-out
- Gitea fixed serious problems in 28.5.0 and in runner 5.3.0, where one branch could tamper with the main branch's builds. Zeroshot's delivery supports GitHub, GitLab, Azure DevOps and Forgejo, not Gitea
- Coolify fixed critical problems in 4.2.0 in December 2026. Never give an agent access to it
- Multica needs a commercial license if you host it for others, even free, or embed it in a product

## Related

- [app-security-check](./app-security-check.md)
- [self-hosted-saas-foundation](./self-hosted-saas-foundation.md)

## Notes

Start with one spec tool, one agent and one reviewer. OpenSpec calls itself lighter than Spec Kit; use one, not both. Good tests matter more than more agents. The catalog has no tool made for isolating agents, so this uses an ordinary container or virtual machine; OpenHands documents a Docker setup. Codex is listed first because it limits files and network by default. Open Code Review is listed first because it can use any model, including a local one, and has usage reporting off by default. OpenQodex dates from October 2026. Facts checked 2026-12-27 against each project's own documentation, license and published security problems. OpenCode, Open Code Review, Trivy, Gitea and Ollama with gpt-oss:20b were tried that day on one computer; the setup is in stacks/software-delivery-with-agents. Every attempt to leave the container or merge without approval failed. The reviewer found all 7 planted bugs, but the writer's code was wrong in 1 of 9 small tasks and both the tests and the reviewer missed it. The other tools, releasing and several agents at once weren't tried. The review questions about input, failures, existing code and access were added on 2026-12-28 and are untested.

