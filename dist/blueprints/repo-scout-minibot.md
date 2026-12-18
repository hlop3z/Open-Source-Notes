# Repo scout mini-bot

**Domain:** agents · **Status:** draft

A small fine-tuned model that triages GitHub repos (does it work, is it useful, which role does it fill) served locally and exposed to Claude over MCP, so discovery can screen hundreds of repos for almost nothing.

## When to use

Any agent workflow that repeatedly makes the same narrow judgment over many items, using this catalog's own discovery as the example. The pattern fits classification, extraction and scoring; it does not fit open-ended reasoning.

## Parameters

- `task`: The narrow judgment (here keep/skip + role for a repo; elsewhere any label set).
- `label_source`: Where ground-truth decisions come from (here data/projects and data/seen.yaml).
- `hardware_budget`: Machine to train and serve on; sets base model size.

## Inputs and outputs

- **In:** catalog decisions, seen list, hardware budget, discovery candidates
- **Out:** triage_repo MCP tool, keep/skip verdicts

## Roles

| Role | Why | Candidates | Required |
| --- | --- | --- | --- |
| `llm-gateway` | A strong model labels or explains extra examples to grow the training set. | [LiteLLM](https://github.com/BerriAI/litellm) (unreviewed) | no |
| `small-llm` | The base model to fine-tune, small enough to train on one GPU. | [MiniMind](https://github.com/jingyaogong/minimind), [nanochat](https://github.com/karpathy/nanochat) (unreviewed) | yes |
| `model-finetuning` | Fine-tune the base model on the labeled examples. | [Unsloth](https://github.com/unslothai/unsloth) (unreviewed), [LlamaFactory](https://github.com/hiyouga/LlamaFactory) (unreviewed) | yes |
| `local-llm-runtime` | Serve the fine-tuned model locally. | [Ollama](https://github.com/ollama/ollama) (unreviewed), [llama.cpp](https://github.com/ggml-org/llama.cpp) (unreviewed) | yes |
| `mcp-server-kit` | Expose the model as one tool Claude can call. | [MCP Reference Servers](https://github.com/modelcontextprotocol/servers) (unreviewed) | yes |

## Flow

```mermaid
flowchart TD
    collect["Collect labels"]
    augment["Augment with a teacher"]
    base["Choose base model"]
    finetune["Fine-tune"]
    serve["Serve locally"]
    wrap["Wrap as MCP tool"]
    use["Use in discovery"]
    review["Review and retrain"]
    collect --> augment
    augment --> finetune
    base --> finetune
    finetune --> serve
    serve --> wrap
    wrap --> use
    use --> review
    review --> collect
```

## Steps

1. **Collect labels** · agent
   Turn existing decisions into examples: repo metadata + README excerpt -> keep/skip, category and roles. Kept projects come from data/projects, skips from data/seen.yaml.
   _catalog decisions, seen list → labeled examples_

2. **Augment with a teacher** · agent · `llm-gateway`
   A strong model labels a few hundred more repos and writes short reasons; a human spot-checks.
   _labeled examples → training set_

3. **Choose base model** · human · `small-llm`
   Pick the smallest base model that clears a held-out accuracy bar after a quick trial.
   _hardware budget → base model_

4. **Fine-tune** · tool · `model-finetuning`
   Fine-tune on the training set; keep 15% held out for evaluation.
   _training set, base model → repo-scout model_

5. **Serve locally** · tool · `local-llm-runtime`
   Quantize if needed and serve behind a local API.
   _repo-scout model → local endpoint_

6. **Wrap as MCP tool** · tool · `mcp-server-kit`
   One tool, `triage_repo(repo)`, returning verdict, role guesses and confidence.
   _local endpoint → triage_repo MCP tool_

7. **Use in discovery** · agent
   The discover-projects skill calls the tool on every candidate and only reads READMEs for low-confidence or "keep" verdicts.
   _triage_repo MCP tool, discovery candidates → keep/skip verdicts_

8. **Review and retrain** · human
   Your accept/reject decisions become new labels; retrain monthly.
   _keep/skip verdicts → catalog decisions_

## Variants

- **Business idea scorer:** Same pipeline with ideas as items and go/no-go briefs as labels (see opportunity scanning).
- **No fine-tuning:** Use an off-the-shelf small instruct model with a few-shot prompt; skip collect/augment/finetune to test the idea first.

## Wrapper

**Fit:** mcp

The MCP tool is the product of this blueprint. The same wrapper shape (one narrow tool over a local model) generalizes into a family of mini-bots.

## Risks

- Too few labels; the "No fine-tuning" variant is the honest first step
- Model learns the curator's taste, including its blind spots

## Related

- [opportunity-scan-and-validation](./opportunity-scan-and-validation.md)

## Notes

This dogfoods the repo: it's the judgment step of discover-projects turned into a mini-bot. The pattern (labels from past decisions -> small model -> MCP tool -> human review feeds labels) is the reusable part.

