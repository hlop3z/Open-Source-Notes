# Customer support desk

**Domain:** business · **Uses:** commercial, internal · **Status:** draft

Bring customer messages into one inbox, draft answers from an approved help center, let people approve them, and turn repeated questions into better docs.

## When to use

Teams answering the same questions by email or chat. Not for emergencies, or for medical, legal or financial advice without a qualified person.

## Parameters

- `channels`: Email, website chat, WhatsApp or others.
- `service_targets`: Reply times by urgency, and support hours.
- `escalation_rules`: Topics that always go to a person, such as refunds, complaints and security.
- `tone_guide`: How replies should sound, with good examples.

## Inputs and outputs

- **In:** customer messages, existing help content
- **Out:** answered requests, improved help center

## Roles

| Role | Why | Candidates | Required |
| --- | --- | --- | --- |
| `helpdesk` | One inbox with owners, history and reply times. | [Chatwoot](https://github.com/chatwoot/chatwoot), [Libredesk](https://github.com/abhinavxd/libredesk), [Zammad](https://github.com/zammad/zammad), [FreeScout](https://github.com/freescout-help-desk/freescout) | yes |
| `team-wiki` | Internal notes and drafts for the approved answers. | [Docmost](https://github.com/docmost/docmost), [AFFiNE](https://github.com/toeverything/AFFiNE) | no |
| `rag-engine` | Finds the right help content for each draft, with its source. | [RAGFlow](https://github.com/infiniflow/ragflow), [AnythingLLM](https://github.com/Mintplex-Labs/anything-llm) | no |
| `local-llm-runtime` | Drafts replies without sending customer data to a hosted model. | [llama.cpp](https://github.com/ggml-org/llama.cpp), [Ollama](https://github.com/ollama/ollama) | no |
| `workflow-engine` | Connects the inbox to drafting and creates the weekly summary. | [n8n](https://github.com/n8n-io/n8n), [Huginn](https://github.com/huginn/huginn) | no |

### License limits

- [n8n](https://github.com/n8n-io/n8n) — commercial: internal business use only

## Flow

```mermaid
flowchart TD
    s1["Write the first answers"]
    s2["Collect and route"]
    s3["Draft a reply"]
    s4["Check and send"]
    s5["Improve the answers"]
    s1 --> s3
    s2 --> s3
    s3 --> s4
    s3 --> s5
    s4 --> s5
```

## Steps

1. **Write the first answers** · human · `team-wiki`
   Answer the 20 most common questions and remove outdated content.
   _existing help content → approved answers_

2. **Collect and route** · tool · `helpdesk`
   Bring messages into one inbox and use rules to tag, assign and escalate them.
   _customer messages → routed requests_

3. **Draft a reply** · agent · `rag-engine`, `local-llm-runtime`, `workflow-engine`
   Draft from approved answers only and link the source. If there is no answer, say so and pass it on.
   _routed requests, approved answers → draft replies_

4. **Check and send** · human · `helpdesk`
   Fix or approve the draft, then send it. People handle every escalated topic.
   _draft replies → answered requests_

5. **Improve the answers** · human · `team-wiki`
   Each week, review repeated questions and rejected drafts, then update the help center.
   _answered requests, draft replies → improved help center_

## Variants

- **No AI:** Use the inbox, saved replies and help center only. Often enough for a small team.
- **Built-in AI:** Use LibreDesk's own help center and AI assistant instead of separate drafting tools.
- **Automatic answers:** Send without approval only for low-risk topics whose drafts were rarely changed for a month.

## Wrapper

**Fit:** none

The helpdesk already has an API and holds the record of each conversation.

## Risks

- Customer messages can contain instructions aimed at the AI; the drafting step must not be able to refund, delete or change accounts
- A confident wrong answer costs more than a slow one
- Messages hold personal data; set how long to keep them
- Chatwoot's enterprise folder needs a paid license
- n8n is for internal use only; use Huginn if you run this for clients

## Related

- [private-document-ai-service](./private-document-ai-service.md)
- [meetings-to-actions](./meetings-to-actions.md)

## Notes

Pick one helpdesk. LibreDesk is light, Zammad suits formal ticketing, FreeScout suits a shared mailbox and Chatwoot suits live chat. Facts checked 2026-12-27; nothing was installed or run.

