# ModDB file pages

Mirror the two packages most people need, once the mod page is approved
(Files → Add file). Every value below comes from `release.json` through the
build, so re-pin and rebuild before uploading a new release:

```bash
python promo/tools/pin_release.py
python promo/tools/build_copy.py
```

| Page | Upload | Category | Title | Summary | Description |
| --- | --- | --- | --- | --- | --- |
| Windows client | `release.packages.windows.file` | Full Version | `out/file-windows-title.txt` | `out/file-windows-summary.txt` | `out/file-windows.html` |
| Linux server | `release.packages.linux.file` | Server | `out/file-linux-title.txt` | `out/file-linux-summary.txt` | `out/file-linux.html` |

`press/out/release-facts.md` lists the current file names, sizes and
checksums in one table.

Both pages take `images/previews/fnql-release-preview-1280x960.jpg` as their
preview image. It carries the version number, so redraw it after re-pinning
with `python tools/compose_promo.py previews` (from `promo/`).

## Posted

| Release | Windows | Linux |
| --- | --- | --- |
| 0.1.0.166 (2026-12-05) | https://www.moddb.com/mods/fnql/downloads/fnql-010166-for-windows | https://www.moddb.com/mods/fnql/downloads/fnql-010166-dedicated-server-for-linux |

Files are moderated (about a day) before visitors can download them. Both
0.1.0.166 pages were public, with working downloads, on 2026-12-05. Record
each release's page URLs in `release.json` → `release.moddb` (`windows`,
`linux`): the news post links to them, and a re-pin resets them to TODO.

## Uploading

ModDB can fetch the package itself: click "upload a file from a URL" under
Upload file, paste the GitHub asset URL (`release.packages.*.url`) and press
"Upload from URL". It stores the exact bytes; after saving, compare the MD5
on the file page with `md5sum` of the checked download below. 0.1.0.166 went
up this way and both hashes matched.

1. Download the two archives from the GitHub release. Don't repack or rename
   them: the description quotes their SHA-256, and anyone checking a ModDB
   download against GitHub's `SHA256SUMS.txt` should get a match.
2. Check them before uploading:

   ```bash
   gh release download <tag> -R themuffinator/FnQL -p "*windows-msvc-x86.zip" -p "*linux-x86.tar.gz" -p SHA256SUMS.txt -D <empty folder>
   cd <empty folder> && sha256sum -c --ignore-missing SHA256SUMS.txt
   ```

3. Paste the description with the editor in source (HTML) mode, as for the
   page description.
4. Platforms: Windows for the client, Linux for the server.

## What each page says, and why

- **Windows:** install steps, what's new, the one-off `vm_gameProvider`
  migration note for people upgrading, what's in the zip (including the
  closed-source `fnql_steam.dll`), and a pointer to the MinGW build on
  GitHub. The MinGW build is not mirrored, because two Windows downloads on
  ModDB would only make people wonder which to pick.
- **Linux:** install steps with `+set sv_serverType 2`, and a "Know before
  you host" note: no Steam integration yet (not listed, no ticket checks,
  connect by address), no retail match stats from `qagamei386.so`, and
  Windows hosting for a Steam-listed server. Don't soften it. Operators who
  find out after they host are the ones who post about it (see `RELEASE.md`).

## Each new release

Add new file pages rather than replacing the files on the old ones, so older
links and checksums stay valid. Then post a news update (`NEWS.md`). Drop the
migration paragraph from `src/file-windows.src.html` once the launch release
is not the latest any more.
