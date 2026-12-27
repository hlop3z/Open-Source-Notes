# Meetings to actions

**Domain:** business · **Uses:** commercial, internal, personal · **Status:** draft

Record a meeting with consent, turn it into decisions and tasks with owners and dates, have a person confirm them, and follow up until they're done.

## When to use

Teams that leave meetings unsure who does what. Not for meetings where recording is banned or where notes could cause legal problems.

## Parameters

- `consent_rule`: How people are told about recording and how they can refuse.
- `retention`: How long to keep audio, transcripts and notes.
- `note_template`: The sections you want, such as decisions, tasks, risks and open questions.

## Inputs and outputs

- **In:** agenda, meeting audio
- **Out:** tracked tasks, decision notes

## Roles

| Role | Why | Candidates | Required |
| --- | --- | --- | --- |
| `meeting-recorder` | Captures and transcribes the call, either on your computer or with a bot. | [Meetily](https://github.com/Zackriya-Solutions/meetily), [anarlog](https://github.com/fastrepl/anarlog), [Vexa](https://github.com/Vexa-ai/vexa) | yes |
| `local-llm-runtime` | Summarizes private meetings without a hosted model. | [llama.cpp](https://github.com/ggml-org/llama.cpp), [Ollama](https://github.com/ollama/ollama) | no |
| `project-management` | Gives each task an owner, a date and a status. | [Plane](https://github.com/makeplane/plane) | yes |
| `team-wiki` | Keeps decisions where people can find them. | [Docmost](https://github.com/docmost/docmost), [AFFiNE](https://github.com/toeverything/AFFiNE), [Open Notebook](https://github.com/lfnovo/open-notebook) | no |
| `workflow-engine` | Creates tasks after approval and sends reminders. | [n8n](https://github.com/n8n-io/n8n), [Huginn](https://github.com/huginn/huginn) | no |

### License limits

- [n8n](https://github.com/n8n-io/n8n) — commercial: internal business use only

## Flow

```mermaid
flowchart TD
    s1["Set the agenda"]
    s2["Record and transcribe"]
    s3["Find decisions and tasks"]
    s4["Confirm"]
    s5["Create tasks"]
    s1 --> s2
    s1 --> s3
    s2 --> s3
    s3 --> s4
    s4 --> s5
```

## Steps

1. **Set the agenda** · human
   Write the decisions needed and tell everyone if the meeting will be recorded.
   _agenda → agreed agenda_

2. **Record and transcribe** · tool · `meeting-recorder`
   Transcribe the call with speaker names where possible. Stop if anyone refuses.
   _meeting audio, agreed agenda → transcript_

3. **Find decisions and tasks** · agent · `local-llm-runtime`
   List decisions, tasks, owners and dates, each with the quote it came from. Mark missing owners as unknown.
   _transcript, agreed agenda → draft notes_

4. **Confirm** · human
   Correct names, dates and anything private, then approve the notes.
   _draft notes → approved notes_

5. **Create tasks** · tool · `project-management`, `team-wiki`, `workflow-engine`
   Add tasks to the board and save the decisions, both linked to the notes.
   _approved notes → tracked tasks, decision notes_

## Variants

- **No bot in the call:** Use Meetily or anarlog on your own computer. Best for private meetings.
- **Whole team:** Use a self-hosted Vexa so transcripts for Meet, Teams and Zoom arrive in one place.
- **Voice memos:** Skip the recorder and transcribe a memo with whisper.cpp.

## Wrapper

**Fit:** none

The recorder and the task board already have what's needed; the approved notes are the handover.

## Risks

- Recording without consent is illegal in many places
- Transcripts mix up names, numbers and speakers, so tasks need a person's approval
- A leaked transcript is worse than a lost one; delete audio on schedule
- n8n is for internal use only

## Related

- [customer-support-desk](./customer-support-desk.md)
- [ai-leadership-team](./ai-leadership-team.md)

## Notes

Start with one weekly meeting and create the tasks by hand. anarlog's Windows and Linux builds are beta. Facts checked 2026-12-27; nothing was installed or run.

