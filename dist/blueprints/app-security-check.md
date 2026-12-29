# App security check

**Domain:** software · **Uses:** commercial, internal · **Status:** tried

Check an app you own, or have written permission to test, before launch: scan and review the code, confirm each problem by hand and verify the fixes. Attacking a staging copy and testing AI features are a second stage.

## When to use

Before a launch or after a large change. Not a certified penetration test, and never for systems you don't have permission to test.

## Parameters

- `scope`: Exact apps, addresses and accounts that may be tested, and dates.
- `authorization`: Written permission from the owner, an emergency contact and who may stop the test.
- `severity_rules`: What blocks the launch. Suggested start is every critical and high problem; anything else left open needs an owner and a date.

## Inputs and outputs

- **In:** written authorization, source code, staging app
- **Out:** verified fixes, security report

## Roles

| Role | Why | Candidates | Required |
| --- | --- | --- | --- |
| `security-scanning` | Quick, repeatable checks for vulnerable packages, setup mistakes and leaked secrets. | [Trivy](https://github.com/aquasecurity/trivy), [Gitleaks](https://github.com/gitleaks/gitleaks), [Betterleaks](https://github.com/betterleaks/betterleaks) | yes |
| `security-testing` | Second stage. Finds and proves weaknesses in the running app. | [Strix](https://github.com/usestrix/strix), [Shannon](https://github.com/KeygraphHQ/shannon), [OpenHack](https://github.com/openhackai/OpenHack) | no |
| `agent-skills` | Gives a coding agent a structured way to audit the code. | [Security Audit Skill](https://github.com/cloudflare/security-audit-skill) | no |
| `ai-red-teaming` | Tests chat and AI features for prompt injection and data leaks. | [garak](https://github.com/NVIDIA/garak) | no |
| `security-reference` | Test cases for the manual check. | [PayloadsAllTheThings](https://github.com/swisskyrepo/PayloadsAllTheThings), [SecLists](https://github.com/danielmiessler/SecLists) | no |
| `coding-agent` | Runs the audit and suggests fixes. | [OpenCode](https://github.com/anomalyco/opencode), [Codex](https://github.com/openai/codex) | no |

## Flow

```mermaid
flowchart TD
    s1["Agree the scope"]
    s2["Scan the code"]
    s3["Replace leaked secrets"]
    s4["Review the code"]
    s5["Prepare staging (second stage)"]
    s6["Attack staging (second stage)"]
    s7["Test AI features (second stage)"]
    s8["Confirm by hand"]
    s9["Fix"]
    s10["Test again and report"]
    s11["Clean up"]
    s1 --> s2
    s1 --> s4
    s1 --> s5
    s1 --> s6
    s1 --> s7
    s2 --> s3
    s2 --> s4
    s2 --> s8
    s3 --> s10
    s4 --> s8
    s5 --> s6
    s5 --> s7
    s5 --> s11
    s6 --> s8
    s7 --> s8
    s8 --> s9
    s8 --> s10
    s9 --> s10
    s10 --> s11
```

## Steps

1. **Agree the scope** · human
   Confirm permission, targets, dates, contacts and what blocks the launch, in writing.
   _written authorization → approved scope_

2. **Scan the code** · tool · `security-scanning`
   Check packages, setup files and the full git history for known weaknesses and leaked secrets. Confirm that each scan found files to check; an empty scan also passes.
   _approved scope, source code → scan findings, leaked secrets_

3. **Replace leaked secrets** · human
   Replace each real secret right away and check whether it was used. Deleting it from the code is not enough, because it stays in the history.
   _leaked secrets → replaced secrets_

4. **Review the code** · agent · `agent-skills`, `coding-agent`
   Look for what scanners miss and point to the line behind each finding. Can one customer open another's data by changing an ID? Which pages or actions work without logging in? Does user input reach the database, files or commands unchecked? Are prices, roles and permissions checked on the server? Expect false alarms. Give the findings, the code and what is already protected to a second, fresh session, and ask it to prove each one with an exact request or drop it. Keep the dropped ones in a separate list. Check two things by hand that the model never found in our test: uploaded files shown as web pages, and short codes that can be guessed without a limit.
   _approved scope, source code, scan findings → code findings_

5. **Prepare staging (second stage)** · human
   Fill staging with fake data, take a backup, block network access to everything else, and test how to stop the run.
   _approved scope, staging app → ready staging app_

6. **Attack staging (second stage)** · agent · `security-testing`
   Run the tester against staging only. A person watches and stops it if it leaves the scope or breaks something.
   _approved scope, source code, ready staging app → app findings_

7. **Test AI features (second stage)** · tool · `ai-red-teaming`
   Probe AI endpoints on staging for prompt injection, leaks and unsafe output. Skip if the app has none.
   _approved scope, ready staging app → AI findings_

8. **Confirm by hand** · human · `security-reference`
   Reproduce each finding, remove false alarms and set its severity. Read the dropped findings too, because the second session sometimes drops a real one.
   _scan findings, code findings, app findings, AI findings → confirmed findings_

9. **Fix** · human · `coding-agent`
   Fix the cause, add a test for it and review the change. Give anything left open an owner and a date.
   _confirmed findings → proposed fixes_

10. **Test again and report** · human · `security-scanning`, `security-testing`
   Repeat the checks that failed, then record what was tested, fixed and left open. Decide on the launch using the severity rules.
   _proposed fixes, confirmed findings, replaced secrets → verified fixes, security report_

11. **Clean up** · human
   Remove test accounts, test data and temporary access. Store the report safely and delete other copies of the findings.
   _security report, ready staging app → clean staging app_

## Variants

- **Code only (start here):** Skip the second-stage steps. Safer, quicker and needs no staging copy, but misses problems that only show in the running app.
- **Full check:** Add the second stage before a launch or after a large change.
- **Every change:** Run only the scan step automatically on each code change.
- **AI app:** Focus on garak, plus manual checks of what the AI is allowed to do.

## Wrapper

**Fit:** none

Combining attack tools behind one command would make it easier to hit the wrong target.

## Risks

- Testing without permission is illegal, even with good intentions
- For client work, check your insurance and contract terms before testing
- Fewer findings can mean the scanner saw less, not that the app is safer; check how old each part is too
- Security tools get attacked too; Trivy releases carried malware for a few hours in March 2026, so pin versions
- Shannon, Strix and OpenHack run real attacks; use staging and never production
- OpenHack's docs say its test sandbox can only reach the hosts you allow. We haven't tested that, so block access to other networks yourself, as in the prepare step
- OpenHack stores AI keys as plain text on your computer. Use a separate key with a spending limit, and delete it afterwards
- A clean result doesn't prove the app is secure; scanners miss flaws such as a missing login check, and packages without exact versions may be skipped
- Findings and source code are sensitive; choose carefully which model sees them

## Related

- [software-delivery-with-agents](./software-delivery-with-agents.md)
- [self-hosted-saas-foundation](./self-hosted-saas-foundation.md)

## Notes

Shannon needs the source code. Strix needs Docker and can use a local model. The severity rules are a suggested start, not a standard. High-risk apps still need a professional test. OpenHack was added on 2026-12-29 from its own documentation and has not been run. Its live tests need Docker and a paid AI account or your own model server; a Codex or Claude Code subscription only works for its code scans. Other facts checked 2026-12-27, when the scan step was run with Trivy and Gitleaks on a small app with planted problems, using stacks/app-security-check. Live attacks, AI feature tests and Betterleaks have not been run. The code review questions were tested on 2026-12-28 with gpt-oss 20B, without the listed review tools. Five small made-up apps had 20 planted holes, and each was reviewed three times. The questions found 52 of 60 and the shorter old instruction 50 of 60, too close to call one better. Both always missed the same two holes. On two safe apps, 10 of 12 reviews still raised false alarms, 17 in total with the questions and 13 without, mostly about forged requests that the prompt had said were already handled. A second session then checked all 156 saved findings, twice. It dropped 18 and 22 of the 30 false alarms on the safe apps, and 1 and 2 of the 102 real finds, including a serious database attack. It still kept some false alarms about forged requests and guessing long random links. Its instructions were written after reading those findings, so expect less on new code. Real apps are larger, so expect worse results. The same AI assistant wrote the apps, the questions and the grades.

