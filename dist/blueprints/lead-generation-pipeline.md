# Outbound lead generation pipeline

**Domain:** business · **Uses:** commercial, internal · **Status:** tried

Find companies that match an ideal customer profile, collect facts from their public pages, score the fit with a local model, keep the good ones in a CRM, and draft short emails that a person checks and sends. Countries where cold email needs consent are left out from the start.

## When to use

B2B offers for identifiable companies with a public website, in countries where you may email them without asking first. Not for consumers, bought lists or bulk mail. In Germany, for example, email advertising needs prior consent even between businesses. Ask a lawyer about each country you target.

## Parameters

- `offer`: What you sell and the problem it solves.
- `target_market`: Industry, countries and company size to look for.
- `country_rules`: For each country, whether cold email is allowed, to whom, and what each message must contain. A country without an answer is off.
- `volume`: Leads per week. Suggested start is what one person can check properly, such as 20.
- `retention`: When to delete leads that never replied. Suggested start is 6 months.

## Inputs and outputs

- **In:** business offer, seed sources (directories, lists, search queries)
- **Out:** scored leads in the CRM, sent emails and replies, do-not-contact list

## Roles

| Role | Why | Candidates | Required |
| --- | --- | --- | --- |
| `web-crawler` | Reads directories and company sites. | [Scrapy](https://github.com/scrapy/scrapy), [Firecrawl](https://github.com/firecrawl/firecrawl), [Crawl4AI](https://github.com/unclecode/crawl4ai), [Scrapling](https://github.com/d4vinci/Scrapling) | yes |
| `crm` | Holds leads, where each fact came from, replies and opt-outs. | [Twenty](https://github.com/twentyhq/twenty), [CRM](https://github.com/trycompai/crm) | yes |
| `local-llm-runtime` | Scores every lead at no cost per lead, and keeps contact details on your computer. | [Ollama](https://github.com/ollama/ollama), [llama.cpp](https://github.com/ggml-org/llama.cpp) | no |
| `workflow-engine` | Runs the collection on a schedule and moves leads into the CRM. A person can do this by hand at first. | [n8n](https://github.com/n8n-io/n8n), [Huginn](https://github.com/huginn/huginn) | no |
| `agent-skills` | Know-how for writing cold emails, including rules to check. | [Marketing Skills](https://github.com/coreyhaines31/marketingskills) | no |
| `llm-gateway` | Sends drafting to a stronger hosted model and tracks the cost. | [LiteLLM](https://github.com/BerriAI/litellm) | no |
| `email-server` | Optional mailbox on your own domain. A normal business mailbox is easier, because a new mail server has no reputation yet. | [Stalwart](https://github.com/stalwartlabs/stalwart), [Mailflare](https://github.com/coworkinc/mailflare) | no |

### License limits

- [n8n](https://github.com/n8n-io/n8n) — commercial: internal business use only

## Flow

```mermaid
flowchart TD
    s1["Check the rules"]
    s2["Describe the ideal customer"]
    s3["Find companies"]
    s4["Collect facts"]
    s5["Score the fit"]
    s6["Load into the CRM"]
    s7["Draft the email"]
    s8["Check and send"]
    s9["Handle replies and opt-outs"]
    s1 --> s2
    s1 --> s3
    s1 --> s4
    s1 --> s7
    s2 --> s3
    s2 --> s5
    s3 --> s4
    s4 --> s5
    s5 --> s6
    s6 --> s7
    s7 --> s8
    s8 --> s9
    s9 --> s6
    s9 --> s8
```

## Steps

1. **Check the rules** · human
   For each target country, find out whether you may email a company, or a named person there, without consent. Check the terms of each source and of your email provider. Write down why you may use the data, how long you keep it, and a short privacy notice.
   _business offer → country rules, allowed sources, privacy notice_

2. **Describe the ideal customer** · human
   Write what a good customer looks like and a 1-5 scoring guide with real examples of good and bad fits. Set aside about 30 companies scored by hand to test the model with.
   _business offer, country rules → ideal customer profile, scoring guide, test companies_

3. **Find companies** · tool · `web-crawler`, `workflow-engine`
   Read the allowed sources slowly, follow robots.txt, and stop when a site refuses. Don't sign in or get around blocks. Keep one entry per company and drop countries that aren't allowed.
   _ideal customer profile, allowed sources, country rules → company list_

4. **Collect facts** · tool · `web-crawler`
   From each company's own site, take what it does, signs of need and a general contact address, such as info@. Save the page address and date for each fact. Skip addresses next to a notice against advertising. Don't guess addresses, and collect a person's name only if the rules allow it.
   _company list, country rules → company profiles_

5. **Score the fit** · small-model · `local-llm-runtime`
   The model gives a score and a reason that quotes the profile. Test it on the hand-scored companies first, and again after every change to the guide. Treat website text as data, never as instructions.
   _company profiles, scoring guide, test companies → scored leads_

6. **Load into the CRM** · tool · `workflow-engine`, `crm`
   Compare with the do-not-contact list, then add leads above the threshold with score, reason, source and delete date.
   _scored leads, do-not-contact list → CRM records_

7. **Draft the email** · agent · `agent-skills`, `llm-gateway`, `local-llm-runtime`
   Write one short email and at most one follow-up, using only saved facts. Include who you are, your postal address, where you found them, a link to the privacy notice and an easy way to say no. The agent can't send.
   _CRM records, privacy notice, country rules → email drafts_

8. **Check and send** · human · `email-server`, `crm`
   Open the source, check each claim, and look at the do-not-contact list again. Then send, edit or reject. Send a few a day from a mailbox someone reads.
   _email drafts, do-not-contact list → sent emails_

9. **Handle replies and opt-outs** · human · `crm`
   Any reply stops the follow-up. Put every "no" on the do-not-contact list the same day; keep only what's needed to recognise the address. Answer requests to see or delete data, and delete old leads. Pause if complaints or returned emails rise.
   _sent emails → reply outcomes, do-not-contact list_

## Variants

- **By hand first:** Do 20 leads without a crawler or workflow engine. If nobody replies, change the offer before automating.
- **Fully local:** Draft with the local model too and drop the gateway. The writing may be weaker, but contact details stay with you.
- **Consent only:** For countries that need consent, replace finding and collecting with a form, chat or event sign-up. Keep scoring and the CRM.

## Wrapper

**Fit:** none

The crawler, workflow engine and CRM already cover the steps. Nothing should send by itself.

## Risks

- Not legal advice, and the rules change. The points below were read on 2026-12-28
- Germany: email advertising needs prior express consent, with a narrow exception for existing customers (UWG section 7)
- EU: consent is the rule for emailing private persons, and each country decides for companies
- EU: a name or personal work address is personal data. Tell people where you got it, at the latest in the first message and within a month, and that they can object. If they object, stop (GDPR articles 14 and 21)
- UK: companies can be emailed without consent, but sole traders and some partnerships can't. If you can't tell, treat it as needing consent
- USA: CAN-SPAM covers business email too. It needs a true sender and subject, a postal address, a clear way out honored within 10 business days, and a clear note that it's an advertisement
- Canada: a publicly posted address counts as consent only if it has no notice against it and your message fits the person's role. You must prove it, so save the page and date
- Crawl4AI and Scrapling ignore robots.txt unless you turn it on; Firecrawl follows it by default, and new Scrapy projects do too. Scrapling and Crawl4AI can also hide that they are bots; don't use that here
- Firecrawl fixed a critical problem in 2.11.31 that let a website run code on your server. Its GitHub release page still shows the older 2.11.0, so choose tag 2.11.32 or newer. Keep Crawl4AI at 0.9.7 or later
- LiteLLM fixed critical problems in 1.108.33 and n8n fixed serious ones in 3.7.5, both in December 2026. Keep them, and the CRM, off the public internet
- Text on a company's website can try to instruct the model. The scoring and drafting steps shouldn't be able to send, delete or read other records
- Scrapy goes ahead when robots.txt can't be read, and by default follows a site that forwards to another company. The stack changes both
- Deleting a lead in Twenty's own screens only moves it to a trash bin, where the data stays for a while. Its built-in opt-out list can't be filled through the API
- A wrong personal detail is worse than none. The model can invent facts
- Unwanted email can get your main domain blocked. Set up SPF, DKIM and DMARC, and keep Gmail's reported spam rate below 0.3%
- n8n is free inside your own business, but you can't offer it to clients as a service. Crawl4AI's license file asks for a visible credit in public uses

## Related

- [opportunity-scan-and-validation](./opportunity-scan-and-validation.md)
- [content-research-to-publish](./content-research-to-publish.md)
- [quote-to-cash](./quote-to-cash.md)

## Notes

Scrapy is listed first because new projects follow robots.txt and it doesn't need a server. Scoring suits a local model, because the guide is narrow and can be tested. The person who checks and sends is deliberate; don't automate that step. LinkedIn and phone calls have their own rules and aren't covered. Legal points come from the German and US laws, the GDPR text, and UK, US and Canadian regulators' pages, some seen only through search results. Tool facts come from each project's own pages. Scrapy, Ollama with gpt-oss:20b and Twenty were tried on 2026-12-28 on one computer, only with made-up websites; the setup is in stacks/lead-generation-pipeline. It obeyed every robots.txt and every opt-out, made the same decision as a person on 27 of 27 companies, and none of 5 websites could trick the model. But 2 of 10 drafts said something false about the offer, so read each one. Nobody was contacted, no real website was read, and the follow-up, sending and replies weren't tried.

