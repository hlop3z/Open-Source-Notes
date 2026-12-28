# AI leadership team

**Domain:** business · **Uses:** internal · **Status:** reviewed

Prepare a hard business decision with a local AI model. You write your own answer first, the numbers come from your records, separate AI sessions look at the question from different sides, a critic attacks the options, and you get a one-page memo. A person decides, and the result is checked later.

## When to use

Owners and small teams who face a decision that is expensive or hard to reverse, and want structured criticism on private numbers. Not a source of facts or forecasts, not legal, tax or investment advice, not for decisions about individual people, and not for choices that are cheap to just try.

## Parameters

- `business_profile`: What you sell, prices, customers, capacity, goals and promises you won't break. One page.
- `decision`: One question with two to four real options, including doing nothing, and a deadline.
- `metrics`: The 5-10 numbers that matter here, such as cash, sales by offer, margin and hours per job.
- `views`: The sides to look from, each as questions to answer. Suggested start is money, customers, and time and people. Add one only when it changes a decision.
- `privacy_rule`: What must stay on the local model and what may go to a hosted one.

## Inputs and outputs

- **In:** business profile, business records, open decision
- **Out:** decision memo, decision log

## Roles

| Role | Why | Candidates | Required |
| --- | --- | --- | --- |
| `local-llm-runtime` | Keeps business numbers on your own computer. One of these is enough. | [Ollama](https://github.com/ollama/ollama), [llama.cpp](https://github.com/ggml-org/llama.cpp), [vLLM](https://github.com/vllm-project/vllm) | yes |
| `coding-agent` | Runs each view as a separate session and saves the answers to files. For a first try, separate chats do the same. | [OpenCode](https://github.com/anomalyco/opencode), [Goose](https://github.com/aaif-goose/goose) | no |
| `agent-skills` | Ready-made executive roles, such as Chief Financial Officer, Business Strategist and Operations Manager. Useful as lists of what to ask; a job title doesn't make the model more correct. | [Agency-Agents](https://github.com/msitarzewski/agency-agents) | no |
| `business-intelligence` | Calculates the numbers, so the model doesn't have to. | [Metabase](https://github.com/metabase/metabase), [Superset](https://github.com/apache/superset) | no |
| `research-agent` | Finds outside evidence when the decision depends on the market or competitors. | [DeerFlow](https://github.com/bytedance/deer-flow), [Vane](https://github.com/ItzCrazyKns/Vane) | no |
| `llm-gateway` | Sends an approved memo without private details to a stronger hosted model for a second opinion. | [LiteLLM](https://github.com/BerriAI/litellm) | no |

## Flow

```mermaid
flowchart TD
    s1["Write your own answer first"]
    s2["Build the fact sheet"]
    s3["Gather outside evidence"]
    s4["Ask one plain question"]
    s5["Look from each side separately"]
    s6["Attack the options"]
    s7["Write the memo"]
    s8["Check it and ask a person"]
    s9["Decide"]
    s10["Compare with reality"]
    s1 --> s3
    s1 --> s4
    s1 --> s5
    s1 --> s9
    s1 --> s10
    s2 --> s4
    s2 --> s5
    s2 --> s6
    s2 --> s7
    s2 --> s8
    s3 --> s4
    s3 --> s5
    s3 --> s6
    s4 --> s6
    s4 --> s10
    s5 --> s6
    s5 --> s7
    s6 --> s7
    s7 --> s8
    s8 --> s9
    s9 --> s10
```

## Steps

1. **Write your own answer first** · human
   Write the question, the options and the deadline. Then write what you would choose today, what you expect to happen, how sure you are, and what would change your mind. Do this before any AI output, and don't show it to the model.
   _open decision, business profile → decision brief, own answer_

2. **Build the fact sheet** · tool · `business-intelligence`
   Export the metrics with dates and sources, and calculate totals, margins and a bad case here. A spreadsheet is enough. Mark missing numbers as unknown and leave out names of customers and staff.
   _business records → fact sheet_

3. **Gather outside evidence** · agent · `research-agent`
   Research only what the brief needs, in a session without private files, with a link for every claim. A person opens the links that matter. Skip this for purely internal decisions.
   _decision brief → market evidence_

4. **Ask one plain question** · agent · `local-llm-runtime`
   Give one session the brief, fact sheet and evidence, and ask for the best case for and against each option. This is the yardstick: the longer process below has to add something to it.
   _decision brief, fact sheet, market evidence, business profile → plain answer_

5. **Look from each side separately** · agent · `coding-agent`, `agent-skills`, `local-llm-runtime`
   Run one view at a time in a new session that sees no other answer. Each gives the case for and against every option, the figures it used, its biggest risk, and what information is missing. Mark assumptions. Change the order of the options between sessions.
   _decision brief, fact sheet, market evidence, business profile → separate views_

6. **Attack the options** · agent · `coding-agent`, `local-llm-runtime`
   A critic, on a different model if you have one, assumes each option failed after six months and explains why. It also lists every claim that isn't in the fact sheet or behind a link.
   _separate views, plain answer, fact sheet, market evidence → objections_

7. **Write the memo** · agent · `coding-agent`, `local-llm-runtime`
   Write one page: options, strongest case for and against each, where the views disagree, unknowns, the cheapest test, and a reason to stop. Don't count votes and don't give percentages of certainty.
   _separate views, objections, fact sheet → draft memo_

8. **Check it and ask a person** · human
   Compare every number with the fact sheet and remove what has no source. Then talk to someone who knows the business or is affected, and to a professional for legal, tax or large money questions.
   _draft memo, fact sheet → checked memo, advice from people_

9. **Decide** · human
   Read your own answer again, then decide. If you changed your mind, write down which fact changed it. Record the reason, the expected result and a review date.
   _checked memo, advice from people, own answer → decision memo, decision record_

10. **Compare with reality** · human
   On the review date, compare what happened with your own answer, the plain answer and the memo. After about five decisions, drop views that never helped. If the plain answer was just as useful, stop doing the rest.
   _decision record, own answer, plain answer → decision log_

## Variants

- **First run by hand:** Use one local model, a spreadsheet and separate chats. Nothing else to install.
- **Short version:** Do your own answer, the plain question, the critic and the check. Skip the separate views.
- **Hosted second opinion:** Remove private details, then have a stronger model criticize the memo for expensive or hard-to-reverse decisions.

## Wrapper

**Fit:** none

Plain files hold the brief, answers, memo and log. A wrapper would add upkeep without new ability.

## Risks

- Job titles don't make a model more accurate. Two studies found no reliable gain from expert roles on factual questions
- Several sessions on one model share the same mistakes, so agreement proves little. One study found that AI debates often did no better than a single model, and that mixing models helped
- AI advice can hurt. In a trial with 640 small businesses in Kenya, the average effect was close to zero, and weaker businesses did about 8% worse
- Confident text makes people too sure. In one study, managers who asked ChatGPT made worse stock forecasts than those who talked to colleagues
- Models make up or miscalculate numbers; use only figures from the fact sheet
- Web pages can contain hidden instructions, so research runs without private files
- Decisions about hiring, firing or rating people have extra legal rules in the EU and elsewhere. Don't use this for them
- OpenCode allows most actions by default, including outside its folder in version 2. Turn off shell and web access, never share a session by link, and give it a folder with only these files. Use 2.2.6 or newer, which fixes a serious problem
- Use goose 1.61.1 or newer, which fixes problems that let files you open run commands
- Metabase fixed several critical problems in 2026. Use a current release and keep it, and the model's address, off the public internet
- Role files are instructions written by strangers. Read each one before you use it, and install only those you need

## Related

- [business-reporting](./business-reporting.md)
- [opportunity-scan-and-validation](./opportunity-scan-and-validation.md)
- [meetings-to-actions](./meetings-to-actions.md)

## Notes

The first version relied on a team of executive roles and asked for a memo every week. This one makes the roles optional, puts your own answer first, compares the result with one plain question, and is meant for few, important decisions. Whether it improves real decisions is unproven, so keep the log. On a 24 GB graphics card, run one model at a time. Agency-Agents has its own installer for OpenCode; the project reports that OpenCode drops agents past about 119. Tool facts were checked on 2026-12-28 in each project's own files; the studies were seen through search results only. Nothing was installed or run.

