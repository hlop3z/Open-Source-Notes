# AI leadership team

**Domain:** business · **Uses:** internal · **Status:** reviewed

Prepare a hard business decision with a local AI model. You write your own answer first, the numbers come from your records, and one AI session works through a checklist about money, customers, and time and people. You get a one-page memo. A person decides, and the result is checked later.

## When to use

Owners and small teams who face a decision that is expensive or hard to reverse, and want structured criticism on private numbers. Not a source of facts or forecasts, not legal, tax or investment advice, not for decisions about individual people, and not for choices that are cheap to just try.

## Parameters

- `business_profile`: What you sell, prices, customers, capacity, goals and promises you won't break. One page.
- `decision`: One question with two to four real options, including doing nothing, and a deadline.
- `metrics`: The 5-10 numbers that matter here, such as cash, sales by offer, margin and hours per job.
- `checklist`: The questions the model must answer for every option, grouped by money, customers, and time and people. Add one after each decision that went wrong.
- `privacy_rule`: What must stay on the local model and what may go to a hosted one.

## Inputs and outputs

- **In:** business profile, business records, open decision
- **Out:** decision memo, decision log

## Roles

| Role | Why | Candidates | Required |
| --- | --- | --- | --- |
| `local-llm-runtime` | Keeps business numbers on your own computer. One of these is enough. | [Ollama](https://github.com/ollama/ollama), [llama.cpp](https://github.com/ggml-org/llama.cpp), [vLLM](https://github.com/vllm-project/vllm) | yes |
| `coding-agent` | Only for the variant with separate sessions. Runs each one and saves the answers to files. | [OpenCode](https://github.com/anomalyco/opencode), [Goose](https://github.com/aaif-goose/goose) | no |
| `agent-skills` | Ready-made executive roles, such as Chief Financial Officer, Business Strategist and Operations Manager. Useful as a source of checklist questions; a job title doesn't make the model more correct. | [Agency-Agents](https://github.com/msitarzewski/agency-agents) | no |
| `business-intelligence` | Calculates the numbers, so the model doesn't have to. | [Metabase](https://github.com/metabase/metabase), [Superset](https://github.com/apache/superset) | no |
| `research-agent` | Finds outside evidence when the decision depends on the market or competitors. | [DeerFlow](https://github.com/bytedance/deer-flow), [Vane](https://github.com/ItzCrazyKns/Vane) | no |
| `llm-gateway` | Sends an approved memo without private details to a stronger hosted model for a second opinion. | [LiteLLM](https://github.com/BerriAI/litellm) | no |

## Flow

```mermaid
flowchart TD
    s1["Write your own answer first"]
    s2["Build the fact sheet"]
    s3["Gather outside evidence"]
    s4["Ask one session with a checklist"]
    s5["Check it and ask a person"]
    s6["Decide"]
    s7["Compare with reality"]
    s1 --> s3
    s1 --> s4
    s1 --> s6
    s1 --> s7
    s2 --> s4
    s2 --> s5
    s3 --> s4
    s4 --> s5
    s5 --> s6
    s5 --> s7
    s6 --> s7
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

4. **Ask one session with a checklist** · agent · `local-llm-runtime`
   Give one session the brief, fact sheet, evidence and checklist, and ask for one page: the best case for and against each option, unknowns, the cheapest test and a reason to stop. Checklist to start with. Money: do the figures add up when recalculated, is there enough cash, which costs are missing? Customers: does it break a promise, how good and how old is the evidence behind each forecast? Time and people: is there enough capacity, and where is the bottleneck?
   _decision brief, fact sheet, market evidence, business profile → draft memo_

5. **Check it and ask a person** · human
   Go through the checklist yourself, because the model misses things. Recalculate the totals. Put all dates and contract lengths next to each other and look for clashes, such as a grant that ends before you decide. Compare every number with the fact sheet and remove what has no source. Then talk to someone who knows the business or is affected, and to a professional for legal, tax or large money questions.
   _draft memo, fact sheet → checked memo, advice from people_

6. **Decide** · human
   Read your own answer again, then decide. If you changed your mind, write down which fact changed it. Record the reason, the expected result and a review date.
   _checked memo, advice from people, own answer → decision memo, decision record_

7. **Compare with reality** · human
   On the review date, compare what happened with your own answer and the memo. Add a checklist question for anything both missed. If the memos never add anything to your own answer, stop using them.
   _decision record, own answer, checked memo → decision log, better checklist_

## Variants

- **First run by hand:** Use one local model, a spreadsheet and one chat. Nothing else to install.
- **Separate sessions and a critic:** One session each for money, customers, and time and people, then a critic, then a memo. In two tests the checklist beat this, and it took about seven times as much model output. In the second test it was hardly better than a plain question. Worth trying only with different models.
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

Tested twice on 2026-12-28 with gpt-oss 20B, each time on six new made-up business decisions, two runs each. Every decision had four planted problems, such as a wrong total or a broken promise. Points out of 48, first and second test: a plain question 22.5 and 30, three separate views with a critic 29.5 and 30.5, one session with the checklist 34.5 and 34.5. A critic and a rewrite after the plain question, tried only in the first test, added nothing (22.5). In the second test the checklist and the grading rules were fixed beforehand and the memos were shuffled. Its whole lead there came from problems the checklist asks about (17.5 of 24 points, against 13.5 for the others). On other problems all three were about equal (17, 17 and 16.5 of 24), so a checklist is only as good as its questions. All versions mostly missed wrong totals in the owner's own numbers and dates or contract lengths that clash. Weak spots: small tests, and the same AI assistant wrote the cases, the checklist and the grades; a few memos could still be recognized by their layout. Different models together, real decisions, OpenCode, goose and the ready-made roles were not tested. Tool facts were checked the same day in each project's own files; the studies were seen through search results only.

