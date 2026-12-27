# App security check

**Domain:** software · **Uses:** commercial, internal · **Status:** draft

Check an app you own, or have written permission to test, before launch: review the code, test a staging copy, test any AI features, confirm each problem by hand and verify the fixes.

## When to use

Before a launch or after a large change. Not a certified penetration test, and never for systems you don't have permission to test.

## Parameters

- `scope`: Exact apps, addresses and accounts that may be tested, and dates.
- `authorization`: Written permission from the owner and an emergency contact.
- `severity_rules`: What must be fixed before launch.

## Inputs and outputs

- **In:** written authorization, source code, staging app
- **Out:** verified fixes, security report

## Roles

| Role | Why | Candidates | Required |
| --- | --- | --- | --- |
| `security-testing` | Finds and proves weaknesses in the running app. | [Strix](https://github.com/usestrix/strix), [Shannon](https://github.com/KeygraphHQ/shannon) | yes |
| `agent-skills` | Gives a coding agent a structured way to audit the code. | [Security Audit Skill](https://github.com/cloudflare/security-audit-skill) | no |
| `ai-red-teaming` | Tests chat and AI features for prompt injection and data leaks. | [garak](https://github.com/NVIDIA/garak) | no |
| `security-reference` | Test cases for the manual check. | [PayloadsAllTheThings](https://github.com/swisskyrepo/PayloadsAllTheThings), [SecLists](https://github.com/danielmiessler/SecLists) | no |
| `coding-agent` | Runs the audit and suggests fixes. | [OpenCode](https://github.com/anomalyco/opencode), [Codex](https://github.com/openai/codex) | no |

## Flow

```mermaid
flowchart TD
    s1["Agree the scope"]
    s2["Review the code"]
    s3["Test staging"]
    s4["Test AI features"]
    s5["Confirm by hand"]
    s6["Fix"]
    s7["Test again and report"]
    s1 --> s2
    s1 --> s3
    s1 --> s4
    s2 --> s5
    s3 --> s5
    s4 --> s5
    s5 --> s6
    s5 --> s7
    s6 --> s7
```

## Steps

1. **Agree the scope** · human
   Confirm permission, targets, dates and contacts in writing. Prepare staging with fake data.
   _written authorization, staging app → approved scope_

2. **Review the code** · agent · `agent-skills`, `coding-agent`
   Check login, permissions, input handling, secrets and separation between customers.
   _approved scope, source code → code findings_

3. **Test staging** · agent · `security-testing`
   Run the tester against staging only, with network limits that block other targets.
   _approved scope, source code → app findings_

4. **Test AI features** · tool · `ai-red-teaming`
   Probe AI endpoints for prompt injection, leaks and unsafe output. Skip if the app has none.
   _approved scope → AI findings_

5. **Confirm by hand** · human · `security-reference`
   Reproduce each finding, remove false alarms and set its severity.
   _code findings, app findings, AI findings → confirmed findings_

6. **Fix** · human · `coding-agent`
   Fix the cause, add a test for it and review the change.
   _confirmed findings → proposed fixes_

7. **Test again and report** · human · `security-testing`
   Repeat the failed tests, then record what was tested, fixed and left open.
   _proposed fixes, confirmed findings → verified fixes, security report_

## Variants

- **Code only:** Skip the live tests. Safer and quicker, but misses setup mistakes.
- **AI app:** Focus on garak, plus manual checks of what the AI is allowed to do.

## Wrapper

**Fit:** none

Combining attack tools behind one command would make it easier to hit the wrong target.

## Risks

- Testing without permission is illegal, even with good intentions
- Shannon and Strix run real attacks; use staging and never production
- A clean result doesn't prove the app is secure
- Findings and source code are sensitive; choose carefully which model sees them

## Related

- [software-delivery-with-agents](./software-delivery-with-agents.md)
- [self-hosted-saas-foundation](./self-hosted-saas-foundation.md)

## Notes

Shannon needs the source code. Strix needs Docker and can use a local model. High-risk apps still need a professional test. Facts checked 2026-12-27; nothing was installed or run.

