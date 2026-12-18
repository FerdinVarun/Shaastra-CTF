# Scan Mania (osint)

- **Team:** Cyber Knights
- **Members:** Ferdin varun B, Thilak C
- **AI chat:** <shared chat link>
- **Flag:** `Shaastra{Th!s_1s_the_fl@g}`

## Recon

The archive contained a 100 MB disk image `diskkkk.img`. A quick partition scan showed an ext4 filesystem starting at sector 2048 (offset `2048 * 512`). The image contained a typical home directory with `Desktop`, `Documents`, `Music`, and `Pictures`.

## Approach

1. Parsed the ext4 superblock and group descriptor tables to locate inode tables, then read inodes and extents with a custom parser (`parse_ext4.py`) to extract the files.
2. Relevant files in `Pictures/`:
   - `Pictures/flag` — an image containing handwritten text: `_the_fl@g}`
   - `Pictures/window.png` — an image whose metadata held a hidden string
3. Opened the HEIC/HEIF photos with `pillow-heif` and converted them to PNG to read them.
4. In the `window.png` metadata (MakerNote), found the base64 string:

   ```
   Vm14U1MySXlSa2RpUm14VllXdEtjVmxzVmxwTk1WcHlXa2MxYUZJd01UUlVNR2h2WVcxU05rMUVhejA9
   ```

   Decoding it repeatedly as Base64 (5 layers) produced:

   ```
   Vm14... -> ... -> U2hhYXN0cmF7VGghc18xcw== -> Shaastra{Th!s_1s
   ```

5. Combined the decoded prefix `Shaastra{Th!s_1s` with the handwritten suffix `_the_fl@g}` from the `flag` image.

## Scripts

- `solves/scan-mania/parse_ext4.py` — parses the ext4 partition and extracts the files.
- `solves/scan-mania/convert_heic.py` — converts the HEIC images to PNG.
- `solves/scan-mania/decode_makernote.py` — repeated Base64 decoding of the hidden MakerNote string.
- `solves/scan-mania/inspect_heic.py` — EXIF/metadata inspection.
- `solves/scan-mania/qr_scan.py` — QR scan attempt helper.
- `solves/scan-mania/parse_ext4_out.txt` — extracted directory/file listing.
- `solves/scan-mania/extracted/` — extracted files (including `Pictures_flag` and `Documents_*`).

## Result

```
Shaastra{Th!s_1s + _the_fl@g}  ->  Shaastra{Th!s_1s_the_fl@g}
```

## AI usage

Solved during the event with AI assistance; all scripts and captured outputs are included in this repository.
