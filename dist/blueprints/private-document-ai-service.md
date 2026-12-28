# Private document AI service

**Domain:** products · **Uses:** commercial, internal · **Status:** tried

A sellable service: ingest a client's documents, run a private question- answering assistant over them on local models, and hand over a deployed instance with an accuracy report. Documents stay on hardware the client controls or has agreed to.

## When to use

Clients with lots of internal documents and a reason not to send them to hosted AI (legal, healthcare, finance, government, or just policy). Not a fit when the client's documents are mostly images or handwriting, or when they need hosted-model quality and are fine with the data policy.

## Parameters

- `client_sector`: Sector and the document types it uses (contracts, manuals, policies).
- `deployment`: On the client's hardware, or a managed box you run for them.
- `access_groups`: Who may see which documents. Each group needs its own separate index.
- `accuracy_bar`: The score it must reach before people use it, agreed before testing.
- `pricing`: Setup fee plus monthly support, per-seat, or per-corpus.
- `hardware_budget`: GPU/CPU available, which sets model size.

## Inputs and outputs

- **In:** client document set, client questions, hardware budget
- **Out:** deployed client instance, accuracy report

## Roles

| Role | Why | Candidates | Required |
| --- | --- | --- | --- |
| `document-parser` | Turn PDFs and office files into clean, structured text. | [MinerU](https://github.com/opendatalab/MinerU), [Docling](https://github.com/docling-project/docling), [MarkItDown](https://github.com/microsoft/markitdown) | yes |
| `ocr` | Handle scanned pages. | [PaddleOCR](https://github.com/PaddlePaddle/PaddleOCR), [Tesseract](https://github.com/tesseract-ocr/tesseract) | no |
| `rag-engine` | Chunk, index and retrieve with citations. AnythingLLM and RAGFlow are ready-made apps; LlamaIndex and PrivateGPT are for building your own. | [RAGFlow](https://github.com/infiniflow/ragflow), [LlamaIndex](https://github.com/run-llama/llama_index), [AnythingLLM](https://github.com/Mintplex-Labs/anything-llm), [PrivateGPT](https://github.com/zylon-ai/private-gpt) | yes |
| `local-llm-runtime` | Serve the answer model on the client's hardware. | [Ollama](https://github.com/ollama/ollama), [LocalAI](https://github.com/mudler/LocalAI), [vLLM](https://github.com/vllm-project/vllm) | yes |
| `chat-ui` | The interface users actually log into. | [Open WebUI](https://github.com/open-webui/open-webui), [AnythingLLM](https://github.com/Mintplex-Labs/anything-llm) | no |
| `deploy-platform` | Repeatable installs across clients. | [Coolify](https://github.com/coollabsio/coolify) | no |

### License limits

- [MinerU](https://github.com/opendatalab/MinerU) — commercial: online services must credit it
- [Open WebUI](https://github.com/open-webui/open-webui) — commercial: branding must stay above 50 users per 30 days
- [Open WebUI](https://github.com/open-webui/open-webui) — internal: branding must stay above 50 users per 30 days

## Flow

```mermaid
flowchart TD
    s1["Agree scope and questions"]
    s2["Parse documents"]
    s3["Index"]
    s4["Serve model"]
    s5["Assemble assistant"]
    s6["Test and score"]
    s7["Test privacy and safety"]
    s8["Deploy and hand over"]
    s1 --> s2
    s1 --> s3
    s1 --> s5
    s1 --> s6
    s1 --> s7
    s2 --> s3
    s2 --> s6
    s3 --> s5
    s4 --> s5
    s5 --> s6
    s5 --> s7
    s5 --> s8
    s6 --> s8
    s7 --> s8
```

## Steps

1. **Agree scope and questions** · human
   Agree the documents, who may see them, and the accuracy bar. Write 20-50 real questions with known answers and their source page. Add about ten that the documents can't answer.
   _client document set, client questions → scoped corpus, evaluation questions, access rules_

2. **Parse documents** · tool · `document-parser`, `ocr`
   Convert everything to Markdown with page references; OCR scanned pages. List files that failed, and compare a sample of tables and scans with the originals.
   _scoped corpus → clean markdown, parsing report_

3. **Index** · tool · `rag-engine`
   Embed with a local model and keep source links. Make a separate index for each access group, instead of asking the model to keep secrets.
   _clean markdown, access rules → document index_

4. **Serve model** · tool · `local-llm-runtime`
   Pick a model whose license allows the use and that fits in memory with room for the retrieved text. Turn off the runtime's cloud features.
   _hardware budget → model endpoint_

5. **Assemble assistant** · tool · `rag-engine`, `chat-ui`
   Connect the index and model behind the chat UI, with citations and a login per person. Tell it to say when the documents have no answer. Turn off telemetry, web access and agent tools.
   _document index, model endpoint, access rules → private assistant_

6. **Test and score** · human
   Score three things separately: right answers with the right source, made-up answers to the unanswerable questions, and wrong refusals. Fix problems, then score again with some questions you kept aside.
   _private assistant, evaluation questions, parsing report → accuracy report_

7. **Test privacy and safety** · human
   Sign in as each group and ask about documents it may not see. Add a test document with hidden instructions and see if the model obeys them. If it does, limit who can add documents and check outside files first. Block internet access and check it still works. Delete a document and check its content is gone from answers.
   _private assistant, access rules → safety report_

8. **Deploy and hand over** · human · `deploy-platform`
   Install only if both reports are acceptable to the client, with known weaknesses written down. Repeat a short test there, set up backups, train admins, and agree who updates it and when to test again.
   _accuracy report, safety report, private assistant → deployed client instance_

## Variants

- **All-in-one:** Use AnythingLLM as both RAG engine and chat UI, with Ollama for the model. Best first try. Use its Docker version, because the desktop app has no user accounts.
- **Internal tool:** Same blueprint for your own company's docs; skip pricing and handover.

## Wrapper

**Fit:** none

AnythingLLM's API already uploads documents and asks questions, and Docling has its own command line. The questions and scores fit in a spreadsheet.

## Risks

- Local model quality below client expectations; set them with the evaluation
- A citation doesn't prove the answer is right; people should open the source for anything important
- Documents can contain hidden instructions, and a careful prompt doesn't stop them; in the trial they fooled the model in 5 of 12 questions. Load only trusted documents, and keep agent tools and web access off
- Permissions apply per workspace in AnythingLLM, not per document, and its managers can see every workspace
- New AnythingLLM workspaces start in automatic mode, where the model may use agent tools by itself; switch them to query mode
- AnythingLLM's query mode only refuses when its search finds nothing, so it can still answer from a loosely related passage
- Indexes, chat logs and backups hold the same private content as the documents; protect and delete them the same way
- In AnythingLLM, removing a document from a workspace keeps its text; delete it from My Documents. Even then, the trial found its text in the search index and chat history
- Ollama also offers cloud models; set OLLAMA_NO_CLOUD=1 so documents can't be sent to them
- RAGFlow published several critical security problems in 2025 and 2026, most without naming a fixed version; keep it updated and off the internet
- An open-source app doesn't mean an open model; check the license of the weights you download
- Open WebUI branding must stay above 50 users per 30 days unless you have written permission or an enterprise license
- Online services built on MinerU must visibly credit it

## Related

- [self-hosted-saas-foundation](./self-hosted-saas-foundation.md)

## Notes

The test is the product: the accuracy report is what the client pays for confidence in. Keep the question set and reuse it after every update. The catalog has no tool made for scoring document assistants, so scoring is by hand here. PrivateGPT's open-source version has no user accounts for organizations. Ollama picks a short context on smaller GPUs, so set it yourself or retrieved text can be cut off. The all-in-one variant was tried on 2026-12-27 with six small made-up documents: 26 of 26 answers were right and 10 of 10 unanswerable questions were refused. Larger document sets weren't tested. The setup is in stacks/private-document-ai.

