# FLG-OS — Unified Hardware-Adaptive Ecosystem (`12-Repository Architecture`)

A modular, multi-platform 3D creation, gaming, and autonomous AI orchestration ecosystem engineered across **12 dedicated GitHub repositories**—scaling from **Samsung Galaxy Note 20 Ultra (`Adreno 650` / Termux)** up to **Windows/Linux Desktop (`RTX` / Tauri / Blender MCP)**.

| Layer | Repository | Primary Role & Tech Stack |
| :--- | :--- | :--- |
| **Root & Router** | [`FLG-OS`](https://github.com) | Master bootstrap, hardware-tier detector (`Mobile` / `DeX` / `Desktop`), and unified launcher |
| **Core Native 3D** | [`flg-os-mobile-3d-pipeline`](https://github.com) | C++17 Vulkan 1.2 GMEM tile-local renderer, `540 MB` UMA ring buffer, Belt 9 thermal throttle & glTF loader |
| **Android Runtime** | [`FLG-Reactor-Andriod`](https://github.com) | Android Java/Kotlin reactor, Termux bridges, Samsung DeX workspace & S Pen gesture hooks |
| **Desktop Shell** | [`FLG-Tauri-Desktop`](https://github.com) | Rust + Tauri v2 desktop shell and hardware-accelerated workstation runtime |
| **3D Studio & MCP** | [`FLG-Blender-MCP-Studio`](https://github.com) | Blender 5.0+ MCP add-on, AIR-to-CAD pipeline, procedural cloth/LOD & 3D scene director |
| **AI Watchdog** | [`FLG-AI-Watchdog`](https://github.com) | Autonomous web intel scout, silent 3D observer, UCB/MAP-Elites governors, Ollama guard & SQLite vault |
| **Core Schemas** | [`Repository-name-type-FL-core`](https://github.com) | `1000-apps` manifest registry, JSON IPC contracts, and shared system schemas |
| **Gaming Hub** | [`FLG-Playnite-Pack-`](https://github.com) | Playnite fullscreen/desktop themes, RetroArch, RomM, and Xbox Cloud integration |
| **Themes & Audio** | [`FLG-Themes`](https://github.com) | Custom HUD themes, wallpapers, icon packs, and Sound Forge audio profiles |
| **Docs & WebMCP** | [`docs`](https://github.com) | Mintlify `.mdx` documentation, `llms.txt`, `skill.md`, and WebMCP agent instructions |
| **Knowledge Base** | [`FLG-Knowledge-Base`](https://github.com) | Five Pillars & Nine Belts architecture specs, master checklists, and benchmark logs |
| **Profile Index** | [`ajsull617atown-cmd`](https://github.com) | Central GitHub profile overview and cross-repository ecosystem map |
