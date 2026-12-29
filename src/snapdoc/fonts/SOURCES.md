# Bundled fonts

These fonts are embedded in PDF reports so every language SnapDoc supports is readable on every PC
([ADR 0007](../../../docs/adr/0007-pdf-fonts.md)). All five are static TrueType (`glyf`) files under the
SIL Open Font License 1.1; each family's licence is next to it (`<family>-OFL.txt`).

They come from the npm registry (`registry.npmjs.org`), downloaded 2026-12-29 with `npm pack`. The packages
repackage Google Fonts. Each archive's SHA-512 matched the `integrity` value the registry gives.

| Package | Archive SHA-256 |
|---|---|
| `@expo-google-fonts/noto-sans@0.4.2` | `98cf14a19b8e67a0e76bfd4d5df98937b9734e6dde570bd750f2259042042548` |
| `@expo-google-fonts/noto-sans-devanagari@0.4.2` | `3686f5de394c1c9674366137d813eaf01320d9939982678fa82f80b422fe0d55` |
| `@expo-google-fonts/noto-sans-sc@0.4.4` | `e18cd1a1fbb95d7c25fc133406dfd1b2b25d718835b51ec23d556dc4b11578a8` |

| File | File in the package | Font version | SHA-256 |
|---|---|---|---|
| NotoSans-Regular.ttf | 400Regular/NotoSans_400Regular.ttf | 2.015 | `fe8c022f48d8dd29f17b744d16f9346f4357e16f7d4f7be58b000ae7c291b614` |
| NotoSans-Bold.ttf | 700Bold/NotoSans_700Bold.ttf | 2.015 | `13a813c49624ae3ba3c5c6e72c5ebffc4b9e1e6ea32f421c04069b037c6ad431` |
| NotoSansDevanagari-Regular.ttf | 400Regular/NotoSansDevanagari_400Regular.ttf | 2.007 | `30f20b135b2b7b8c370ea30dd8c88f5174c1209f0373534ad4c814717f375b9e` |
| NotoSansDevanagari-Bold.ttf | 700Bold/NotoSansDevanagari_700Bold.ttf | 2.007 | `614d1bf087d082e88f0802a6259d96ec846351c0a6fb736294af01fadd09ebac` |
| NotoSansSC-Regular.ttf | 400Regular/NotoSansSC_400Regular.ttf | 2.004 | `d45f67f0a7c0ca3f256950777ce6a61cc7ce5f9696d02900cbbaac25f8aa7d16` |

**How the static files were made:** the package already contains static files, one per weight, so SnapDoc
did not run `fontTools` instancer. The bytes are unchanged; only the file names are ours. The Chinese font was
checked to be weight 400 (not the variable font's default, 100 = Thin) with no `fvar` table.

**Updating a font:** replace the file, then change its row here. `tests/test_pdf_fonts.py` compares the hashes.
