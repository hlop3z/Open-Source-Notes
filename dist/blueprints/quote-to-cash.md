# Quote to cash

**Domain:** business · **Uses:** commercial, internal · **Status:** tried

Take a won conversation all the way to money in the bank: write the quote, get it signed, track the work, send the invoice, chase payment and keep the books, without retyping the same details at each step.

## When to use

Service businesses and small teams that quote, deliver and invoice. Not for shops with instant checkout, payroll, or filing taxes.

## Parameters

- `price_list`: Offers, prices, hourly rates and what each includes.
- `contract_template`: Terms checked by a professional, with fields for the client and scope.
- `billing_rules`: Deposit, milestones, payment terms, taxes and late reminders.
- `approval_limit`: The amount or discount above which someone must approve.

## Inputs and outputs

- **In:** client request, price list, contract template
- **Out:** paid invoice, clean books

## Roles

| Role | Why | Candidates | Required |
| --- | --- | --- | --- |
| `crm` | Holds the client, the deal and its stage. | [Twenty](https://github.com/twentyhq/twenty), [Odoo](https://github.com/odoo/odoo) | yes |
| `e-signature` | Sends the agreement and keeps the signed copy. | [DocuSeal](https://github.com/docusealco/docuseal), [Documenso](https://github.com/documenso/documenso) | yes |
| `time-tracking` | Records billable hours for work that isn't a fixed price. | [Kimai](https://github.com/kimai/kimai) | no |
| `accounting` | Creates invoices, records payments and keeps the books. | [Bigcapital](https://github.com/bigcapitalhq/bigcapital), [ERPNext](https://github.com/frappe/erpnext), [Odoo](https://github.com/odoo/odoo) | yes |
| `payment-processing` | Takes card payments. Bigcapital can also connect to Stripe itself, so try that first. | [Hyperswitch](https://github.com/juspay/hyperswitch) (unreviewed), [Kill Bill](https://github.com/killbill/killbill) (unreviewed) | no |
| `document-parser` | Turns receipts and supplier bills into records to check. | [TaxHacker](https://github.com/vas3k/TaxHacker) | no |
| `workflow-engine` | Passes details between tools and sends reminders. | [n8n](https://github.com/n8n-io/n8n), [Huginn](https://github.com/huginn/huginn) | no |

### License limits

- [n8n](https://github.com/n8n-io/n8n) — commercial: internal business use only

## Flow

```mermaid
flowchart TD
    s1["Write the quote"]
    s2["Get it signed"]
    s3["Deliver and track"]
    s4["Draft the invoice"]
    s5["Check and send"]
    s6["Collect payment"]
    s7["Close the month"]
    s1 --> s2
    s2 --> s3
    s2 --> s4
    s3 --> s4
    s4 --> s5
    s5 --> s6
    s6 --> s7
```

## Steps

1. **Write the quote** · human · `crm`
   Turn the request into scope, price and dates using the price list. Get approval above the limit.
   _client request, price list → approved quote_

2. **Get it signed** · tool · `e-signature`
   Fill the named fields of a ready-made contract template from the quote, send it and store the signed copy. Use the agreement number as its external id.
   _approved quote, contract template → signed agreement_

3. **Deliver and track** · human · `time-tracking`
   Do the work and record hours or finished milestones against the agreement.
   _signed agreement → billable work_

4. **Draft the invoice** · tool · `accounting`, `workflow-engine`
   Create a draft from the approved quote and billable work, with the agreement number as its reference. Flag anything outside the signed scope.
   _signed agreement, billable work → draft invoice_

5. **Check and send** · human · `accounting`
   Check the amount, tax and client details, then send.
   _draft invoice → sent invoice_

6. **Collect payment** · tool · `accounting`, `payment-processing`, `workflow-engine`
   Match payments to invoices and send polite reminders. Pass disputes to a person.
   _sent invoice → paid invoice_

7. **Close the month** · human · `accounting`, `document-parser`
   Check captured receipts, match the bank statement and review unpaid invoices.
   _paid invoice → clean books_

## Variants

- **One system:** Use ERPNext or Odoo for clients, invoices and books. Fewer connections, but more to set up.
- **Fixed price only:** Drop time tracking and invoice by milestone.
- **Receipts only:** Use TaxHacker and accounting to clean up bookkeeping, and skip the sales steps.

## Wrapper

**Fit:** none

The workflow engine already moves data between the tools; accounting stays the record of truth.

## Risks

- Tax, invoice and e-signature rules differ by country; check them with a professional
- AI reads receipts wrong sometimes, so a person must check them before they reach the books
- Retries can create duplicate invoices; use the agreement number as a unique key
- n8n is for internal use only; use Huginn or built-in automations in a service sold to clients
- DocuSeal's free API sends existing templates but can't create them; make each template once by hand
- TaxHacker describes itself as early in development

## Related

- [lead-generation-pipeline](./lead-generation-pipeline.md)
- [business-reporting](./business-reporting.md)

## Notes

Start with signing and accounting, then connect the rest. A ready-made Docker setup for those two is in stacks/quote-to-cash. On 2026-12-27 it was run with made-up data: quote, signed agreement, invoice, PDF and a payment recorded by hand. The CRM, time tracking, receipts, card payments, email and automatic links between the tools have not been run.

