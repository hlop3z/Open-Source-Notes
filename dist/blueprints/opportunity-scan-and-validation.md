# Opportunity scan and validation

**Domain:** research · **Status:** draft

Continuously watch trends, competitors and search demand in a market, let a small model triage the noise into candidate opportunities, deep-research the promising ones, and end with a go/no-go brief against criteria set up front.

## When to use

Exploring where to build next, validating a product or service idea before investing, or keeping watch on a market you already serve. Not a substitute for talking to customers; it tells you who to talk to and what to ask.

## Parameters

- `market_thesis`: The market or problem space and why you think there's an opening.
- `watchlist`: Keywords, competitors' sites, communities and sources to watch.
- `validation_criteria`: What must be true to go (demand size, competition gap, fit with your skills).

## Inputs and outputs

- **In:** market thesis
- **Out:** go/no-go brief, ongoing signal feed

## Roles

| Role | Why | Candidates | Required |
| --- | --- | --- | --- |
| `trend-monitor` | Track rising topics and public opinion across news and social platforms. | [TrendRadar](https://github.com/sansan0/TrendRadar) (unreviewed), [World Monitor](https://github.com/koala73/worldmonitor) (unreviewed) | yes |
| `social-listening` | Hear the complaints and wishes people post about the space. | [Last30days-skill](https://github.com/mvanhorn/last30days-skill), [Agent-Reach](https://github.com/Panniantong/Agent-Reach) (unreviewed) | no |
| `web-change-monitor` | Alert on competitor pricing, feature and positioning changes. | [ChangeDetection](https://github.com/dgtlmoon/changedetection.io) | no |
| `seo-research` | Measure search demand and who ranks for it. | [Open SEO](https://github.com/every-app/open-seo) | yes |
| `workflow-engine` | Run the watchers on a schedule and collect signals in one place. | [n8n](https://github.com/n8n-io/n8n) (unreviewed), [Huginn](https://github.com/huginn/huginn) (unreviewed) | no |
| `llm-gateway` | Cheap model for triage, stronger model for the brief. | [LiteLLM](https://github.com/BerriAI/litellm) (unreviewed) | no |
| `research-agent` | Multi-step research on each candidate opportunity. | [DeerFlow](https://github.com/bytedance/deer-flow) (unreviewed), [Vane](https://github.com/ItzCrazyKns/Vane) | yes |
| `web-crawler` | Pull competitor sites and sources the research agent cites. | [Crawl4AI](https://github.com/unclecode/crawl4ai) (unreviewed) | no |

## Flow

```mermaid
flowchart TD
    frame["Frame the thesis"]
    trends["Watch trends and talk"]
    competitors["Watch competitors"]
    demand["Measure demand"]
    triage["Triage signals"]
    research["Deep research"]
    brief["Go/no-go brief"]
    frame --> trends
    frame --> competitors
    frame --> demand
    frame --> brief
    trends --> triage
    competitors --> triage
    demand --> research
    triage --> research
    research --> brief
```

## Steps

1. **Frame the thesis** · human
   Write the thesis, the watchlist and the go/no-go criteria before looking at data.
   _market thesis → watchlist, validation criteria_

2. **Watch trends and talk** · tool · `trend-monitor`, `social-listening`, `workflow-engine`
   Daily collection of rising topics and recurring complaints for the watchlist.
   _watchlist → trend signals_

3. **Watch competitors** · tool · `web-change-monitor`, `workflow-engine`
   Alert on changes to competitors' pricing, features and landing pages.
   _watchlist → competitor changes_

4. **Measure demand** · tool · `seo-research`
   Search volume and difficulty for the problem's keywords; who ranks today.
   _watchlist → search demand data_

5. **Triage signals** · small-model · `llm-gateway`
   A small, cheap model clusters signals and flags clusters that recur and match the thesis. Most signals are noise; this keeps the expensive step rare.
   _trend signals, competitor changes → candidate opportunities_

6. **Deep research** · agent · `research-agent`, `web-crawler`
   For each candidate, research the problem, existing solutions, pricing and gaps.
   _candidate opportunities, search demand data → research dossier_

7. **Go/no-go brief** · agent · `llm-gateway`
   Score the dossier against the criteria, list what's unknown, and name the 5 people or communities to interview next. A human makes the call.
   _research dossier, validation criteria → go/no-go brief_

## Variants

- **One-off scan:** Skip scheduling; run trends/competitors/demand once over the last 90 days.
- **Business idea evaluator:** Start from a specific idea instead of a market; triage is skipped and research runs on the idea directly.

## Wrapper

**Fit:** mcp

Exposing `signals(market, since)` and `brief(opportunity)` as MCP tools would let Claude or other agents pull fresh market evidence into any conversation, which is the most reusable output here.

## Risks

- Confirmation bias if criteria are written after seeing data
- Trend tools skew toward loud platforms; quiet B2B demand is underrepresented

## Related

- [lead-generation-pipeline](./lead-generation-pipeline.md)
- [content-research-to-publish](./content-research-to-publish.md)

## Notes

The output of a "go" feeds the other blueprints: lead generation to find the first customers and content to build an audience for the idea.

