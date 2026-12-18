# Every Clue Counts (osint)

- **Team:** Cyber Knights
- **Members:** Ferdin varun B, Thilak C
- **Flag:** `Shaastra{900_NICOLLET_MALL}`

## Recon

The challenge gives only a partial transcription of a retail receipt:

```
Expect More. Pay Less
Rec#: 0-1375-0044-9281
Items: Winter Gloves, Lip Balm, Deep Moisturizer
```

The suspect claims they were out of the country on the day of purchase and that they went to "some mall". The task: using only what's on the receipt, find exactly where this transaction took place. Flag format: `Shaastra{NAME_OF_THE_MALL}` — official name of the mall, uppercase, spaces as underscores, no locality.

## Approach

1. **Store identification.** "Expect More. Pay Less." is Target's brand promise/slogan (in use since 1994). The receipt is a Target receipt.
2. **Receipt number.** Target REC# format is `A-BBBB-CCCC-DDDD-EEEE-F` (type, date code, store, register, transaction, checksum). In the fragment `0-1375-0044-9281`, the store number **1375** identifies Target store **T-1375**.
3. **Locate store T-1375.** Target's store locator and Bluepages list T-1375 as **Target Mpls Nicollet Mall**, **900 Nicollet Mall, Minneapolis, MN 55403**.
4. **Identify the mall.** The store sits at the address **900 Nicollet Mall** — the mall name includes the street number: **900 Nicollet Mall**.
5. **Format the flag.** Uppercase, spaces as underscores, no locality: `Shaastra{900_NICOLLET_MALL}`.

## Evidence / Scripts

- `solves/every-clue-counts/output.txt` — notes on the store lookup.
- `solves/every-clue-counts/target_store_1375.html` — saved Target store page for store 1375 (`target.com/sl/mpls-nicollet-mall/1375`).

## Result

```
Target store T-1375 = 900 Nicollet Mall, Minneapolis, MN
Flag: Shaastra{900_NICOLLET_MALL}
```
