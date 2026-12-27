# Marketing engine

**Domain:** content · **Uses:** commercial, internal · **Status:** draft

Run steady marketing from one plan: find search demand, prepare pages, emails and social posts, get approval, publish, and use real results to choose what to do next.

## When to use

Small teams with a clear offer that need regular marketing. Not for a product nobody has bought yet; talk to customers first.

## Parameters

- `offer`: What you sell, to whom, and proof that it works.
- `channels`: Two or three to start, such as search, email and one social network.
- `conversion_goal`: The one action that counts, such as a purchase, form or call.
- `brand_rules`: Tone, claims you can prove and words to avoid.

## Inputs and outputs

- **In:** offer, brand rules
- **Out:** published campaign, results review

## Roles

| Role | Why | Candidates | Required |
| --- | --- | --- | --- |
| `seo-research` | Finds what people search for and what is wrong with the site. | [Open SEO](https://github.com/every-app/open-seo), [Claude SEO](https://github.com/AgriciDaniel/claude-seo) | yes |
| `agent-skills` | Adds marketing know-how to the drafting agent. | [Marketing Skills](https://github.com/coreyhaines31/marketingskills) | no |
| `writing-assistant` | Cleans up drafts before review. | [Humanizer](https://github.com/blader/humanizer), [Harper](https://github.com/automattic/harper) | no |
| `cms` | Publishes pages and articles. | [Ghost](https://github.com/TryGhost/Ghost), [Strapi](https://github.com/strapi/strapi) | no |
| `marketing-automation` | Sends email sequences to people who agreed to receive them. | [Mautic](https://github.com/mautic/mautic) | no |
| `social-publishing` | Schedules posts and holds them for approval. | [TryPost](https://github.com/trypostit/trypost) | no |
| `web-analytics` | Shows which channel led to the goal. | [Umami](https://github.com/umami-software/umami) | yes |

## Flow

```mermaid
flowchart TD
    s1["Set up measurement"]
    s2["Find demand"]
    s3["Choose the campaign"]
    s4["Draft everything"]
    s5["Approve"]
    s6["Publish"]
    s7["Review results"]
    s1 --> s2
    s1 --> s7
    s2 --> s3
    s3 --> s4
    s4 --> s5
    s5 --> s6
    s6 --> s7
```

## Steps

1. **Set up measurement** · human · `web-analytics`
   Track the one goal and label links by channel before publishing anything.
   _offer → baseline results_

2. **Find demand** · tool · `seo-research`
   List searches that show buying intent and the site problems that hold pages back.
   _offer, baseline results → topic list_

3. **Choose the campaign** · human
   Pick one topic, one audience and one goal for the month.
   _topic list → campaign brief_

4. **Draft everything** · agent · `agent-skills`, `writing-assistant`
   Draft the page, emails and posts from the same brief. Mark every claim that needs proof.
   _campaign brief, brand rules → campaign drafts_

5. **Approve** · human
   Check facts, claims, tone and links. Remove anything you can't prove.
   _campaign drafts → approved campaign_

6. **Publish** · tool · `cms`, `marketing-automation`, `social-publishing`
   Publish the page and schedule emails and posts with labelled links.
   _approved campaign → published campaign_

7. **Review results** · human · `web-analytics`
   Compare with the baseline after two to four weeks. Repeat, change or stop.
   _published campaign, baseline results → results review_

## Variants

- **Search only:** Use SEO research, a CMS and analytics. Slowest to work, least to maintain.
- **Agency:** Keep each client's accounts and data separate, and require client approval in the scheduler.

## Wrapper

**Fit:** none

TryPost already offers MCP and an API; the campaign brief ties the rest together.

## Risks

- Bulk AI content can hurt search ranking and trust; publish less and check more
- Marketing email needs consent and an unsubscribe link in many countries
- Social networks can restrict automated accounts
- Claude SEO is made for Claude Code

## Related

- [content-research-to-publish](./content-research-to-publish.md)
- [lead-generation-pipeline](./lead-generation-pipeline.md)
- [business-reporting](./business-reporting.md)

## Notes

content-research-to-publish covers making one good article; this covers running and measuring campaigns. TryPost is small and new. Facts checked 2026-12-27; nothing was installed or run.

