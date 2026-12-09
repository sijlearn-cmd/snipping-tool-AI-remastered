## Changelog
- **Sensitive-data finder (logic only):** `find_sensitive` spots emails, card numbers, IBANs, phone numbers, IP addresses, JWTs and API keys in recognised text and returns where each sits, ready for auto-redact once text recognition lands.

## Learning
Check digits (card 64)
Card numbers use the Luhn check and IBANs use mod 97, so a pattern match is confirmed by a small sum. This keeps order numbers and dates from being flagged as secrets.
