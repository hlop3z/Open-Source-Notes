# Meetings to actions

**Domain:** business · **Uses:** commercial, internal, personal · **Status:** tried

Record a meeting with consent, turn it into decisions and tasks with owners and dates, have a person confirm them, and follow up until they're done.

## When to use

Teams that leave meetings unsure who does what. Not for meetings where recording is banned or where notes could cause legal problems.

## Parameters

- `consent_rule`: How people are told about recording and AI notes, and how they can refuse.
- `retention`: How long to keep audio, transcripts and notes, including copies in backups.
- `note_template`: The sections you want, such as decisions, tasks, risks and open questions.
- `reminder_rule`: When to remind an owner, and who hears about overdue tasks.

## Inputs and outputs

- **In:** agenda, meeting audio
- **Out:** tracked tasks, decision notes, deletion record

## Roles

| Role | Why | Candidates | Required |
| --- | --- | --- | --- |
| `meeting-recorder` | Captures and transcribes the call, either on your computer or with a bot. Speaker names differ a lot between tools; see the notes. | [Meetily](https://github.com/Zackriya-Solutions/meetily), [anarlog](https://github.com/fastrepl/anarlog), [Vexa](https://github.com/Vexa-ai/vexa) | yes |
| `speech-to-text` | Transcribes a recording you already have, such as a voice memo. | [whisper.cpp](https://github.com/ggml-org/whisper.cpp), [Whisper](https://github.com/openai/whisper) | no |
| `local-llm-runtime` | Finds decisions and tasks without sending the transcript to a hosted model. | [llama.cpp](https://github.com/ggml-org/llama.cpp), [Ollama](https://github.com/ollama/ollama) | no |
| `project-management` | Gives each task an owner, a date and a status. | [Plane](https://github.com/makeplane/plane) | yes |
| `team-wiki` | Keeps decisions where people can find them. | [Docmost](https://github.com/docmost/docmost), [AFFiNE](https://github.com/toeverything/AFFiNE) | no |
| `workflow-engine` | Creates tasks after approval and sends reminders. | [n8n](https://github.com/n8n-io/n8n), [Huginn](https://github.com/huginn/huginn) | no |

### License limits

- [n8n](https://github.com/n8n-io/n8n) — commercial: internal business use only

## Flow

```mermaid
flowchart TD
    s1["Set the agenda and get consent"]
    s2["Record and transcribe"]
    s3["Find decisions and tasks"]
    s4["Confirm"]
    s5["Create tasks"]
    s6["Follow up"]
    s7["Delete recordings"]
    s1 --> s2
    s1 --> s3
    s2 --> s3
    s2 --> s4
    s2 --> s7
    s3 --> s4
    s4 --> s5
    s4 --> s7
    s5 --> s6
```

## Steps

1. **Set the agenda and get consent** · human
   Write the decisions needed. Tell everyone about the recording and AI notes before it starts, and don't record if anyone refuses.
   _agenda → agreed agenda_

2. **Record and transcribe** · tool · `meeting-recorder`, `speech-to-text`
   Transcribe the call, with speaker names where the tool supports them. Before ending, read each task aloud with its owner's name and date, so they're in the transcript even without speaker names.
   _meeting audio, agreed agenda → transcript_

3. **Find decisions and tasks** · agent · `local-llm-runtime`
   List decisions, tasks, owners and dates, each with the exact quote it came from. Give it the meeting date, so "next Friday" becomes a real date. Read long meetings in parts, or it misses tasks. Mark missing owners and dates as unknown, and owners whose name isn't in the quote as guesses. Set aside anything whose quote isn't in the transcript. Give it no tools, only text in and text out.
   _transcript, agreed agenda → draft notes_

4. **Confirm** · human
   Check each quote, correct names and dates, remove anything private, and add what was missed. Owners agree to their tasks before the notes are approved.
   _draft notes, transcript → approved notes_

5. **Create tasks** · tool · `project-management`, `team-wiki`, `workflow-engine`
   Add tasks to the board and save the decisions, both linked to the notes. Check for an existing task first, so a second run doesn't create duplicates.
   _approved notes → tracked tasks, decision notes_

6. **Follow up** · tool · `project-management`, `workflow-engine`
   Remind owners before the date and list overdue tasks for the next agenda. People decide whether to finish, move or drop them.
   _tracked tasks → open task list_

7. **Delete recordings** · human
   Once the notes are approved, delete the audio and transcript on the agreed date, including the recorder's extra copies and backups. Note what was deleted.
   _transcript, approved notes → deletion record_

## Variants

- **No bot in the call:** Use Meetily or anarlog on your own computer. Best for private meetings. Nobody sees a bot in the call, so telling people matters even more.
- **Whole team:** Use a self-hosted Vexa so Meet and Teams transcripts arrive in one place with speaker names. Run its speech service yourself too, or the audio goes to Vexa's hosted one. Try Zoom before relying on it.
- **Voice memos:** Skip the recorder and transcribe a memo with whisper.cpp.

## Wrapper

**Fit:** none

The recorder and the task board already have what's needed; the approved notes are the handover. Plane's API and webhooks cover automatic tasks.

## Risks

- Recording without consent is illegal in many places
- Transcripts mix up names, numbers and speakers, so tasks need a person's approval
- A model can invent tasks or miss real ones; an exact quote exposes many inventions, but only a person who was there can spot what's missing
- Anyone in the meeting can say something the model takes as an instruction (a spoken prank payment became a task in 5 of 12 tries), so it must not create tasks or send messages by itself
- Transcripts, notes and backups can leak even after the audio is deleted; protect them all and delete them on schedule
- Vexa keeps a raw copy of the sound by default, even with recording off; set VEXA_CAPTURE_SIGNAL_DEFAULT=false. It deletes nothing by age until you set one
- Vexa needs an up-to-date version; an older one let anyone who could reach it read transcripts without signing in (fixed in April 2026)
- Plane, n8n and Huginn all fixed security problems in December 2026, some of them serious in n8n and Huginn; keep them updated and off the internet
- n8n is for internal use only, so use Huginn if you sell this as a service

## Related

- [customer-support-desk](./customer-support-desk.md)
- [ai-leadership-team](./ai-leadership-team.md)
- [private-office](./private-office.md)

## Notes

Start with one weekly meeting and create the tasks by hand. Speaker names: Meetily's free edition has none (they're in its paid version). anarlog's on-device ones need an Apple Silicon Mac; elsewhere, plan to label speakers yourself. Vexa names speakers but leaves some blank when people talk over each other. whisper.cpp has only experimental speaker-change marks. anarlog's Windows and Linux builds are beta and transcribe after the meeting, not live. Custom note templates are paid in both Meetily and anarlog, so for your own template, use the setup in stacks/meetings-to-actions. Vexa 1.0 is a pre-release, and its README says Zoom sound and transcripts aren't proven yet. Docmost's API keys are paid, so in the free edition paste the decisions in by hand. Plane's default installer sets up its Commercial Edition; the open-source Community Edition is a separate install. Facts checked 2026-12-27. The record and extract steps were tried that day with whisper.cpp and Ollama on finished recordings; the setup is in stacks/meetings-to-actions. In made-up meetings read by computer voices, 223 of 228 tasks were found, and owners were right for 74 of 76 when the tasks were read aloud at the end but only 103 of 152 when they weren't. In two real public meetings it found 4 of 5 official actions, but also listed 8 things that weren't, and took proposals for decisions. Recording a live call, Meetily, anarlog, Vexa, Plane, the wiki and the automatic steps weren't tried.

