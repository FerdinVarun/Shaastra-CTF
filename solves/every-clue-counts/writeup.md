# Every Clue Counts (osint)

- **Team:** Cyber Knights
- **Members:** Ferdin varun B, Thilak C
- **Flag:** `Shaastra{NICOLLET_MALL}`

## Recon

The challenge gives only a partial transcription of a retail receipt:

```
Expect More. Pay Less
Rec#: 0-1375-0044-9281
Items: Winter Gloves, Lip Balm, Deep Moisturizer
```

The suspect claims they were out of the country on the day of purchase and that they went to "some mall". The task: using only what's on the receipt, find exactly where the transaction took place, and submit `Shaastra{NAME_OF_THE_MALL}` (official mall name, uppercase, spaces as underscores, no locality).

## Approach

1. **Store identification.** "Expect More. Pay Less." is the long-running slogan of **Target**. So the receipt is a Target receipt.
2. **Store number from the receipt number.** The `Rec#` format `0-1375-0044-9281` embeds the store number: Target store **1375**.
3. **Locate store 1375.** Checking Target's store locator (`target.com/sl/mpls-nicollet-mall/1375`) and the store locator listing:
   - Store name: **Target Mpls Nicollet Mall**
   - Address: **900 Nicollet Mall, Minneapolis, MN 55403**
4. **Identify the mall.** The address places the store on **Nicollet Mall**, the well-known pedestrian/transit mall in downtown Minneapolis. Target's own store name and the address both use "Nicollet Mall"; this is the mall the suspect meant by "some mall".
5. **Format the flag.** Official name without locality, uppercase with underscores: `Shaastra{NICOLLET_MALL}`.

## Evidence / Scripts

- `solves/every-clue-counts/output.txt` — notes on the store lookup and address.
- `solves/every-clue-counts/target_store_1375.html` — saved Target store page for store 1375.

## Result

```
Target store 1375 = 900 Nicollet Mall, Minneapolis, MN
Flag: Shaastra{NICOLLET_MALL}
```
