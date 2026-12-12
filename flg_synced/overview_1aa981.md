---
title: APK Line Overview
description: 8 APKs built on-device by FLG OS factory
---

# APK Line Overview

## The 8
FLG OS builds 8 APKs in Termux via `docs/factory/gradle-pipeline.md`:

1. Reactor Live
2. Thermal Command
3. Vault Launcher
4. AI Nexus Hub
5. Cover Forge
6. DeX Tiling Manager
7. Bench Lab
8. Obsidian Keyboard

## Factory Belt
Each APK = one gradle module, built in background via `docs/factory/background-builds.md`, throttled by `docs/core/thermal.md` at 42C.

All 8 APK outputs archived to `versions/archive/` - you have 65+ builds there.

## Red/Black Theme
All use Cerberus Forge `#DC2626` primary from `docs/core/cerberus-forge-theme.md`
