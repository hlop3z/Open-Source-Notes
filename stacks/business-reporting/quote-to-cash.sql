-- The agreed numbers for invoices, defined once. Run as the database's root user.
-- try.py fills in TENANT_DB (Bigcapital's database for one organization) and PASSWORD.
--
-- invoiced: subtotal - discount + adjustment + tax (unless the prices include tax)
-- due:      invoiced - paid - credited - written off, never below zero
-- overdue:  due, once the due date has passed
-- Drafts are left out. Amounts are in the organization's base currency.
--
-- Bigcapital's BALANCE column is the subtotal before discounts, not what is owed.

CREATE DATABASE IF NOT EXISTS reporting;

CREATE OR REPLACE SQL SECURITY DEFINER VIEW reporting.invoices AS
SELECT
  invoice_no, agreement_no, customer, invoice_date, due_date,
  ROUND(total * rate, 2) AS invoiced,
  ROUND(paid * rate, 2) AS paid,
  ROUND(GREATEST(total - settled, 0) * rate, 2) AS due,
  ROUND(IF(due_date < CURDATE(), GREATEST(total - settled, 0), 0) * rate, 2) AS overdue
FROM (
  SELECT
    i.INVOICE_NO AS invoice_no,
    i.REFERENCE_NO AS agreement_no,
    c.DISPLAY_NAME AS customer,
    i.INVOICE_DATE AS invoice_date,
    i.DUE_DATE AS due_date,
    COALESCE(i.EXCHANGE_RATE, 1) AS rate,
    i.BALANCE
      - IF(i.DISCOUNT_TYPE = 'amount', COALESCE(i.DISCOUNT, 0), i.BALANCE * COALESCE(i.DISCOUNT, 0) / 100)
      + COALESCE(i.ADJUSTMENT, 0)
      + IF(i.IS_INCLUSIVE_TAX, 0, COALESCE(i.TAX_AMOUNT_WITHHELD, 0)) AS total,
    COALESCE(i.PAYMENT_AMOUNT, 0) AS paid,
    COALESCE(i.PAYMENT_AMOUNT, 0) + COALESCE(i.CREDITED_AMOUNT, 0)
      + COALESCE(i.WRITTENOFF_AMOUNT, 0) AS settled
  FROM TENANT_DB.SALES_INVOICES i
  LEFT JOIN TENANT_DB.CONTACTS c ON c.ID = i.CUSTOMER_ID
  WHERE i.DELIVERED_AT IS NOT NULL
) invoices;

-- This user can read the view above and nothing else: no emails, users or settings.
CREATE OR REPLACE USER 'reporting'@'%' IDENTIFIED BY 'PASSWORD';
GRANT SELECT ON reporting.* TO 'reporting'@'%';
