# Licenze del runtime statico dell'AppImage (solo pacchetto Linux)

Runtime `type2-runtime` 20251108 (commit `dd6cebedcbddde9c82f89b011e8e1d40b6e43868`), fissato per SHA-256 nel workflow
`build-windows-linux.yml`. Testi letti il 2026-12-16 (sprint W3, `mdfiles/65-windows-linux.md` §3.11):

- `type2-runtime-LICENSE.txt`: `LICENSE` del repository al tag 20251108 (MIT, con l'elenco delle librerie collegate
  staticamente: musl, libfuse, squashfuse, zstd, zlib);
- `musl-COPYRIGHT.txt`: `https://git.musl-libc.org/cgit/musl/plain/COPYRIGHT` (musl di Alpine Linux 3.21.0);
- `libfuse-3.15.0-LGPL2.txt`: `LGPL2.txt` di libfuse al tag `fuse-3.15.0` (la versione di
  `scripts/common/install-dependencies.sh` del runtime, con la patch `patches/libfuse/mount.c.diff`);
- `squashfuse-0.5.2-LICENSE.txt`: `LICENSE` di squashfuse al tag `0.5.2`;
- `zstd-LICENSE.txt`: `LICENSE` di zstd al tag `v1.5.7`;
- zlib: `scripts/licenses/python/LICENSE.zlib.txt`.

Sorgenti per la LGPL di libfuse: `SOURCES.txt` del pacchetto (`app_bundle.PACKAGE_EXTRA_SOURCES`).
