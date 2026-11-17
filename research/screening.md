# Rough screening

Static screening of the 103 candidates in `candidates.md` against `../CRITERIA.md`, done 2026-11-16. Nothing was installed or run.
Method: `claude plugin validate` on every plugin folder (lists the events each mod handles and the API calls it makes, without running it), plus a grep of the sources and a manual read of the flagged hooks. Scripts in `scripts/`, raw output in `raw/`.
Not checked yet: whether it actually runs, contrast, reduced motion, visual quality (curation), and the full code review. Passing here only means nothing disqualifying was found.

## Pass (47)

| ★ | Repo | License | Plugins | Tags | Note |
|---|---|---|---|---|---|
| 13 | [ishuagrawal/claude-code-themes](https://github.com/ishuagrawal/claude-code-themes) | MIT | 1 |  |  |
| 4 | [stillgbx/synthwave-claude](https://github.com/stillgbx/synthwave-claude) | MIT | 1 |  |  |
| 3 | [nocashflow/claude-cyberpunk-themes](https://github.com/nocashflow/claude-cyberpunk-themes) | MIT | 1 |  | child_process/network only in scripts/test.mjs and audit.mjs (dev tooling) |
| 3 | [pursurer/claude-koi-backdrop](https://github.com/pursurer/claude-koi-backdrop) | MIT | 1 |  |  |
| 1 | [erwancodes/claude-code-indie-hacker-theme](https://github.com/erwancodes/claude-code-indie-hacker-theme) | MIT | 1 |  |  |
| 1 | [JStanoeva/brie-mine](https://github.com/JStanoeva/brie-mine) | MIT | 1 |  |  |
| 1 | [maksimTrs/pixel-sweep-look](https://github.com/maksimTrs/pixel-sweep-look) | MIT | 1 |  |  |
| 1 | [priyathamkat/claudemaxxing-backdrop](https://github.com/priyathamkat/claudemaxxing-backdrop) | MIT | 1 |  |  |
| 0 | [A-z-i-z-z/end-portal-claude-theme](https://github.com/A-z-i-z-z/end-portal-claude-theme) | MIT | 1 | fan-made (Minecraft) |  |
| 0 | [AbdullahElTiby/claude-galaxy-theme](https://github.com/AbdullahElTiby/claude-galaxy-theme) | MIT | 1 |  |  |
| 0 | [AddDamm86/quiet-sky](https://github.com/AddDamm86/quiet-sky) | MIT | 1 | reactive | prompt.submit only re-syncs the chosen theme; does not read the prompt |
| 0 | [afsozer/pamukkale-tema](https://github.com/afsozer/pamukkale-tema) | MIT | 1 |  |  |
| 0 | [afsozer/zifiri-tema](https://github.com/afsozer/zifiri-tema) | MIT | 1 |  |  |
| 0 | [alihaluk/project-scener](https://github.com/alihaluk/project-scener) | MIT | 1 | reactive | reads a per-project scene file from the project folder (opt-in config) |
| 0 | [anaCS-26/claude-themes](https://github.com/anaCS-26/claude-themes) | Apache-2.0 | 1 |  |  |
| 0 | [April423-zhu/claude-custom-themes](https://github.com/April423-zhu/claude-custom-themes) | MIT | 4 |  |  |
| 0 | [AyushChaurasia18/astroduck](https://github.com/AyushChaurasia18/astroduck) | MIT | 1 |  |  |
| 0 | [breyr/claude-deep-sea-theme](https://github.com/breyr/claude-deep-sea-theme) | MIT | 1 |  |  |
| 0 | [briannaworkman/looks](https://github.com/briannaworkman/looks) | MIT | 96 |  | child_process only in scripts/ (dev tooling); 95 looks are color + gradient only |
| 0 | [choyongjoon/claude-penumbra-light](https://github.com/choyongjoon/claude-penumbra-light) | MIT | 1 |  |  |
| 0 | [danieljan-design/dungeon-crypt](https://github.com/danieljan-design/dungeon-crypt) | MIT | 1 |  |  |
| 0 | [davidYichengWei/claude-maldives-theme](https://github.com/davidYichengWei/claude-maldives-theme) | MIT | 1 | reactive | $.agent.list to draw subagents as boats; reads no content |
| 0 | [Errr0rr404/hive-night](https://github.com/Errr0rr404/hive-night) | MIT | 1 |  |  |
| 0 | [FernandoMagnoMoreira/claude-code-astronomy-themes](https://github.com/FernandoMagnoMoreira/claude-code-astronomy-themes) | MIT | 1 |  |  |
| 0 | [FernandoMagnoMoreira/claude-code-cyberpunk-hud](https://github.com/FernandoMagnoMoreira/claude-code-cyberpunk-hud) | MIT | 2 |  |  |
| 0 | [FlorentGru/neon-city](https://github.com/FlorentGru/neon-city) | MIT | 1 |  |  |
| 0 | [hamymarnie/marnie-themes](https://github.com/hamymarnie/marnie-themes) | MIT | 1 |  |  |
| 0 | [Haworthiasa/horizon-claude](https://github.com/Haworthiasa/horizon-claude) | MIT | 1 |  |  |
| 0 | [IsTincho/neon-coast](https://github.com/IsTincho/neon-coast) | MIT | 1 |  |  |
| 0 | [joselito404/cielo-estrellado](https://github.com/joselito404/cielo-estrellado) | MIT | 1 |  |  |
| 0 | [kimjione1206/black-hole-theme](https://github.com/kimjione1206/black-hole-theme) | MIT | 1 |  |  |
| 0 | [kurpsaki/stardust-tank](https://github.com/kurpsaki/stardust-tank) | MIT | 1 | reactive | child_process only in tools/fish-video.mjs (dev tooling) |
| 0 | [leifshen/claude-desktop-backdrops](https://github.com/leifshen/claude-desktop-backdrops) | MIT | 1 |  | $.fs.read reads only its own plugin folder ($.plugin.root/private) |
| 0 | [libaoming/night-sky](https://github.com/libaoming/night-sky) | MIT | 1 |  |  |
| 0 | [lincleejun/ashen-ruins](https://github.com/lincleejun/ashen-ruins) | MIT | 1 | reactive | $.session.usage (context fill) drives the scene; reads no content |
| 0 | [mrandika/erid-dome-claude-theme](https://github.com/mrandika/erid-dome-claude-theme) | MIT | 1 | reactive fan-made (Project Hail Mary) | $.session.usage drives the scene; fan-made (Project Hail Mary) |
| 0 | [nabielyr/orange-kois](https://github.com/nabielyr/orange-kois) | MIT | 1 |  |  |
| 0 | [omerFarukKazar/cozy-fireside](https://github.com/omerFarukKazar/cozy-fireside) | MIT | 1 |  |  |
| 0 | [richyuen/sunny-day-mascot](https://github.com/richyuen/sunny-day-mascot) | MIT | 1 |  |  |
| 0 | [SamDScaread/claude-pink-white](https://github.com/SamDScaread/claude-pink-white) | MIT | 1 |  |  |
| 0 | [snerror/lich-king-theme](https://github.com/snerror/lich-king-theme) | MIT | 1 | fan-made (World of Warcraft) |  |
| 0 | [sobrien032/code-and-cosmos](https://github.com/sobrien032/code-and-cosmos) | MIT | 1 |  |  |
| 0 | [SpaceMolt/claude-code-theme](https://github.com/SpaceMolt/claude-code-theme) | MIT | 1 |  |  |
| 0 | [Tamara1001/claude-neon-rain](https://github.com/Tamara1001/claude-neon-rain) | MIT | 1 |  |  |
| 0 | [timothyouu/claude-code-themes](https://github.com/timothyouu/claude-code-themes) | Apache-2.0 | 2 | reactive | $.session.usage drives the scene |
| 0 | [Zer0codestuff/cosmic-ascii](https://github.com/Zer0codestuff/cosmic-ascii) | MIT | 1 |  |  |
| 0 | [zxmio/ClaudeTheme-Night-Meadow](https://github.com/zxmio/ClaudeTheme-Night-Meadow) | MIT | 1 |  |  |

## Would pass, but no license (32)

| ★ | Repo | License | Plugins | Tags | Note |
|---|---|---|---|---|---|
| 3 | [DorDeorz/claude-neon-city-theme](https://github.com/DorDeorz/claude-neon-city-theme) | NOASSERTION | 1 |  |  |
| 1 | [Javiervalenciam/cyberpunk-neon](https://github.com/Javiervalenciam/cyberpunk-neon) | - | 1 |  |  |
| 1 | [UNKNOWNREM/chibi-theme-for-claude-code](https://github.com/UNKNOWNREM/chibi-theme-for-claude-code) | NOASSERTION | 1 | reactive fan-made (character art by ZipZipPipe) | hooks read only event kinds and whether a tool failed; fan-made |
| 1 | [we1jia/blue-whale-theme](https://github.com/we1jia/blue-whale-theme) | NOASSERTION | 1 |  |  |
| 0 | [00015972/claude-aurora](https://github.com/00015972/claude-aurora) | - | 1 |  |  |
| 0 | [aary1n/cc-blackhole](https://github.com/aary1n/cc-blackhole) | - | 1 |  |  |
| 0 | [Aniond/duskhallow-theme](https://github.com/Aniond/duskhallow-theme) | - | 1 |  |  |
| 0 | [arasarkan/claude-xp-hills](https://github.com/arasarkan/claude-xp-hills) | - | 1 | reactive | prompt.submit only re-applies the theme |
| 0 | [arjkul/vice-sunset](https://github.com/arjkul/vice-sunset) | - | 1 | fan-made (GTA VI) |  |
| 0 | [CRAN3O/craneo-3d-v4-theme](https://github.com/CRAN3O/craneo-3d-v4-theme) | - | 1 |  |  |
| 0 | [davidwin44/sacred-theme](https://github.com/davidwin44/sacred-theme) | - | 1 |  |  |
| 0 | [ded-furby/starry-night](https://github.com/ded-furby/starry-night) | - | 1 |  |  |
| 0 | [evillibrary/claude-scenes](https://github.com/evillibrary/claude-scenes) | - | 1 |  |  |
| 0 | [furkanertrk/canli-tema](https://github.com/furkanertrk/canli-tema) | - | 1 |  |  |
| 0 | [haozhanghz/tool-flow](https://github.com/haozhanghz/tool-flow) | NOASSERTION | 1 | reactive | tool.call reads only the tool name and id; README installs by git clone into ~/.claude/skills, no marketplace line |
| 0 | [is-sam/ultra-dark](https://github.com/is-sam/ultra-dark) | - | 1 |  |  |
| 0 | [isometricfi/claude-theme](https://github.com/isometricfi/claude-theme) | - | 1 |  |  |
| 0 | [jonrusso/claude-ascii-wallpapers](https://github.com/jonrusso/claude-ascii-wallpapers) | - | 1 |  |  |
| 0 | [kamalrazzak/mhi-theme](https://github.com/kamalrazzak/mhi-theme) | - | 1 |  |  |
| 0 | [lillycham/kourindou](https://github.com/lillycham/kourindou) | - | 2 |  |  |
| 0 | [LoganMHawkins/space-coast](https://github.com/LoganMHawkins/space-coast) | - | 1 |  |  |
| 0 | [lorenzoferrante/claude-cozy-themes](https://github.com/lorenzoferrante/claude-cozy-themes) | - | 7 |  |  |
| 0 | [mahweep/claude-chat-themes](https://github.com/mahweep/claude-chat-themes) | - | 1 |  |  |
| 0 | [MohamedBechirMejri/claude-scene-themes](https://github.com/MohamedBechirMejri/claude-scene-themes) | - | 1 |  |  |
| 0 | [ohananaouchi-mi/ohana-iro](https://github.com/ohananaouchi-mi/ohana-iro) | - | 1 |  |  |
| 0 | [Ryukamy/ascii-sharks-theme](https://github.com/Ryukamy/ascii-sharks-theme) | NOASSERTION | 1 | reactive | turn.start only |
| 0 | [stillgbx/miami26-claude](https://github.com/stillgbx/miami26-claude) | NOASSERTION | 1 |  |  |
| 0 | [stillgbx/voxel-drift-claude](https://github.com/stillgbx/voxel-drift-claude) | NOASSERTION | 1 | reactive | turn.start/turn.complete only |
| 0 | [tfitton/steel-city](https://github.com/tfitton/steel-city) | - | 1 |  |  |
| 0 | [thehydracipher/glyph-sea](https://github.com/thehydracipher/glyph-sea) | - | 1 |  |  |
| 0 | [Tushar-bioinfo/quiet-nebula](https://github.com/Tushar-bioinfo/quiet-nebula) | - | 1 |  |  |
| 0 | [Umbre-99/neon-koi-theme](https://github.com/Umbre-99/neon-koi-theme) | - | 1 |  |  |

## Excluded (24)

| Repo | Why |
|---|---|
| [hamzafer/claude-code-mods](https://github.com/hamzafer/claude-code-mods) | EXTRA-UI:Pane, Spinner, $.ui.ask, $.ui.blit, $.ui.close, $.ui.open, $.ui.panes; RISKY:$.fs.write, $.http.fetch, $.model.complete, $.process.run, $.process.spawn, $.session.messages, $.session.turns, $.settings.read |
| [0toshigami/claude-desktop-themes](https://github.com/0toshigami/claude-desktop-themes) | NO-THEME-API; RISKY:$.fs.write, $.process.run; SRC:injects-extension |
| [matcra587/claude-themes](https://github.com/matcra587/claude-themes) | NO-THEME-API |
| [cvdvs/claude-themes](https://github.com/cvdvs/claude-themes) | EXTRA-UI:AssistantMessage; RISKY:$.session.messages, $.session.turns |
| [xKrisSx/claude-aurora](https://github.com/xKrisSx/claude-aurora) | EXTRA-UI:$.ui.blit |
| [amandamartin-dev/claude-mods](https://github.com/amandamartin-dev/claude-mods) | RISKY:$.fs.write |
| [ArtemKudriaC/kindling](https://github.com/ArtemKudriaC/kindling) | reads Claude's reply text to spot "merged" (same as official theme-examples fireworks) |
| [btahir/tessera](https://github.com/btahir/tessera) | plays sound by default ($.audio.play: chime after long turns, optional music bed) |
| [CattywampusStudio/claude-visuals](https://github.com/CattywampusStudio/claude-visuals) | EXTRA-UI:AssistantMessage, Pane, $.ui.open |
| [chinosk6/Claude-Desktop-Bad-Apple](https://github.com/chinosk6/Claude-Desktop-Bad-Apple) | RISKY:$.process.run, $.process.spawn |
| [Cozyuwu/mademoiselle-claude](https://github.com/Cozyuwu/mademoiselle-claude) | EXTRA-UI:AssistantMessage, Spinner, UserMessage |
| [enuzzo/claude-looks](https://github.com/enuzzo/claude-looks) | EXTRA-UI:CommandOutput |
| [faiqhilman13/aurora-dawn](https://github.com/faiqhilman13/aurora-dawn) | RISKY:$.fs.write |
| [hsu3046/aib-claude-themes](https://github.com/hsu3046/aib-claude-themes) | reads the Bash command of tool calls to spot a merge; GPL-3.0 |
| [innerpulsenet/claude-innerpulse-theme](https://github.com/innerpulsenet/claude-innerpulse-theme) | EXTRA-UI:ToolUse; RISKY:$.process.run |
| [joshua-mike/anduril-hud](https://github.com/joshua-mike/anduril-hud) | RISKY:$.fs.write, $.http.fetch |
| [khoyga007/ClaudeSkin](https://github.com/khoyga007/ClaudeSkin) | NOT-A-PLUGIN |
| [lennystepn-hue/atmos](https://github.com/lennystepn-hue/atmos) | EXTRA-UI:Spinner |
| [Mike-AIConsultant/ai-automation-society-plus-theme](https://github.com/Mike-AIConsultant/ai-automation-society-plus-theme) | reads TodoWrite / update_plan inputs (the task list) to fire confetti |
| [oliside317-web/washi-theme](https://github.com/oliside317-web/washi-theme) | EXTRA-UI:AssistantMessage, Pane, ToolUse, UserMessage, $.ui.open |
| [Sanexxxx777/claude-mayak-theme](https://github.com/Sanexxxx777/claude-mayak-theme) | RISKY:$.process.run |
| [tanuu5/clawd-workroom](https://github.com/tanuu5/clawd-workroom) | RISKY:$.process.run |
| [winchxyz/backdropkit](https://github.com/winchxyz/backdropkit) | NOT-A-PLUGIN |
| [XdreaMs404/claude-code-empyree](https://github.com/XdreaMs404/claude-code-empyree) | EXTRA-UI:AssistantMessage, Pane, PromptHint, Spinner, UserMessage, $.ui.open |
