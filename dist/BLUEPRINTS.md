# Blueprints

_Generated from `data/blueprints/` — do not edit._

## By use

_Blueprint pages list known license limits. No limit listed means none is known, not that its license was cleared._

**Commercial**

- [Content research to publish](blueprints/content-research-to-publish.md)
- [Outbound lead generation pipeline](blueprints/lead-generation-pipeline.md)
- [Local media generation studio](blueprints/local-media-studio.md)
- [Private document AI service](blueprints/private-document-ai-service.md)
- [Self-hosted SaaS foundation](blueprints/self-hosted-saas-foundation.md)

**Internal**

- [AI leadership team](blueprints/ai-leadership-team.md)
- [Content research to publish](blueprints/content-research-to-publish.md)
- [Outbound lead generation pipeline](blueprints/lead-generation-pipeline.md)
- [Local media generation studio](blueprints/local-media-studio.md)
- [Opportunity scan and validation](blueprints/opportunity-scan-and-validation.md)
- [Private document AI service](blueprints/private-document-ai-service.md)
- [Repo scout mini-bot](blueprints/repo-scout-minibot.md)
- [Self-hosted SaaS foundation](blueprints/self-hosted-saas-foundation.md)

**Personal**

- [Content research to publish](blueprints/content-research-to-publish.md)
- [Local media generation studio](blueprints/local-media-studio.md)
- [Opportunity scan and validation](blueprints/opportunity-scan-and-validation.md)
- [Repo scout mini-bot](blueprints/repo-scout-minibot.md)

## Business

- [AI leadership team](blueprints/ai-leadership-team.md) — draft — Get a decision memo each week from a small team of AI executives.
- [Outbound lead generation pipeline](blueprints/lead-generation-pipeline.md) — draft — Find companies that match an ideal customer profile, enrich them from public sources, score fit with a small local model, load the good ones into a CRM, and draft personalized outreach for a human to review and send.

## Content

- [Content research to publish](blueprints/content-research-to-publish.md) — draft — Turn a topic into a researched, edited article, publish it, and repurpose it into short videos and social posts, with a human editor in the loop.
- [Local media generation studio](blueprints/local-media-studio.md) — draft — Generate and finish images, video, voice and music on your own GPU.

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
| `web-crawler` Web crawler | [Scrapling](https://github.com/d4vinci/Scrapling), [Firecrawl](https://github.com/firecrawl/firecrawl), [Crawl4AI](https://github.com/unclecode/crawl4ai), [Scrapy](https://github.com/scrapy/scrapy) | content-research-to-publish, lead-generation-pipeline, opportunity-scan-and-validation |
| `document-parser` Document parser | [MarkItDown](https://github.com/microsoft/markitdown), [MinerU](https://github.com/opendatalab/MinerU), [Docling](https://github.com/docling-project/docling) | private-document-ai-service |
| `ocr` OCR | [PaddleOCR](https://github.com/PaddlePaddle/PaddleOCR), [Tesseract](https://github.com/tesseract-ocr/tesseract) | private-document-ai-service |
| `social-listening` Social listening | [Agent-Reach](https://github.com/Panniantong/Agent-Reach), [Last30days-skill](https://github.com/mvanhorn/last30days-skill) | content-research-to-publish, opportunity-scan-and-validation |
| `trend-monitor` Trend monitor | [TrendRadar](https://github.com/sansan0/TrendRadar) | opportunity-scan-and-validation |
| `web-change-monitor` Web change monitor | [ChangeDetection](https://github.com/dgtlmoon/changedetection.io) | opportunity-scan-and-validation |
| `seo-research` SEO research | [Open SEO](https://github.com/every-app/open-seo) | opportunity-scan-and-validation |
| `llm-gateway` LLM gateway | [LiteLLM](https://github.com/BerriAI/litellm), [New API](https://github.com/QuantumNous/new-api), [OmniRoute](https://github.com/cheaper-inference/OmniRoute), [FreeLLMAPI](https://github.com/tashfeenahmed/freellmapi) | ai-leadership-team, content-research-to-publish, lead-generation-pipeline, opportunity-scan-and-validation, repo-scout-minibot |
| `local-llm-runtime` Local LLM runtime | [Ollama](https://github.com/ollama/ollama), [llama.cpp](https://github.com/ggml-org/llama.cpp), [vLLM](https://github.com/vllm-project/vllm), [LocalAI](https://github.com/mudler/LocalAI) | ai-leadership-team, lead-generation-pipeline, local-media-studio, private-document-ai-service, repo-scout-minibot |
| `small-llm` Small LLM | [MiniMind](https://github.com/jingyaogong/minimind) | repo-scout-minibot |
| `model-finetuning` Model fine-tuning | [Unsloth](https://github.com/unslothai/unsloth), [LlamaFactory](https://github.com/hiyouga/LlamaFactory), [AI Toolkit](https://github.com/ostris/ai-toolkit) | local-media-studio, repo-scout-minibot |
| `rag-engine` RAG engine | [LlamaIndex](https://github.com/run-llama/llama_index), [RAGFlow](https://github.com/infiniflow/ragflow), [Serviette](https://github.com/pathwaycom/serviette), [AnythingLLM](https://github.com/Mintplex-Labs/anything-llm), [PrivateGPT](https://github.com/zylon-ai/private-gpt) | private-document-ai-service |
| `research-agent` Research agent | [Vane](https://github.com/ItzCrazyKns/Vane), [DeerFlow](https://github.com/bytedance/deer-flow) | ai-leadership-team, opportunity-scan-and-validation |
| `agent-skills` Agent skills | [Agency-Agents](https://github.com/msitarzewski/agency-agents), [Superpowers](https://github.com/obra/superpowers), [Humanizer](https://github.com/blader/humanizer), [Last30days-skill](https://github.com/mvanhorn/last30days-skill), [Matt Pocock Skills](https://github.com/mattpocock/skills), [Anthropic Skills](https://github.com/anthropics/skills), [Addy Osmani Agent Skills](https://github.com/addyosmani/agent-skills), [Ponytail](https://github.com/DietrichGebert/ponytail), [Caveman](https://github.com/JuliusBrussee/caveman), [UI UX Pro Max](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill), [Taste Skill](https://github.com/Leonxlnx/taste-skill), [Impeccable](https://github.com/pbakaus/impeccable), [Security Audit Skill](https://github.com/cloudflare/security-audit-skill), [Hallmark](https://github.com/Nutlope/hallmark), [Emil Kowalski Skills](https://github.com/emilkowalski/skills), [Marketing Skills](https://github.com/coreyhaines31/marketingskills), [Academic Research Skills](https://github.com/Imbad0202/academic-research-skills), [Scientific Agent Skills](https://github.com/K-Dense-AI/scientific-agent-skills), [Nature Skills](https://github.com/Yuan1z0825/nature-skills), [Obsidian Skills](https://github.com/obsidianmd/obsidian-skills) | ai-leadership-team, lead-generation-pipeline |
| `coding-agent` Coding agent | [OpenCode](https://github.com/anomalyco/opencode), [Codex](https://github.com/openai/codex), [Gemini CLI](https://github.com/google-gemini/gemini-cli), [OpenHands](https://github.com/OpenHands/OpenHands), [Cline](https://github.com/cline/cline), [Goose](https://github.com/aaif-goose/goose), [Open Interpreter](https://github.com/openinterpreter/openinterpreter), [Open Code Review](https://github.com/alibaba/open-code-review) | ai-leadership-team |
| `agent-memory` Agent memory | [Claude-Mem](https://github.com/thedotmack/claude-mem), [Graphify](https://github.com/Graphify-Labs/graphify), [Mem0](https://github.com/mem0ai/mem0), [Hindsight](https://github.com/hindsightai/hindsight), [MemPalace](https://github.com/MemPalace/mempalace), [Understand-Anything](https://github.com/KnowifyLab/Understand-Anything), [CodeGraph](https://github.com/colbymchenry/codegraph), [Codebase Memory MCP](https://github.com/DeusData/codebase-memory-mcp) | — |
| `mcp-server-kit` MCP server kit | [MCP Reference Servers](https://github.com/modelcontextprotocol/servers) | repo-scout-minibot |
| `chat-ui` Chat UI | [Open WebUI](https://github.com/open-webui/open-webui), [LobeHub](https://github.com/lobehub/lobehub), [Cherry Studio](https://github.com/CherryHQ/cherry-studio), [AnythingLLM](https://github.com/Mintplex-Labs/anything-llm), [NextChat](https://github.com/ChatGPTNextWeb/NextChat) | private-document-ai-service |
| `crm` CRM | [CRM](https://github.com/trycompai/crm), [Twenty](https://github.com/twentyhq/twenty) | lead-generation-pipeline |
| `business-intelligence` Business intelligence | [Metabase](https://github.com/metabase/metabase), [Superset](https://github.com/apache/superset) | ai-leadership-team |
| `email-server` Email server | [Stalwart](https://github.com/stalwartlabs/stalwart), [Mailflare](https://github.com/coworkinc/mailflare) | lead-generation-pipeline, self-hosted-saas-foundation |
| `cms` CMS / publishing | [Ghost](https://github.com/TryGhost/Ghost), [Strapi](https://github.com/strapi/strapi) | content-research-to-publish |
| `writing-assistant` Writing assistant | [Harper](https://github.com/automattic/harper), [Humanizer](https://github.com/blader/humanizer) | content-research-to-publish |
| `video-generation` Video generation | [Hyperframes](https://github.com/heygen-com/hyperframes), [FreeField](https://github.com/neuregex/freefield), [OpenJutsu](https://github.com/D3voz/openjutsu), [ComfyUI](https://github.com/Comfy-Org/ComfyUI), [MoneyPrinterTurbo](https://github.com/harry0703/MoneyPrinterTurbo), [Remotion](https://github.com/remotion-dev/remotion) | content-research-to-publish, local-media-studio |
| `media-engine` Media engine | [LocalAI](https://github.com/mudler/LocalAI), [ComfyUI](https://github.com/Comfy-Org/ComfyUI) | local-media-studio |
| `image-generation` Image generation | [FreeField](https://github.com/neuregex/freefield), [ComfyUI](https://github.com/Comfy-Org/ComfyUI), [InvokeAI](https://github.com/invoke-ai/InvokeAI), [Krita AI Diffusion](https://github.com/Acly/krita-ai-diffusion) | local-media-studio |
| `3d-generation` 3D generation | [TRELLIS.2](https://github.com/microsoft/TRELLIS.2) | local-media-studio |
| `voice-generation` Voice generation | [VoiceStudio](https://github.com/debpalash/voicestudio), [Chatterbox](https://github.com/resemble-ai/chatterbox), [GPT-SoVITS](https://github.com/bilibili/GPT-SoVITS), [Voicebox](https://github.com/jamiepine/voicebox) | local-media-studio |
| `music-generation` Music generation | [VoiceStudio](https://github.com/debpalash/voicestudio), [ACE-Step 1.5](https://github.com/ACE-Music/ACE-Step-1.5), [FreeField](https://github.com/neuregex/freefield) | local-media-studio |
| `speech-to-text` Speech to text | [Whisper](https://github.com/openai/whisper), [whisper.cpp](https://github.com/ggml-org/whisper.cpp) | local-media-studio |
| `media-upscaler` Media upscaler | [FreeField](https://github.com/neuregex/freefield), [Upscayl](https://github.com/upscayl/upscayl) | local-media-studio |
| `image-editor` Image editor | [PhotoCraft](https://github.com/storytold/photocraft), [InvokeAI](https://github.com/invoke-ai/InvokeAI), [Krita AI Diffusion](https://github.com/Acly/krita-ai-diffusion) | local-media-studio |
| `video-editor` Video editor | [OpenMontage](https://github.com/openmontageinc/openmontage), [OpenCut](https://github.com/OpenCut-app/OpenCut) | local-media-studio |
| `media-library` Media library | [Immich](https://github.com/immich-app/immich) | local-media-studio |
| `workflow-engine` Workflow engine | [n8n](https://github.com/n8n-io/n8n), [Huginn](https://github.com/huginn/huginn), [Hatchet](https://github.com/hatchet-dev/hatchet), [Temporal](https://github.com/temporalio/temporal) | ai-leadership-team, content-research-to-publish, lead-generation-pipeline, opportunity-scan-and-validation, self-hosted-saas-foundation |
| `job-queue` Job queue | [pg-boss](https://github.com/timgit/pg-boss), [Hatchet](https://github.com/hatchet-dev/hatchet), [BullMQ](https://github.com/taskforcesh/bullmq) | self-hosted-saas-foundation |
| `backend-platform` Backend platform | [Supabase](https://github.com/supabase/supabase), [Appwrite](https://github.com/appwrite/appwrite) | self-hosted-saas-foundation |
| `identity` Identity & auth | [Zitadel](https://github.com/zitadel/zitadel), [Keycloak](https://github.com/keycloak/keycloak) | self-hosted-saas-foundation |
| `deploy-platform` Deploy platform | [Coolify](https://github.com/coollabsio/coolify) | private-document-ai-service, self-hosted-saas-foundation |
| `git-hosting` Git hosting | [Gitea](https://github.com/go-gitea/gitea) | self-hosted-saas-foundation |
| `search-engine` Search engine | [Meilisearch](https://github.com/meilisearch/meilisearch) | self-hosted-saas-foundation |
| `uptime-monitoring` Uptime monitoring | [Uptime Kuma](https://github.com/louislam/uptime-kuma) | self-hosted-saas-foundation |
| `observability` Observability | [Grafana](https://github.com/grafana/grafana), [Netdata](https://github.com/netdata/netdata) | self-hosted-saas-foundation |

## Gaps

None.
