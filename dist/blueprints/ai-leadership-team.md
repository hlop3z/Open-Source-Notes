# AI leadership team

**Domain:** business · **Uses:** internal · **Status:** draft

Get a decision memo each week from a small team of AI executives. Finance, strategy, operations, product, technology and growth roles each answer one real business question from the same fact sheet, a critic attacks the leading option, and a chief of staff writes a one-page memo. A person decides, and the result is checked later.

## When to use

Owners and small teams who make strategic decisions without a full leadership team and want structured challenge on private numbers. Not a source of facts, not legal, tax or investment advice, and not for decisions that are cheap to just try.

## Parameters

- `business_profile`: What you sell, prices, customers, capacity, goals and promises you won't break. One page.
- `decision`: One question with two to four real options, including doing nothing, and a deadline.
- `metrics`: The 5-10 numbers that matter, such as cash, sales by offer, margin, hours per job and lead sources.
- `seats`: Which executive roles to use. Start with four to six; add one only when it changes decisions.
- `privacy_rule`: What must stay on the local model and what may go to a hosted one.

## Inputs and outputs

- **In:** business profile, business records, open decision
- **Out:** decision memo, decision log

## Roles

| Role | Why | Candidates | Required |
| --- | --- | --- | --- |
| `agent-skills` | Ready-made executive roles. In Agency-Agents, use Chief of Staff, Chief Financial Officer, Business Strategist, Operations Manager, Product Manager, Software Architect and Growth Hacker. It has no CEO; that's you. | [Agency-Agents](https://github.com/msitarzewski/agency-agents) | yes |
| `coding-agent` | Runs each role as a separate agent that can read the fact sheet and save its answer to a file. | [OpenCode](https://github.com/anomalyco/opencode) (unreviewed), [Goose](https://github.com/aaif-goose/goose) (unreviewed) | yes |
| `local-llm-runtime` | Keeps business numbers on your own computer. Any OpenAI-compatible server works, so one is enough. | [llama.cpp](https://github.com/ggml-org/llama.cpp), [Ollama](https://github.com/ollama/ollama), [vLLM](https://github.com/vllm-project/vllm) | yes |
| `business-intelligence` | Calculates the numbers, so the model explains figures instead of inventing them. | [Metabase](https://github.com/metabase/metabase) (unreviewed), [Superset](https://github.com/apache/superset) (unreviewed) | no |
| `research-agent` | Finds outside evidence when the decision depends on the market or competitors. | [DeerFlow](https://github.com/bytedance/deer-flow), [Vane](https://github.com/ItzCrazyKns/Vane) | no |
| `llm-gateway` | Sends an approved, cleaned-up memo to a stronger hosted model for a second opinion. | [LiteLLM](https://github.com/BerriAI/litellm) | no |
| `workflow-engine` | Refreshes the numbers and sends reminders once the manual version has proved useful. | [n8n](https://github.com/n8n-io/n8n), [Huginn](https://github.com/huginn/huginn) | no |

## Flow

```mermaid
flowchart TD
    s1["Frame the decision"]
    s2["Build the fact sheet"]
    s3["Gather outside evidence"]
    s4["Ask each seat separately"]
    s5["Attack the leading option"]
    s6["Write the memo"]
    s7["Check and decide"]
    s8["Compare with reality"]
    s1 --> s3
    s1 --> s4
    s2 --> s4
    s2 --> s5
    s2 --> s6
    s2 --> s7
    s3 --> s4
    s3 --> s5
    s4 --> s5
    s4 --> s6
    s5 --> s6
    s6 --> s7
    s7 --> s8
```

## Steps

1. **Frame the decision** · human
   Write the question, the options, the deadline and what would change your mind. Do this before looking at any AI output.
   _open decision, business profile → decision brief_

2. **Build the fact sheet** · tool · `business-intelligence`
   Export the chosen metrics with dates and sources. A spreadsheet is enough at first. Mark missing numbers as unknown.
   _business records → fact sheet_

3. **Gather outside evidence** · agent · `research-agent`
   Research only what the brief needs, with a link for every claim. Skip it for purely internal decisions.
   _decision brief → market evidence_

4. **Ask each seat separately** · agent · `agent-skills`, `coding-agent`, `local-llm-runtime`
   Run one role at a time in a fresh session, so none sees another's answer. Each gives a recommendation, the numbers it used, its biggest risk, its confidence and what would change its mind. Mark assumptions clearly.
   _decision brief, fact sheet, market evidence, business profile → executive opinions_

5. **Attack the leading option** · agent · `agent-skills`, `coding-agent`, `local-llm-runtime`
   A critic assumes the most popular option failed in six months and explains why. It also flags any claim not backed by the fact sheet or a link.
   _executive opinions, fact sheet, market evidence → objections_

6. **Write the memo** · agent · `agent-skills`, `coding-agent`, `local-llm-runtime`
   The Chief of Staff writes one page: options, recommendation, strongest disagreement, unknowns, cheapest test and a stop condition. Disagreement stays visible and is never averaged away.
   _executive opinions, objections, fact sheet → draft memo_

7. **Check and decide** · human
   Check every number against the fact sheet, make the decision, and record the reason, the expected result and a review date.
   _draft memo, fact sheet → decision memo, decision record_

8. **Compare with reality** · human
   On the review date, compare the expected and actual results. Drop seats that never change a decision, and update the business profile.
   _decision record → decision log_

## Variants

- **First run by hand:** Use only the three required roles, a spreadsheet and four seats. No schedule, dashboard or gateway.
- **Hosted second opinion:** Remove private details, then have a stronger model critique the memo for expensive or hard-to-reverse decisions.
- **Different models per seat:** Give the critic a different model. This helps more than adding seats, because one model repeats its own blind spots.
- **Always-on company:** Move to Paperclip when you need budgets, approvals and recurring agent tasks. It supports OpenCode, but is more than a weekly memo needs.

## Wrapper

**Fit:** none

The agent app already runs the roles, and plain files hold the brief, opinions, memo and log. A wrapper would add upkeep without new ability.

## Risks

- Seats that share one model aren't independent, so agreement between them proves little
- Roles can sound expert and still be wrong; check finance, tax and legal points with a professional
- Models make up or miscalculate numbers; use only figures from the fact sheet
- Web pages can contain hidden instructions; do research in a session without private files
- Role files are third-party instructions; read the ones you install and don't give them shell access
- n8n is free for internal use only; use Huginn if this becomes a client service

## Related

- [opportunity-scan-and-validation](./opportunity-scan-and-validation.md)
- [content-research-to-publish](./content-research-to-publish.md)
- [lead-generation-pipeline](./lead-generation-pipeline.md)

## Notes

On a 24 GB GPU, expect one model at a time, so seats run in turn and can't share the GPU with media generation. Leave room for context as well as the model; Ollama's docs ask for 64K or more with OpenCode. Install only the seats you use, with Agency-Agents' own installer, because OpenCode rejects the raw files and the project reports it drops agents past about 119. The installer's output hasn't been tested here with OpenCode 2. Paperclip is mentioned as a later step, not a role. Facts checked 2026-12-27; nothing was installed or run.

