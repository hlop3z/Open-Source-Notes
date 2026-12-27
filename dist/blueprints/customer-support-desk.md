# Customer support desk

**Domain:** business · **Uses:** commercial, internal · **Status:** tried

Bring customer messages into one inbox, answer them from an approved help center, watch reply times, and turn repeated questions into better docs. Works without AI; AI drafts for people to approve are an add-on.

## When to use

Teams answering the same questions by email or chat. Not for emergencies, or for medical, legal or financial advice without a qualified person.

## Parameters

- `channels`: Email, website chat, WhatsApp or others.
- `service_targets`: Reply times by urgency, and support hours.
- `escalation_rules`: Topics that always go to a person, such as refunds, complaints and security.
- `ai_limits`: If you add AI, how many test drafts must pass before it starts. Suggested start is 24 of 30.
- `tone_guide`: How replies should sound, with good examples.

## Inputs and outputs

- **In:** customer messages, existing help content
- **Out:** answered requests, improved help center

## Roles

| Role | Why | Candidates | Required |
| --- | --- | --- | --- |
| `helpdesk` | One inbox with owners, history, reply times and a public help center. | [Chatwoot](https://github.com/chatwoot/chatwoot), [Libredesk](https://github.com/abhinavxd/libredesk), [Zammad](https://github.com/zammad/zammad), [FreeScout](https://github.com/freescout-help-desk/freescout) | yes |
| `team-wiki` | Internal notes that customers should not see. | [Docmost](https://github.com/docmost/docmost), [AFFiNE](https://github.com/toeverything/AFFiNE) | no |
| `rag-engine` | AI add-on. Finds the right help content for each draft, with its source. | [RAGFlow](https://github.com/infiniflow/ragflow), [AnythingLLM](https://github.com/Mintplex-Labs/anything-llm) | no |
| `local-llm-runtime` | AI add-on. Drafts replies without sending customer data to a hosted model. | [llama.cpp](https://github.com/ggml-org/llama.cpp), [Ollama](https://github.com/ollama/ollama) | no |
| `workflow-engine` | AI add-on. Connects the inbox to drafting. | [n8n](https://github.com/n8n-io/n8n), [Huginn](https://github.com/huginn/huginn) | no |

### License limits

- [n8n](https://github.com/n8n-io/n8n) — commercial: internal business use only

## Flow

```mermaid
flowchart TD
    s1["Write the first answers"]
    s2["Collect and route"]
    s3["Watch reply times"]
    s4["Test the AI (add-on)"]
    s5["Draft a reply (add-on)"]
    s6["Answer"]
    s7["Improve the answers"]
    s1 --> s4
    s1 --> s5
    s1 --> s6
    s2 --> s3
    s2 --> s5
    s2 --> s6
    s3 --> s6
    s3 --> s7
    s4 --> s5
    s5 --> s6
    s5 --> s7
    s6 --> s7
```

## Steps

1. **Write the first answers** · human · `helpdesk`, `team-wiki`
   Answer the 20 most common questions, remove outdated content and publish the answers in the helpdesk's help center. Keep internal notes in the wiki.
   _existing help content → approved answers_

2. **Collect and route** · tool · `helpdesk`
   Bring messages into one inbox. Use rules to tag and assign them, and send escalated topics straight to a person.
   _customer messages → routine requests, escalated requests_

3. **Watch reply times** · tool · `helpdesk`
   Alert the assigned person and one named person before a reply target is missed, and again if it is.
   _routine requests, escalated requests → reply time alerts_

4. **Test the AI (add-on)** · human · `rag-engine`, `local-llm-runtime`
   Run it on about 30 real past questions, including some it should refuse. Start only if enough drafts pass and none is harmful. Test again after changing the model or the instructions.
   _approved answers → tested AI setup_

5. **Draft a reply (add-on)** · agent · `rag-engine`, `local-llm-runtime`, `workflow-engine`
   Draft from approved answers only and link the source. If there is no answer, write no draft and leave it to a person.
   _routine requests, approved answers, tested AI setup → draft replies_

6. **Answer** · human · `helpdesk`
   Answer from the approved answers, or check and fix the draft if there is one, then send. A person writes every reply to an escalated request.
   _routine requests, escalated requests, reply time alerts, approved answers, draft replies → answered requests_

7. **Improve the answers** · human · `helpdesk`, `team-wiki`
   Each week, review repeated questions, missed targets and rejected drafts, then update the help center.
   _answered requests, reply time alerts, draft replies → improved help center_

## Variants

- **No AI (start here):** Skip the two add-on steps and their three roles. Use the inbox, saved replies and help center. Often enough for a small team.
- **AI drafts:** Add the test and draft steps once the answers are good and volume is high enough to matter.
- **Built-in AI:** Use LibreDesk's own AI assistant instead of separate drafting tools. It answers live chat itself, so test it first and limit it to low-risk topics.
- **Automatic answers:** Send without approval only for low-risk topics with at least 50 drafts, 95% or more of them sent unchanged. Go back to approval if that drops.

## Wrapper

**Fit:** none

The helpdesk already has an API and holds the record of each conversation.

## Risks

- An alert sent only to the assigned person can reach nobody if the request is unclaimed; always add a named person
- Reply targets count support hours, so check that the hours, days and time zone match yours
- Customer messages can contain instructions aimed at the AI; the drafting step must not be able to refund, delete or change accounts
- A confident wrong answer costs more than a slow one
- Messages hold personal data; set how long to keep them
- Chatwoot's help center is free, but its reply time targets are a paid feature
- n8n is for internal use only; use Huginn if you run this for clients

## Related

- [private-document-ai-service](./private-document-ai-service.md)
- [meetings-to-actions](./meetings-to-actions.md)

## Notes

Pick one helpdesk. LibreDesk is light, Zammad suits formal ticketing, FreeScout suits a shared mailbox and Chatwoot suits live chat. LibreDesk and Zammad include both a help center and reply time targets; FreeScout's README lists neither, so check its modules. The AI limits are suggested starting points, not standards. The No AI version with LibreDesk is in stacks/customer-support-desk. On 2026-12-27 it was run with made-up emails: routing, escalation, a reply and follow-up, reply alerts and the help center. AI drafting, live chat, WhatsApp and a real mail provider have not been run.

