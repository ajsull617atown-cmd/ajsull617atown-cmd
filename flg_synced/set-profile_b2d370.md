---
title: Set Thermal Profile
description: POST /thermal/set-profile
---

# POST /thermal/set-profile

Sets thermal profile - controls governor lock.q.

## Request
```json
POST /api/thermal/set-profile
{
  "profile": "performance" // performance | balanced | eco | forge
}
```

Profiles:
- performance: locks governor per `docs/core/governor-lock.md`, ignores 42C (risky)
- balanced: throttle at 42C
- eco: throttle at 38C, kills 4 models (your 12% battery mode)
- forge: red/black - max performance for APK builds

Used by Thermal Command APK.

## Forge Profile
Forge = all 8 gradle builds max threads, AI drops to phi only, per `docs/factory/background-builds.md`.
