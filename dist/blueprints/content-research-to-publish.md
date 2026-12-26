# Content research to publish

**Domain:** content · **Uses:** commercial, internal, personal · **Status:** draft

Turn a topic into a researched, edited article, publish it, and repurpose it into short videos and social posts, with a human editor in the loop.

## When to use

Teams or solo creators who publish regularly around a few content pillars and want research and repurposing done for them. Not for news that must be fact- checked in minutes, or for content where the author's own voice is the product and drafting shouldn't be delegated.

## Parameters

- `content_pillars`: The 3-5 themes you publish around.
- `audience`: Who reads it and what they already know.
- `voice_guide`: Tone, words to use and avoid, examples of past pieces.
- `channels`: Where it goes (blog/newsletter, short video, social).

## Inputs and outputs

- **In:** content pillars, voice guide
- **Out:** published article, short videos, social posts

## Roles

| Role | Why | Candidates | Required |
| --- | --- | --- | --- |
| `social-listening` | Find what people are actually asking and saying about the topic right now. | [Last30days-skill](https://github.com/mvanhorn/last30days-skill), [Agent-Reach](https://github.com/Panniantong/Agent-Reach) (unreviewed) | yes |
| `web-crawler` | Pull primary sources and competitor articles into clean text. | [Crawl4AI](https://github.com/unclecode/crawl4ai) (unreviewed), [Firecrawl](https://github.com/firecrawl/firecrawl) (unreviewed) | no |
| `llm-gateway` | Outline and draft with the best model for the job, one API. | [LiteLLM](https://github.com/BerriAI/litellm) (unreviewed) | no |
| `writing-assistant` | Catch grammar issues and strip AI-sounding prose before publishing. | [Humanizer](https://github.com/blader/humanizer), [Harper](https://github.com/automattic/harper) | yes |
| `cms` | Publish the article and the newsletter. | [Ghost](https://github.com/TryGhost/Ghost) (unreviewed), [Strapi](https://github.com/strapi/strapi) (unreviewed) | yes |
| `video-generation` | Turn the article into short vertical videos. | [MoneyPrinterTurbo](https://github.com/harry0703/MoneyPrinterTurbo) (unreviewed), [Remotion](https://github.com/remotion-dev/remotion) (unreviewed) | no |
| `workflow-engine` | Schedule distribution across channels. | [n8n](https://github.com/n8n-io/n8n) (unreviewed), [Huginn](https://github.com/huginn/huginn) (unreviewed) | no |

### License limits

- [Remotion](https://github.com/remotion-dev/remotion) — commercial: paid license above 3 employees
- [Remotion](https://github.com/remotion-dev/remotion) — internal: paid license above 3 employees
- [n8n](https://github.com/n8n-io/n8n) — commercial: internal business use only

## Flow

```mermaid
flowchart TD
    s1["Pick topic"]
    s2["Research"]
    s3["Outline"]
    s4["Draft"]
    s5["Edit"]
    s6["Publish"]
    s7["Repurpose"]
    s8["Distribute"]
    s1 --> s2
    s1 --> s3
    s2 --> s3
    s3 --> s4
    s4 --> s5
    s5 --> s6
    s5 --> s7
    s6 --> s8
    s7 --> s8
```

## Steps

1. **Pick topic** · human
   Choose a topic within a pillar and write a two-line brief (angle, reader takeaway).
   _content pillars → topic brief_

2. **Research** · agent · `social-listening`, `web-crawler`
   Gather recent discussion, common questions, and 5-10 primary sources; save quotes with links.
   _topic brief → research notes_

3. **Outline** · agent · `llm-gateway`
   Propose a structure that answers the questions found, citing notes per section.
   _research notes, topic brief → outline_

4. **Draft** · agent · `llm-gateway`
   Write the draft from the outline in the voice guide.
   _outline, voice guide → draft_

5. **Edit** · human · `writing-assistant`
   Run the writing tools, then edit for accuracy and voice. This is where facts get checked.
   _draft → final article_

6. **Publish** · tool · `cms`
   Publish to the site and send as newsletter if configured.
   _final article → published article_

7. **Repurpose** · tool · `video-generation`, `llm-gateway`
   Cut the article into 3-5 short scripts, render videos, and write matching social posts.
   _final article → short videos, social posts_

8. **Distribute** · tool · `workflow-engine`
   Schedule videos and posts over the following week, linking back to the article.
   _published article, short videos, social posts → scheduled distribution_

## Variants

- **Newsletter-only:** Drop repurpose and distribute; publish through the CMS newsletter.
- **Code-rendered video:** Use Remotion templates for consistent branded videos instead of generated stock footage.

## Wrapper

**Fit:** none

The workflow engine already coordinates this. A wrapper only helps if the research step is reused elsewhere (it is, in opportunity scanning); then a shared research skill beats a new CLI.

## Risks

- Factual errors from drafting; the edit step must check claims against notes
- Platform rules on AI-generated media disclosure
- n8n's license covers internal business use only; use Huginn (MIT) if you sell this as a service to clients
- Remotion needs a paid license for for-profit companies with more than 3 employees

## Related

- [opportunity-scan-and-validation](./opportunity-scan-and-validation.md)
- [lead-generation-pipeline](./lead-generation-pipeline.md)

