## Changelog
- **Better sensitive-data search:** finds passwords (only the value is blacked out), Bearer tokens, Stripe and AWS secret keys, IPv6 addresses and US Social Security numbers, and no longer calls order or build numbers phone numbers.

## Learning
Redact the value, keep the label (card 130)
A search pattern can name one part of its match (here `value`), so `Password: x` blacks out only `x` and the report still says what was hidden. Where two patterns overlap, the earlier one in the list wins, so whole secrets are listed first. A search like this is a helper, not a guarantee: the tester still reviews the screenshot.
