# Private document AI service

**Domain:** products · **Uses:** commercial, internal · **Status:** draft

A sellable service: ingest a client's documents, run a private question- answering assistant over them on local models, and hand over a deployed instance with an accuracy report. Data never leaves the client's control.

## When to use

Clients with lots of internal documents and a reason not to send them to hosted AI (legal, healthcare, finance, government, or just policy). Not a fit when the client's documents are mostly images or handwriting, or when they need hosted-model quality and are fine with the data policy.

## Parameters

- `client_sector`: Sector and the document types it uses (contracts, manuals, policies).
- `deployment`: On the client's hardware, or a managed box you run for them.
- `pricing`: Setup fee plus monthly support, per-seat, or per-corpus.
- `hardware_budget`: GPU/CPU available, which sets model size.

## Inputs and outputs

- **In:** client document set, client questions, hardware budget
- **Out:** deployed client instance, accuracy report

## Roles

| Role | Why | Candidates | Required |
| --- | --- | --- | --- |
| `document-parser` | Turn PDFs and office files into clean, structured text. | [MinerU](https://github.com/opendatalab/MinerU) (unreviewed), [Docling](https://github.com/docling-project/docling) (unreviewed), [MarkItDown](https://github.com/microsoft/markitdown) (unreviewed) | yes |
| `ocr` | Handle scanned pages. | [PaddleOCR](https://github.com/PaddlePaddle/PaddleOCR), [Tesseract](https://github.com/tesseract-ocr/tesseract) (unreviewed) | no |
| `rag-engine` | Chunk, index and retrieve with citations. | [RAGFlow](https://github.com/infiniflow/ragflow) (unreviewed), [LlamaIndex](https://github.com/run-llama/llama_index) (unreviewed), [AnythingLLM](https://github.com/Mintplex-Labs/anything-llm) (unreviewed), [PrivateGPT](https://github.com/zylon-ai/private-gpt) (unreviewed) | yes |
| `local-llm-runtime` | Serve the answer model on the client's hardware. | [Ollama](https://github.com/ollama/ollama) (unreviewed), [LocalAI](https://github.com/mudler/LocalAI) (unreviewed), [vLLM](https://github.com/vllm-project/vllm) (unreviewed) | yes |
| `chat-ui` | The interface users actually log into. | [Open WebUI](https://github.com/open-webui/open-webui) (unreviewed), [AnythingLLM](https://github.com/Mintplex-Labs/anything-llm) (unreviewed) | no |
| `deploy-platform` | Repeatable installs across clients. | [Coolify](https://github.com/coollabsio/coolify) (unreviewed) | no |

### License limits

- [MinerU](https://github.com/opendatalab/MinerU) — commercial: online services must credit it
- [Open WebUI](https://github.com/open-webui/open-webui) — commercial: branding must stay above 50 users per 30 days
- [Open WebUI](https://github.com/open-webui/open-webui) — internal: branding must stay above 50 users per 30 days

## Flow

```mermaid
flowchart TD
    s1["Scope with client"]
    s2["Parse documents"]
    s3["Index"]
    s4["Serve model"]
    s5["Assemble assistant"]
    s6["Evaluate"]
    s7["Deploy and hand over"]
    s1 --> s2
    s1 --> s6
    s2 --> s3
    s3 --> s5
    s4 --> s5
    s5 --> s6
    s5 --> s7
    s6 --> s7
```

## Steps

1. **Scope with client** · human
   Agree the document set, 20-50 real questions with known answers, and success criteria.
   _client document set, client questions → scoped corpus, evaluation questions_

2. **Parse documents** · tool · `document-parser`, `ocr`
   Convert everything to Markdown with page references; OCR scanned pages.
   _scoped corpus → clean markdown_

3. **Index** · tool · `rag-engine`
   Chunk and embed with source links; tune chunking per document type.
   _clean markdown → document index_

4. **Serve model** · tool · `local-llm-runtime`
   Pick the largest model the hardware runs at acceptable speed; expose an API.
   _hardware budget → model endpoint_

5. **Assemble assistant** · tool · `rag-engine`, `chat-ui`
   Connect the index and model behind the chat UI with citations on every answer.
   _document index, model endpoint → private assistant_

6. **Evaluate** · human
   Run the evaluation questions, score answers, fix retrieval misses, repeat.
   _private assistant, evaluation questions → accuracy report_

7. **Deploy and hand over** · human · `deploy-platform`
   Install on the target, train admins, agree the update and support cadence.
   _accuracy report, private assistant → deployed client instance_

## Variants

- **All-in-one:** Use AnythingLLM as both RAG engine and chat UI for small clients; faster setup, less tuning.
- **Internal tool:** Same blueprint for your own company's docs; skip pricing and handover.

## Wrapper

**Fit:** cli

An `ingest` CLI (parse + index a folder, print a coverage report) and an `eval` CLI (run the question set, output a scored report) are what make this repeatable per client. Both are thin glue over the chosen tools.

## Risks

- Local model quality below client expectations; set them with the evaluation
- Document permissions (who may see what) are not handled by default
- Open WebUI branding must stay above 50 users per 30 days unless you have written permission or an enterprise license
- Online services built on MinerU must visibly credit it

## Related

- [self-hosted-saas-foundation](./self-hosted-saas-foundation.md)

## Notes

The evaluation step is the product: the accuracy report is what the client pays for confidence in. Keep the question set and reuse it on every update.

