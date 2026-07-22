# Contributing to Backdrop

Thank you for your interest in contributing!

## Development setup

### Prerequisites
- [Rust](https://rustup.rs/) 1.77+
- [Node.js](https://nodejs.org/) 20+
- Tauri v2 system dependencies

```bash
# Linux
sudo apt install libwebkit2gtk-4.1-dev libgtk-3-dev libayatana-appindicator3-dev

# macOS — nothing extra needed
# Windows — nothing extra needed
```

### Run in development mode

```bash
git clone https://github.com/tusharnain4578/backdrop
cd backdrop
npm install
npm run tauri dev
```

### Build a release .deb

```bash
npm run tauri build -- --bundles deb
# output: src-tauri/target/release/bundle/deb/backdrop_*.deb
```

## Project structure

```
src/            React + TypeScript frontend
src-tauri/      Rust backend
  src/
    commands/   Tauri IPC commands (one file per domain)
    domain/     Pure data structs (no I/O)
    providers/  Image source implementations
    setters/    OS-specific wallpaper setters
    scheduler/  tokio rotation loop
    storage/    TOML config + SQLite history
```

## Making changes

- **New provider**: implement `Provider` trait in `src-tauri/src/providers/`, register in `registry.rs`, add `SourceKind` variant, wire the UI in `sources.view.tsx`.
- **New setter**: implement `WallpaperSetter` in the correct OS subdirectory, return it from `detect()` in `setters/mod.rs`.
- **New IPC command**: add to the right `commands/` file, declare in `lib.rs`, add a method to `BackdropApi` in `src/lib/api.ts`.

## Code style

- Rust: `cargo fmt` + `cargo clippy --all-targets -- -D warnings`
- TypeScript: strict mode, no `any`
- No console.log left in merged code

## Pull request checklist

- [ ] `cargo clippy` passes with no warnings
- [ ] `tsc --noEmit` passes
- [ ] Tested on at least one desktop environment
- [ ] PR description explains *why*, not just *what*
