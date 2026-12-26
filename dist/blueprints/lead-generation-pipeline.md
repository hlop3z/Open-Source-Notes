# Outbound lead generation pipeline

**Domain:** business · **Uses:** commercial, internal · **Status:** draft

Find companies that match an ideal customer profile, enrich them from public sources, score fit with a small local model, load the good ones into a CRM, and draft personalized outreach for a human to review and send.

## When to use

B2B products or services that sell to identifiable companies with a public web presence. Not a fit for consumer products or markets where buyers aren't findable online. Check local rules on cold outreach (GDPR, CAN-SPAM) first.

## Parameters

- `offer`: What you sell and the problem it solves.
- `target_market`: Industry, region and company size to prospect.
- `channels`: Outreach channels (email first; LinkedIn or calls are manual add-ons).
- `volume`: Leads per week; sets crawl budget and review load.

## Inputs and outputs

- **In:** business offer, seed sources (directories, lists, search queries)
- **Out:** scored leads in the CRM, reviewed outreach sequences

## Roles

| Role | Why | Candidates | Required |
| --- | --- | --- | --- |
| `web-crawler` | Discover companies from directories and search results, then pull detail from their sites. | [Crawl4AI](https://github.com/unclecode/crawl4ai) (unreviewed), [Firecrawl](https://github.com/firecrawl/firecrawl) (unreviewed), [Scrapling](https://github.com/d4vinci/Scrapling) | yes |
| `local-llm-runtime` | Run the small scoring model cheaply over every lead. | [Ollama](https://github.com/ollama/ollama) (unreviewed), [llama.cpp](https://github.com/ggml-org/llama.cpp) (unreviewed) | no |
| `llm-gateway` | Route outreach drafting to a stronger hosted model and track cost. | [LiteLLM](https://github.com/BerriAI/litellm) (unreviewed), [OmniRoute](https://github.com/cheaper-inference/OmniRoute) (unreviewed) | no |
| `agent-skills` | Copywriting and conversion know-how for the drafting agent. | [Marketing Skills](https://github.com/coreyhaines31/marketingskills) (unreviewed) | no |
| `crm` | System of record for leads, status and follow-ups. | [Twenty](https://github.com/twentyhq/twenty) (unreviewed), [CRM](https://github.com/trycompai/crm) | yes |
| `workflow-engine` | Schedule the crawl, move scored leads into the CRM, trigger drafting. | [n8n](https://github.com/n8n-io/n8n) (unreviewed), [Huginn](https://github.com/huginn/huginn) (unreviewed) | yes |
| `email-server` | Send from your own domain with control over deliverability. | [Stalwart](https://github.com/stalwartlabs/stalwart), [Mailflare](https://github.com/coworkinc/mailflare) | no |

### License limits

- [n8n](https://github.com/n8n-io/n8n) — commercial: internal business use only

## Flow

```mermaid
flowchart TD
    s1["Define ICP and rubric"]
    s2["Discover companies"]
    s3["Enrich profiles"]
    s4["Score fit"]
    s5["Load into CRM"]
    s6["Draft outreach"]
    s7["Review and send"]
    s1 --> s2
    s1 --> s4
    s2 --> s3
    s3 --> s4
    s4 --> s5
    s5 --> s6
    s6 --> s7
```

## Steps

1. **Define ICP and rubric** · human
   Write the ideal customer profile (firmographics, signals of need) and a 1-5 scoring rubric with examples of good and bad fits.
   _business offer → ideal customer profile, scoring rubric_

2. **Discover companies** · tool · `web-crawler`, `workflow-engine`
   Crawl seed sources on a schedule and dedupe by domain.
   _ideal customer profile → raw company list_

3. **Enrich profiles** · tool · `web-crawler`
   Visit each company site; extract what they do, size hints, tech used, hiring pages and a public contact route into a structured profile.
   _raw company list → company profiles_

4. **Score fit** · small-model · `local-llm-runtime`
   A small local model applies the rubric to each profile and returns a score plus one-line reason. Cheap enough to run on every lead.
   _company profiles, scoring rubric → scored leads_

5. **Load into CRM** · tool · `workflow-engine`, `crm`
   Push leads above the threshold into the CRM with score, reason and source.
   _scored leads → crm records_

6. **Draft outreach** · agent · `llm-gateway`, `agent-skills`
   An agent writes a short personalized first email and two follow-ups per lead, grounded in the enriched profile.
   _crm records → outreach drafts_

7. **Review and send** · human · `email-server`, `crm`
   Approve, edit or reject drafts; send approved ones; log replies in the CRM.
   _outreach drafts → sent sequences, reply outcomes_

## Variants

- **Fully local:** Draft with the local runtime too; drop the gateway. Lower quality copy, zero API cost.
- **Inbound-only:** Replace discover/enrich with form submissions or chat leads (e.g. Chatwoot); keep score and load.

## Wrapper

**Fit:** cli

A `leads` CLI with `discover`, `score` and `export` subcommands would let an agent run the pipeline in pieces and re-score with a new rubric, without clicking through the workflow engine.

## Risks

- Scraping terms of service and robots.txt
- Cold-email law and deliverability (warm up the sending domain)
- Scoring drift if the rubric has too few examples

## Related

- [opportunity-scan-and-validation](./opportunity-scan-and-validation.md)
- [content-research-to-publish](./content-research-to-publish.md)

## Notes

The score step is where a mini-bot pays off: the rubric is narrow and stable, so a small model works and it keeps cost proportional to volume. The human review before sending is deliberate; don't automate it away.

