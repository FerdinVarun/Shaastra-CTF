# Scan Mania (osint)

- **Team:** Cyber Knights
- **Members:** Ferdin varun B, Thilak C
- **Flag:** `Shaastra{Th!s_1s_the_fl@g}`
**File:** `diskkkk.zip` → 100 MB disk image `diskkkk.img`

### What I saw
An MBR disk image. The partition was an ext4 filesystem starting at sector 2048 (offset `2048*512`) with a normal-looking home directory: Desktop, Documents, Music, Pictures.

### Tools used, and why
- A custom Python ext4 reader (`parse_ext4.py`): there is no `mount`/debugfs available in the Windows environment, and the FS is small enough to parse the superblock, group descriptors, inodes and extents directly.
- `pillow-heif` / PIL to open the HEIC/HEIF images and convert them to PNG (`convert_heic.py`, `inspect_heic.py`).
- `decode_makernote.py` for the base64 metadata string.

### The cycle
1. Parsed the ext4 superblock at `2048*512 + 1024`, read 13 group descriptor tables, walked directories and read inodes via `i_block` (extents). Extracted all files into `extracted/`.
2. `Pictures/flag` (also an image) shows handwritten text: `_the_fl@g}`.
3. Looked at metadata of the other photo `Pictures/window.png`: the MakerNote contains a long base64 string:

   ```
   Vm14U1MySXlSa2RpUm14VllXdEtjVmxzVmxwTk1WcHlXa2MxYUZJd01UUlVNR2h2WVcxU05rMUVhejA9
   ```

4. Decoded it repeatedly as Base64 (5 layers): the layers become `VmxSS2IyRkdiRmxVYWtKcVlsVlpNMVpyWkc1aFIwMTRUMGhvYW1SNk1Eaz0=` → … → `U2hhYXN0cmF7VGghc18xcw==` → `Shaastra{Th!s_1s`.
5. Joined with the handwritten fragment: `Shaastra{Th!s_1s` + `_the_fl@g}`.

### Dead ends / pivots
- Tried QR scanning the PNGs first (`qr_scan.py`) — no QR code. The base64 in the tracker metadata and the handwritten note were the real carriers.

### Result
```
Shaastra{Th!s_1s_the_fl@g}
```

### Ferdin varun B — my run
I parsed the ext4 partition by hand and extracted the files. The handwritten image gave the suffix, and the nested Base64 in `window.png`'s metadata decoded to the prefix `Shaastra{Th!s_1s`.

### Thilak C — my run
I re-ran the ext4 extraction and the multi-layer Base64 decode, converted the HEIC images to check the handwritten text, and merged the two halves.
