# Marketing engine

**Domain:** content · **Uses:** commercial, internal · **Status:** reviewed

Run one small marketing campaign at a time: measure first, choose a topic people look for, prepare a page, emails and posts, have a person approve the final versions, publish, answer people, and decide from real results what to do next.

## When to use

Small teams with an offer that people already buy and time to answer replies. Not for a product nobody has bought yet; use opportunity-scan-and-validation first. Not for writing to people who never signed up.

## Parameters

- `offer`: What you sell, to whom, and proof that it works.
- `channels`: Suggested start is one page and one channel you already use. Add another only when the first one works.
- `conversion_goal`: The one action that counts, such as a purchase, form or call.
- `brand_rules`: Tone, words to avoid, and a list of claims with the proof for each.
- `limits`: Most money and hours per month, and what result would make you stop.

## Inputs and outputs

- **In:** offer, brand rules
- **Out:** published campaign, answered replies, results review

## Roles

| Role | Why | Candidates | Required |
| --- | --- | --- | --- |
| `web-analytics` | Shows which channel led to the goal. | [Umami](https://github.com/umami-software/umami) | yes |
| `cms` | Publishes the page. Any website you can already edit works too. | [Ghost](https://github.com/TryGhost/Ghost), [Strapi](https://github.com/strapi/strapi) | no |
| `seo-research` | Finds what people search for and what is wrong with the site. Claude SEO needs Claude Code; OpenSEO needs paid search data. | [Claude SEO](https://github.com/AgriciDaniel/claude-seo), [Open SEO](https://github.com/every-app/open-seo) | no |
| `agent-skills` | Adds know-how to the drafting agent. Marketing Skills is general, LinkedIn Skills is for LinkedIn posts, and Cinetic Studio is for short launch and demo videos. | [Marketing Skills](https://github.com/coreyhaines31/marketingskills), [LinkedIn Skills](https://github.com/sergebulaev/linkedin-skills), [Cinetic Studio](https://github.com/Leonxlnx/cinetic) | no |
| `local-llm-runtime` | Drafts on your own computer at no cost per text. | [Ollama](https://github.com/ollama/ollama) | no |
| `writing-assistant` | Cleans up drafts before the check. Both work in English only. | [Harper](https://github.com/automattic/harper), [Humanizer](https://github.com/blader/humanizer) | no |
| `marketing-automation` | Sends email series to people who signed up. For a simple newsletter, Ghost is enough. | [Mautic](https://github.com/mautic/mautic) | no |
| `social-publishing` | Schedules posts and holds them for approval. | [TryPost](https://github.com/trypostit/trypost) | no |

## Flow

```mermaid
flowchart TD
    s1["Set up measurement"]
    s2["Find demand"]
    s3["Choose the campaign"]
    s4["Draft everything"]
    s5["Check and approve"]
    s6["Check the mailing list"]
    s7["Publish"]
    s8["Answer people"]
    s9["Review results"]
    s1 --> s2
    s1 --> s3
    s1 --> s9
    s2 --> s3
    s3 --> s4
    s3 --> s9
    s4 --> s5
    s5 --> s6
    s5 --> s7
    s6 --> s7
    s7 --> s8
    s7 --> s9
    s8 --> s9
```

## Steps

1. **Set up measurement** · human · `web-analytics`
   Track the one goal, test it yourself, and write down the last 4 weeks as a baseline. Also ask new customers how they found you, because tools miss a lot.
   _offer → baseline results_

2. **Find demand** · tool · `seo-research`
   List searches that show buying intent, questions customers really asked, and problems that hold your pages back. Set a spending limit before using paid search data.
   _offer, baseline results → topic list_

3. **Choose the campaign** · human
   Pick one topic, one audience, one goal and an end date. Write down now which result means repeat, change or stop.
   _topic list, baseline results → campaign brief_

4. **Draft everything** · agent · `agent-skills`, `local-llm-runtime`, `writing-assistant`
   Draft the page, emails and posts from the same brief, and clean up the language. Use only claims from the brand rules and show the proof next to each. Never write reviews, customer quotes or results. The agent can't publish or send, so leave the publishing keys out of LinkedIn Skills.
   _campaign brief, brand rules → campaign drafts_

5. **Check and approve** · human
   Check the final versions, after the last tool has changed them: facts, prices, links, image and sound rights, and AI labels. Remove what you can't prove. Any later change needs a new check.
   _campaign drafts, brand rules → approved campaign_

6. **Check the mailing list** · human · `marketing-automation`
   Send only to people who agreed, and keep when and how they did. Leave out everyone who unsubscribed. Send yourself a test and click every link, including unsubscribe.
   _approved campaign → checked mailing list_

7. **Publish** · tool · `cms`, `marketing-automation`, `social-publishing`
   Publish the page first and test the goal. Then send exactly the approved emails and posts, with links that name the channel. Start with a small part of the list. A person can stop everything in one place.
   _approved campaign, checked mailing list → published campaign_

8. **Answer people** · human
   Answer comments and replies, and note common questions. Handle unsubscribe requests within 2 days. Pause the campaign after a mistake, complaints or bad news that makes it look wrong.
   _published campaign → answered replies, customer questions_

9. **Review results** · human · `web-analytics`
   On the end date, compare with the baseline and the rule you wrote. A few sales more or less can be chance. Count sales or requests, not views, include your hours, and then repeat, change or stop.
   _published campaign, baseline results, campaign brief, customer questions → results review_

## Variants

- **Start small:** One page, one channel you already use and Umami. No email tool or scheduler.
- **Search only:** Use SEO research, a website and analytics. Results can take months.
- **LinkedIn only:** Use LinkedIn Skills for drafts only, then paste the approved posts into LinkedIn yourself. No publishing account needed.
- **Launch video:** Add one short video made with Cinetic Studio. It needs a coding agent and some setup, so try it only after the page works.
- **Agency:** Keep each client's accounts and data apart. The client approves the final versions and is named as responsible.

## Wrapper

**Fit:** none

TryPost and OpenSEO already offer MCP, so an agent can use them directly. The campaign brief ties the rest together.

## Risks

- Umami before 3.5.1 has critical holes, one of which let strangers run code on the server. Use 3.5.1 or newer, change the first password (admin / umami), and avoid public share links
- Use Mautic 7.2.2 or newer, which fixes a critical problem and several serious ones. It holds your contact list, so update it quickly. Mautic names 7.3 as its long-term version
- Umami sets no cookies, but that alone doesn't settle whether you need consent in the EU. Rules differ by country
- Marketing email needs consent in many countries. Gmail wants one-click unsubscribe from bulk senders, requests handled within 2 days, and reported spam below 0.1%, never 0.3%
- USA: made-up reviews and testimonials are banned, including AI-written ones, and fines apply per violation. Other countries have similar rules
- EU and platforms: some AI images, video and text need a label. See content-research-to-publish
- An agent connected to TryPost can do everything its account can. Give it a member account whose posts need approval, never an admin account
- TryPost can copy videos you post elsewhere to your other networks by itself. Leave that off, or they skip the check
- Many pages made only to rank can lower your place in Google or remove you from it
- LinkedIn Skills can post through Publora, an outside service, if you add its key. Without the key it only drafts, which keeps the approval step in charge
- LinkedIn Skills can also read LinkedIn through paid Apify scrapers. That may break LinkedIn's rules and risk your account, so leave the Apify key out and paste the text yourself
- Don't use LinkedIn Skills to comment or reply in bulk. A person writes or approves each one
- The sounds Cinetic Studio links to have their own licenses. Check each one and add the credits it asks for
- Humanizer says it can add facts that weren't in the draft, so the check comes after it
- TryPost started in January 2026 and is still small. Keep your texts somewhere else too

## Related

- [opportunity-scan-and-validation](./opportunity-scan-and-validation.md)
- [content-research-to-publish](./content-research-to-publish.md)
- [lead-generation-pipeline](./lead-generation-pipeline.md)
- [business-reporting](./business-reporting.md)

## Notes

content-research-to-publish covers making one good article; this covers running and measuring a campaign. The first version had an approval step, but no check of the mailing list, nobody answering replies and no rule for stopping. SEO research is no longer required, because a small team can start from customer questions. Numbers such as 4 weeks are starting points. Tool facts were checked on 2026-12-28 in each project's own pages, code and security notices; legal and email rules through search results only. LinkedIn Skills and Cinetic Studio were added on 2026-12-29 from their own documentation. Nothing was installed, sent or published.

