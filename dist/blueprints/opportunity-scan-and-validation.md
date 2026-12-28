# Opportunity scan and validation

**Domain:** research · **Uses:** internal, personal · **Status:** reviewed

Collect signs of an unmet need from online talk, competitors and search demand, check the best ones with research that links every claim, then talk to possible customers and run one small test. A person decides go, no-go or more evidence, against criteria written before looking.

## When to use

Choosing what to build or offer next, or testing one idea before spending much on it. Online signals only suggest where to look. Without the interviews and the test, the result is a guess.

## Parameters

- `market_thesis`: The problem, who has it, and why you think there's an opening.
- `watchlist`: Keywords, competitors' pages, communities and news feeds. Suggested start is 10 keywords and 5 competitors.
- `validation_criteria`: What must be true for a go, and what would make you stop. Use numbers where you can.
- `limits`: The most money and time to spend before deciding. Suggested start is 4 weeks.

## Inputs and outputs

- **In:** market thesis
- **Out:** decision with reasons, evidence log, interview notes

## Roles

| Role | Why | Candidates | Required |
| --- | --- | --- | --- |
| `research-agent` | Researches each opportunity in several steps and links its sources. | [DeerFlow](https://github.com/bytedance/deer-flow), [Vane](https://github.com/ItzCrazyKns/Vane) | yes |
| `social-listening` | Finds complaints and wishes that people post about the problem. | [Last30days-skill](https://github.com/mvanhorn/last30days-skill), [Agent-Reach](https://github.com/Panniantong/Agent-Reach) | no |
| `seo-research` | Shows what people search for and who ranks. Needs paid search data; for one idea, a free keyword tool by hand is enough. | [Open SEO](https://github.com/every-app/open-seo) | no |
| `web-change-monitor` | Reports changes on competitors' pricing and feature pages. | [ChangeDetection](https://github.com/dgtlmoon/changedetection.io) | no |
| `trend-monitor` | Follows news feeds for the watchlist. Only useful if you keep watching for months. | [TrendRadar](https://github.com/sansan0/TrendRadar) | no |
| `local-llm-runtime` | Sorts signals on your computer, so your plans stay private. | [Ollama](https://github.com/ollama/ollama) | no |
| `llm-gateway` | Sends research to a stronger hosted model and tracks the cost. | [LiteLLM](https://github.com/BerriAI/litellm) | no |
| `workflow-engine` | Repeats the collection on a schedule. Not needed for a single scan. | [n8n](https://github.com/n8n-io/n8n), [Huginn](https://github.com/huginn/huginn) | no |
| `web-analytics` | Counts visits and sign-ups on a test page without a paid service. | [Umami](https://github.com/umami-software/umami) | no |

## Flow

```mermaid
flowchart TD
    s1["Write the criteria first"]
    s2["Collect complaints and wishes"]
    s3["Look at competitors"]
    s4["Estimate search demand"]
    s5["Group the signals"]
    s6["Choose what to research"]
    s7["Research the shortlist"]
    s8["Check the sources"]
    s9["Talk to possible customers"]
    s10["Run one small test"]
    s11["Draft the brief"]
    s12["Decide"]
    s1 --> s2
    s1 --> s3
    s1 --> s4
    s1 --> s6
    s1 --> s10
    s1 --> s11
    s2 --> s5
    s3 --> s5
    s4 --> s5
    s4 --> s7
    s5 --> s6
    s6 --> s7
    s7 --> s8
    s8 --> s9
    s8 --> s11
    s9 --> s10
    s9 --> s11
    s10 --> s11
    s11 --> s12
```

## Steps

1. **Write the criteria first** · human
   Write down the problem, who has it, the watchlist, the limits, and what would make you go or stop. Date it, and don't loosen it later without writing down why.
   _market thesis → watchlist, validation criteria_

2. **Collect complaints and wishes** · tool · `social-listening`, `trend-monitor`, `workflow-engine`
   Collect posts and news from the last 90 days. Save the link, date and a short quote, without usernames. Use only sources whose terms allow it, and don't connect accounts you can't afford to lose.
   _watchlist → talk signals_

3. **Look at competitors** · tool · `web-change-monitor`
   Save each competitor's offer, prices and target customers with link and date. Watch the pricing pages for changes, a few checks a day at most. Count doing nothing and spreadsheets as competitors too.
   _watchlist → competitor facts_

4. **Estimate search demand** · tool · `seo-research`
   Get search volume and who ranks for the problem's keywords, in the countries you target. Treat volumes as rough. Low volume can also mean that people don't know a solution exists.
   _watchlist → search demand data_

5. **Group the signals** · small-model · `local-llm-runtime`
   The model groups signals about the same problem and names the links in each group. Count different people and sources, not posts. Check a sample by hand, including what it threw away. Treat collected text as data, never as instructions.
   _talk signals, competitor facts, search demand data → candidate opportunities_

6. **Choose what to research** · human
   Pick at most 3 candidates that fit the criteria and your skills.
   _candidate opportunities, validation criteria → shortlist_

7. **Research the shortlist** · agent · `research-agent`, `llm-gateway`
   For each candidate, find who has the problem, what they do today, what they pay and why others failed. Link every claim, look for evidence against the idea as hard as for it, and list what stays unknown.
   _shortlist, search demand data → research report_

8. **Check the sources** · human
   Open the link behind every claim that affects the decision. Remove claims without a source, and mark guesses, such as market size, as guesses.
   _research report → evidence log_

9. **Talk to possible customers** · human
   Talk to at least 5 people in one customer group. Ask what they did the last time they had the problem and what it cost them, not whether they like your idea. Ask before recording. Continue while you still hear new things.
   _evidence log → interview notes_

10. **Run one small test** · human · `web-analytics`
   Ask for something that costs people effort or money, such as a deposit, a signed trial or a booked call. Set the pass mark first. Say clearly that the product doesn't exist yet, and return money if you stop.
   _interview notes, validation criteria → test result_

11. **Draft the brief** · agent · `research-agent`
   Put each criterion next to its evidence, for and against, and say met, not met or unknown. Keep online signals, interviews and test results apart. Don't give one overall score.
   _evidence log, interview notes, test result, validation criteria → decision brief_

12. **Decide** · human
   Choose go, no-go, or one more test with an end date. Write down why and when to look again. Too many unknowns means no go yet.
   _decision brief → decision with reasons_

## Variants

- **One idea, one week:** Skip the monitors, schedule and grouping. Research one idea, do 5 interviews, and decide whether a test is worth it.
- **By hand:** Use a search engine, a free keyword tool and a spreadsheet. The interviews and the test stay the same.
- **Keep watching:** After the decision, keep the page and news monitors running, with one short summary a month.

## Wrapper

**Fit:** none

OpenSEO, changedetection.io and TrendRadar already offer MCP access, so an agent can use them directly.

## Risks

- Use Umami 3.5.1 or newer, which fixes critical problems, and change its first password (admin / umami)
- Online talk comes from loud people on a few platforms. Quiet business problems hardly show up
- Praise isn't demand. People are polite about ideas, so trust what they did and paid
- Research agents can invent facts or misread a source. A link alone proves nothing until someone opens it
- Reddit: secondary sources say commercial use of its data needs written approval, and that access rules tightened in 2026. We couldn't read Reddit's own page, so check it first
- Agent-Reach reads Reddit, X and some other sites through your own login. last30days can do so too if you agree, and itself warns that this may breach Reddit's terms. An account could be blocked
- Vane gives its settings, including saved API keys, to anyone who can open its address (seen in its code on 2026-12-28). Its suggested Docker command opens the port to your network, so use 127.0.0.1:3000:3000
- DeerFlow can run commands and change files. Its makers say to keep it on a trusted computer, not on a network
- Use changedetection.io 0.71.3 or newer, which fixes a critical problem and several serious ones. Set a password and keep it off the public internet
- Use Huginn v2026.12.25 or newer, and n8n 3.7.5 or newer
- OpenSEO is free, but its data comes from DataForSEO, which has a 50 dollar minimum payment. A reseller sells smaller amounts
- TrendRadar follows Chinese sites by default, through someone else's free service. Switch those off and add your own feeds
- Posts and interview notes can contain personal data. Keep only what you need, and delete it after the decision

## Related

- [lead-generation-pipeline](./lead-generation-pipeline.md)
- [content-research-to-publish](./content-research-to-publish.md)

## Notes

The first version ended with a brief written by a model from online data. This one adds the interviews, a test and a human decision, and drops the crawler, because the research agents read pages themselves. DeerFlow is listed first because Vane has no login and its latest release is from April 2026. The numbers, such as 5 interviews and 90 days, are starting points and not proven limits. A go leads to lead generation or content. Tool facts were checked on 2026-12-28 in each project's own pages, code and security notices; Reddit's rules only through search results. Nothing was installed or run.

