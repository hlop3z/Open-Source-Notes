# Business reporting

**Domain:** business · **Uses:** commercial, internal · **Status:** tried

Agree what each number means, calculate it the same way every time, show it on one page and send a short weekly explanation that a person has checked.

## When to use

Teams whose numbers live in several tools and never match. Not for live machine monitoring, or when one spreadsheet already answers the question.

## Parameters

- `questions`: The five decisions the report should help with.
- `metric_definitions`: Name, formula, source and owner of each number.
- `data_sources`: Databases, exports and apps, with read-only access.
- `schedule`: When data refreshes and who receives the report.

## Inputs and outputs

- **In:** business questions, source data
- **Out:** trusted dashboard, weekly report

## Roles

| Role | Why | Candidates | Required |
| --- | --- | --- | --- |
| `data-integration` | Copies data out of the business apps into one database. | [dlt](https://github.com/dlt-hub/dlt), [Meltano](https://github.com/meltano/meltano), [Airbyte](https://github.com/airbytehq/airbyte) | no |
| `data-transformation` | Builds and tests clean tables from raw data. | [dbt](https://github.com/dbt-labs/dbt) | no |
| `business-intelligence` | Shows the numbers and lets people explore them. | [Metabase](https://github.com/metabase/metabase), [Superset](https://github.com/apache/superset), [Evidence](https://github.com/evidence-dev/evidence) | yes |
| `metrics-layer` | Makes an AI agent use the agreed definitions when it writes a query. | [WrenAI](https://github.com/Canner/WrenAI) | no |
| `web-analytics` | Adds website visits and conversions. | [Umami](https://github.com/umami-software/umami) | no |
| `local-llm-runtime` | Writes the explanation without sharing private numbers. | [llama.cpp](https://github.com/ggml-org/llama.cpp), [Ollama](https://github.com/ollama/ollama) | no |
| `workflow-engine` | Refreshes data on schedule and sends the approved report. | [n8n](https://github.com/n8n-io/n8n), [Huginn](https://github.com/huginn/huginn) | no |

### License limits

- [Airbyte](https://github.com/airbytehq/airbyte) — commercial: Cannot be offered to others as a hosted or managed service (Elastic License 2.0)
- [n8n](https://github.com/n8n-io/n8n) — commercial: internal business use only

## Flow

```mermaid
flowchart TD
    s1["Define the numbers"]
    s2["Collect the data"]
    s3["Clean and test"]
    s4["Build the dashboard"]
    s5["Draft the explanation"]
    s6["Check and send"]
    s1 --> s3
    s1 --> s4
    s1 --> s5
    s2 --> s3
    s3 --> s4
    s3 --> s5
    s4 --> s6
    s5 --> s6
```

## Steps

1. **Define the numbers** · human
   Choose up to ten metrics and write each formula, source and owner. Check what each source column really means; names can mislead.
   _business questions → metric definitions_

2. **Collect the data** · tool · `data-integration`, `workflow-engine`, `web-analytics`
   Copy source data to a reporting database through read-only access. Record when each source was updated.
   _source data → raw tables_

3. **Clean and test** · tool · `data-transformation`
   Build one table per topic and test for missing, duplicate and impossible values. Stop if a test fails.
   _raw tables, metric definitions → tested tables_

4. **Build the dashboard** · human · `business-intelligence`
   Put the metrics on one page with targets, trends and the date of the data.
   _tested tables, metric definitions → trusted dashboard_

5. **Draft the explanation** · agent · `metrics-layer`, `local-llm-runtime`
   Describe the largest changes using queried numbers only. Separate facts from possible causes. For each change, answer first: are both periods complete and equally long? Is it a big percentage of a small number? Did one customer or order cause it? Did the way it's counted change? Say so when the data can't tell.
   _tested tables, metric definitions → draft explanation_

6. **Check and send** · human
   Compare each number with the dashboard. Check the draft's claims about period lengths, percentages and causes against the data, and look for orders listed twice. Compare price with quantity, and each channel on its own, because the AI often misses those. Remove any cause the data doesn't show, add context and send.
   _draft explanation, trusted dashboard → weekly report_

## Variants

- **Small start:** Connect Metabase to one database through a read-only view that defines each number. Skip data copying, the metrics layer and AI.
- **Reports as code:** Use Evidence, so each report is a text file with history and review.
- **Client reports:** Keep each client's data separate and use Huginn instead of n8n.

## Wrapper

**Fit:** none

WrenAI already gives agents access through MCP, and the BI tool serves people.

## Risks

- Use Umami 3.5.1 or newer, which fixes critical problems, and change its first password (admin / umami)
- AI can write a query that runs but answers the wrong question; keep definitions in one place
- Give reporting tools read-only access, never write access to live systems
- A column name can mislead; in Bigcapital, BALANCE is the subtotal before discounts, not the amount owed
- Dashboards can expose salaries or customer data; set access by role
- Metabase and WrenAI have paid parts with separate licenses

## Related

- [ai-leadership-team](./ai-leadership-team.md)
- [quote-to-cash](./quote-to-cash.md)

## Notes

Start with exports or one direct database connection; add a data integration tool once several apps feed the report. The small start is in stacks/business-reporting. On 2026-12-27 it was run with made-up invoices from stacks/quote-to-cash, and its totals matched. Data copying, dbt, the metrics layer, web analytics and scheduled reports have not been run. The questions in the explanation step were tested on 2026-12-28 with gpt-oss 20B on ten small made-up reports, three times each, against the first two sentences alone. With the questions, the draft gave the real cause, or said the data can't tell, for 19 of 30 points instead of 7.5. Drafts that named a reason the data doesn't contain, even as a possibility, fell from 29 to 9 of 30. Drafts with a wrong figure or false statement rose from 4 to 16 of 30, often a claim that two months were equally long. Neither found orders listed twice, and the questions did worse when a price rise hid falling sales. Half the reports had causes the questions ask about, which is where most of the gain came from. The same AI assistant wrote the reports, the questions and the grades, and could often tell the drafts apart while grading.

