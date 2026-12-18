# Every Clue Counts (osint)

- **Team:** Cyber Knights
- **Members:** Ferdin varun B, Thilak C
- **Flag:** `Shaastra{900_NICOLLET_MALL}`
**No files — receipt fragment only:**

```
Expect More. Pay Less
Rec#: 0-1375-0044-9281
Items: Winter Gloves, Lip Balm, Deep Moisturizer
```

### What I saw
A partial transcription of a retail receipt: store name, logo, address, barcode, date and payment details missing; only the transaction footer and item list survive. The suspect claims they were out of the country on the day of purchase and that they went to "some mall". Flag format `Shaastra{NAME_OF_THE_MALL}` (uppercase, spaces as underscores, no locality).

### Tools used
- General web search (Target brand-slogan pages, Target store locator, Bluepages Target store pages, Target receipt-format discussions on employee forums) and page fetches saved as evidence.

### The cycle
1. `Expect More. Pay Less` is Target's brand promise/slogan (1994–present) → receipt is from Target.
2. Target REC# format `A-BBBB-CCCC-DDDD-EEEE-F`; explained by Target employees as type / date / store / register / transaction / checksum. In `0-1375-0044-9281` the store group is `1375`: Target store **T-1375**.
3. Target store locator and Bluepages: T-1375 = **Target Mpls Nicollet Mall**, address **900 Nicollet Mall**, Minneapolis, MN 55403.
4. The address gives the mall name with its street number: **900 Nicollet Mall**.
5. Flag format with spaces → underscores, uppercase, no locality: `Shaastra{900_NICOLLET_MALL}`.
6. "Out of the country" is inconsistent with a US Target purchase (the investigator's point — the receipt shows the purchase was in Minneapolis).

### Dead ends / pivots
- I first tried `Shaastra{NICOLLET_MALL}` (dropping the street number from the address) — that was not accepted. Re-reading the store address as it appears on the receipt/locator (`900 Nicollet Mall`) gave the accepted flag.

### Result
```
Target store T-1375 = Target Mpls Nicollet Mall, 900 Nicollet Mall, Minneapolis, MN 55403
Flag: Shaastra{900_NICOLLET_MALL}
```

### Ferdin varun B — my run
I identified the slogan as Target, then matched the receipt number's store group to Target store 1375 and pulled the store's address from the locator. The address itself — 900 Nicollet Mall — is the mall name.

### Thilak C — my run
I cross-checked store 1375 on Bluepages and the saved Target page, tested the flag ordering (store number first, then mall name with underscores), and confirmed the accepted string.
