# Blueprints

_Generated from `data/blueprints/` — do not edit._

## Business

- [Outbound lead generation pipeline](blueprints/lead-generation-pipeline.md) — draft — Find companies that match an ideal customer profile, enrich them from public sources, score fit with a small local model, load the good ones into a CRM, and draft personalized outreach for a human to review and send.

## Content

- [Content research to publish](blueprints/content-research-to-publish.md) — draft — Turn a topic into a researched, edited article, publish it, and repurpose it into short videos and social posts, with a human editor in the loop.

## Software

- [Self-hosted SaaS foundation](blueprints/self-hosted-saas-foundation.md) — draft — The reusable base for a multi-tenant SaaS on your own servers: deploy platform, git and CI, backend, tenant-aware auth, search, transactional email and monitoring, so each new product starts from features instead of plumbing.

## Products

- [Private document AI service](blueprints/private-document-ai-service.md) — draft — A sellable service: ingest a client's documents, run a private question- answering assistant over them on local models, and hand over a deployed instance with an accuracy report.

## Research

- [Opportunity scan and validation](blueprints/opportunity-scan-and-validation.md) — draft — Continuously watch trends, competitors and search demand in a market, let a small model triage the noise into candidate opportunities, deep-research the promising ones, and end with a go/no-go brief against criteria set up front.

## Agents

- [Repo scout mini-bot](blueprints/repo-scout-minibot.md) — draft — A small fine-tuned model that triages GitHub repos (does it work, is it useful, which role does it fill) served locally and exposed to Claude over MCP, so discovery can screen hundreds of repos for almost nothing.

## Coverage

| Role | Projects | Used in |
| --- | --- | --- |
| `web-crawler` Web crawler | [Scrapling](https://github.com/d4vinci/Scrapling), [Firecrawl](https://github.com/firecrawl/firecrawl), [Crawl4AI](https://github.com/unclecode/crawl4ai) | content-research-to-publish, lead-generation-pipeline, opportunity-scan-and-validation |
| `document-parser` Document parser | [MarkItDown](https://github.com/microsoft/markitdown), [MinerU](https://github.com/opendatalab/MinerU), [Docling](https://github.com/docling-project/docling) | private-document-ai-service |
| `ocr` OCR | [PaddleOCR](https://github.com/PaddlePaddle/PaddleOCR), [Tesseract](https://github.com/tesseract-ocr/tesseract) | private-document-ai-service |
| `social-listening` Social listening | [Agent-Reach](https://github.com/Panniantong/Agent-Reach), [Last30days-skill](https://github.com/mvanhorn/last30days-skill) | content-research-to-publish, opportunity-scan-and-validation |
| `trend-monitor` Trend monitor | [World Monitor](https://github.com/koala73/worldmonitor), [TrendRadar](https://github.com/sansan0/TrendRadar) | opportunity-scan-and-validation |
| `web-change-monitor` Web change monitor | [ChangeDetection](https://github.com/dgtlmoon/changedetection.io) | opportunity-scan-and-validation |
| `seo-research` SEO research | [Open SEO](https://github.com/every-app/open-seo) | opportunity-scan-and-validation |
| `llm-gateway` LLM gateway | [LiteLLM](https://github.com/BerriAI/litellm), [OmniRoute](https://github.com/cheaper-inference/OmniRoute) | content-research-to-publish, lead-generation-pipeline, opportunity-scan-and-validation, repo-scout-minibot |
| `local-llm-runtime` Local LLM runtime | [Ollama](https://github.com/ollama/ollama), [llama.cpp](https://github.com/ggml-org/llama.cpp), [vLLM](https://github.com/vllm-project/vllm), [LocalAI](https://github.com/mudler/LocalAI) | lead-generation-pipeline, private-document-ai-service, repo-scout-minibot |
| `small-llm` Small LLM | [MiniMind](https://github.com/jingyaogong/minimind), [nanochat](https://github.com/karpathy/nanochat) | repo-scout-minibot |
| `model-finetuning` Model fine-tuning | [Unsloth](https://github.com/unslothai/unsloth), [LlamaFactory](https://github.com/hiyouga/LlamaFactory) | repo-scout-minibot |
| `rag-engine` RAG engine | [LlamaIndex](https://github.com/run-llama/llama_index), [RAGFlow](https://github.com/infiniflow/ragflow), [AnythingLLM](https://github.com/Mintplex-Labs/anything-llm), [PrivateGPT](https://github.com/zylon-ai/private-gpt) | private-document-ai-service |
| `research-agent` Research agent | [Vane](https://github.com/ItzCrazyKns/Vane), [DeerFlow](https://github.com/bytedance/deer-flow) | opportunity-scan-and-validation |
| `agent-skills` Agent skills | [Marketing Skills](https://github.com/coreyhaines31/marketingskills) | lead-generation-pipeline |
| `mcp-server-kit` MCP server kit | [MCP Reference Servers](https://github.com/modelcontextprotocol/servers) | repo-scout-minibot |
| `chat-ui` Chat UI | [Open WebUI](https://github.com/open-webui/open-webui), [AnythingLLM](https://github.com/Mintplex-Labs/anything-llm) | private-document-ai-service |
| `crm` CRM | [CRM](https://github.com/trycompai/crm), [Twenty](https://github.com/twentyhq/twenty) | lead-generation-pipeline |
| `email-server` Email server | [Stalwart](https://github.com/stalwartlabs/stalwart), [Mailflare](https://github.com/coworkinc/mailflare) | lead-generation-pipeline, self-hosted-saas-foundation |
| `cms` CMS / publishing | [Ghost](https://github.com/TryGhost/Ghost), [Strapi](https://github.com/strapi/strapi) | content-research-to-publish |
| `writing-assistant` Writing assistant | [Harper](https://github.com/automattic/harper), [Humanizer](https://github.com/blader/humanizer) | content-research-to-publish |
| `video-generation` Video generation | [MoneyPrinterTurbo](https://github.com/harry0703/MoneyPrinterTurbo), [Remotion](https://github.com/remotion-dev/remotion) | content-research-to-publish |
| `workflow-engine` Workflow engine | [n8n](https://github.com/n8n-io/n8n), [Huginn](https://github.com/huginn/huginn) | content-research-to-publish, lead-generation-pipeline, opportunity-scan-and-validation, self-hosted-saas-foundation |
| `backend-platform` Backend platform | [Supabase](https://github.com/supabase/supabase), [Appwrite](https://github.com/appwrite/appwrite) | self-hosted-saas-foundation |
| `identity` Identity & auth | — | self-hosted-saas-foundation |
| `deploy-platform` Deploy platform | [Coolify](https://github.com/coollabsio/coolify) | private-document-ai-service, self-hosted-saas-foundation |
| `git-hosting` Git hosting | [Gitea](https://github.com/go-gitea/gitea) | self-hosted-saas-foundation |
| `search-engine` Search engine | [Meilisearch](https://github.com/meilisearch/meilisearch) | self-hosted-saas-foundation |
| `uptime-monitoring` Uptime monitoring | [Uptime Kuma](https://github.com/louislam/uptime-kuma) | self-hosted-saas-foundation |
| `observability` Observability | [Grafana](https://github.com/grafana/grafana), [Netdata](https://github.com/netdata/netdata) | self-hosted-saas-foundation |

## Gaps

- `identity`: no catalog project has this role
- self-hosted-saas-foundation: identity (required, no candidates)
