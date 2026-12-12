---
title: Factory Line Overview
description: How FLG OS builds 8 APKs on-device in Termux
---

# Factory Line Overview

## The Belt
FLG OS is a self-building OS. Your Note 20 Ultra IS the factory.

8 APKs on one belt:
1. Reactor Live
2. Thermal Command
3. Vault Launcher
4. AI Nexus Hub
5. Cover Forge
6. DeX Tiling Manager
7. Bench Lab
8. Obsidian Keyboard

## How It Moves
```
Termux:Boot -> Dextop Linux -> background-builds -> gradle-pipeline -> self-build-ide
```

Each APK builds while you use the phone. No laptop.

## Why Devs Would Kill For This
See also: `DEEPER-FACTORY-BELT-WHY-DEVS-WOULD-KILL.md` and `HOW-CODING-GIVES-FLG-OS-OWN-HARDWARE.md` (you already have those in docs/)

- No CI needed, phone is CI
- 65+ builds archived to `versions/archive/` like you just did
- Thermal-aware: belt pauses at 48C
