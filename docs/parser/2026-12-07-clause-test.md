<!-- doc-status: current; normative: no -->
# Real issuer wordings through the terms parser (7 Dec 2026)

State Board jobs `t-midas-clauses` (60 card-agreement clauses, MID-GEM-13, second-read by Muse 15 of 15) and `t-midas-lines`
(40 statement lines, MID-GEM-14). Each wording was read by `build.parse_terms` as if it had been pasted into a card's
`terms:` line. The parser is protected: nothing in it was changed. The test that keeps this result is `test/test_clause_corpus.py`.

## What holds

- **No wording becomes a false number.** None of the 100 produced an APR, promo APR, minimum, due day, limit or end date.
  Prose such as "If your new balance is $30 or less, your minimum payment will be the new balance" or "0% introductory APR
  for 15 months" is left alone rather than misread.
- **The negations hold.** "no deferred interest", "deferred interest: none" and "not deferred interest" stay unflagged.
- **The deferred-interest flag is right** wherever the words "deferred interest" appear (8 of 8 such wordings).

## What is missed

The parser flags deferred interest only on the words "deferred interest". The same trap in other words passes as an ordinary
promotion, so Midas would treat it as a true 0 % offer and skip its deferred-interest warning:

| Set | Row | Issuer | Wording |
|---|---|---|---|
| clauses | 17 | Wells Fargo | interest will be charged to your Account from the purchase date |
| clauses | 29 | Synchrony Bank | "No Payments + No Interest if paid in full purchase" |
| clauses | 31 | Bread Financial / Comenity | any remaining balance and interest from the transaction date is added |
| lines | 7, 12, 16 | PayPal Credit (Synchrony Bank), Synchrony Bank, Wells Fargo | No Interest if Paid in Full (within 6, 12, 18 or 24 months) |
| lines | 17 | PayPal Credit (Synchrony Bank) | No Payments + No Interest if paid in full purchase |
| lines | 25 | Best Buy (Citibank, N.A.) | Interest Accrues from Date of Purchase if Not Paid in Full |
| lines | 26 | Best Buy (Citibank, N.A.) | $607 Accrued interest during promotional period |
| lines | 34 | Capital One | Same As Cash / Monthly Payment Credit Plan |
| lines | 40 | CFPB (Regulation Z model clause G-18(H)) | You must pay your promotional balance in full by [date] to avoid paying accrued interest charges |

Not misreads, but silently ignored (no value recorded): a promotion stated in months ("0% introductory APR for 15 months from
account opening", clauses 44 and 50), "Balance Transfer promotional APR: 0.00%" (line 24) and a US-style date "01/31/2019"
(line 6). The book's own format (`promo 0% until 2027-08-01`) is unaffected; these only matter if issuer text is pasted in.

## The fix, waiting for Joseph's OK

Widen the deferred-interest test in `parse_terms` to these wordings, keeping today's negation rule:

```
deferred[\s-]*interest
| no\s+interest\s+if\s+paid\s+in\s+full
| same[\s-]+as[\s-]+cash
| interest\s+(?:will\s+be\s+)?(?:accrues?|charged|imposed|assessed)\s+(?:to\s+your\s+account\s+)?from\s+(?:the\s+)?(?:date\s+of\s+(?:the\s+)?purchase|purchase\s+date|transaction\s+date)
| interest\s+from\s+the\s+(?:purchase|transaction)\s+date
| accrued\s+interest\s+(?:charges?\s+)?during\s+(?:the\s+)?promotional
| in\s+full\s+by\s+.{0,30}to\s+avoid\s+(?:paying\s+)?accrued\s+interest
```

Tried on a copy, not applied: it reads all 11 missed wordings right, changes nothing among the other 89, keeps the three
negations, and changes the flag on none of the 21 `terms:` lines in the 25 parser cases (`test/parser_cases.json`). With the
OK, the change is these lines in `parse_terms` plus emptying `KNOWN_GAPS` in the test.
