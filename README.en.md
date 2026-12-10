# Colosseum

[Türkçe](README.md) | **English**

![Colosseum: two candidates debate in a pixel-art arena while the consuls watch](docs/kapak.png)

Colosseum is a local tool that pits candidate solutions written by AI models against each other in a single-elimination debate tournament, has judge models vote, and leaves the final call to you.

## Quick start

Python 3.10+ is enough; there is nothing to install. Download the repository (`git clone https://github.com/fortifiednpc-a11y/colosseum` or ZIP), open the folder and run:

```bash
python colosseum.py --sahte    # 1) see the interface with trial data, no model needed
ollama pull qwen3:1.7b         # 2) pull a local model (if Ollama is installed; or use an API key)
python colosseum.py            # 3) a real tournament: the setup screen opens in the browser
```

![Setup: write the task, pick models, pick a scene, open the Colosseum](docs/giris.gif)

Setup has four steps (Task, Models, Roles, Look). Press "Open the Colosseum": the ceremony starts and the tournament plays live in the browser. (The screenshots show the Turkish interface; set the interface language to English in the first step.)

## What it can do

**What it is for.** Any job whose output is text and where you need to pick the best of many options: choosing a system prompt or persona text for a product, comparing short code solutions (a function, a query, a regular expression), naming a product, café or project, drafting a slogan or a short text, strategy proposals for a problem. Between 2 and 128 candidates; it is built for "generate 100 ideas, keep one". Code solutions are judged as text only and never executed.

**Tournament format.** Each candidate (gladiator) first gets its own solution and approach from a model; its name comes from the model, from a local generator, or from you. Candidates meet in pairs in a single-elimination bracket; if the number is not a power of two, some get a bye in the first round. The draw uses a seed stored in the state file. There are no points and no Elo.

**Debating duels.** The two paired candidates speak in turn (2-12 turns, configurable): each turn defends its own solution or criticises the opponent's. On stage the speaker attacks with its weapon and the opponent blocks with its shield; the move depends on the weapon (sword, spear, trident, axe, staff, mace).

![Duel: two gladiators talk, the consuls give views and votes, the loser walks aside](docs/dovus.gif)

**A council of consuls, blind voting.** There are 1, 3 or 5 judges (consuls). In the default "independent" mode each consul writes a view without seeing the others (sealed); then the seals are opened and everyone votes seeing all views. In "in turn" mode each consul sees the earlier views. Candidates are presented as A and B, and which one is A is shuffled per match (against order bias). The majority wins; on a tie the head consul decides. If all consuls use the same model, the screen warns that this is "in practice a single judge".

**The emperor's final word.** When the final is over, the champion is preselected, but the decision is yours: pick any candidate's solution and save it as Markdown under `cikti/`, or copy it to the clipboard.

![Final word: the champion's solution with save and copy buttons](docs/son_soz.png)

**A mixed model pool.** Local Ollama models (installed models are listed automatically) and cloud models can be used in the same tournament. There are 14 presets (OpenAI, OpenRouter, Groq, Google AI Studio/Gemini, Anthropic, Cerebras, DeepInfra, DeepSeek, Fireworks AI, Hugging Face, Mistral, Moonshot, Together AI, xAI), and any OpenAI-compatible address can be added as "Custom address". Model lists are fetched server side; every model carries a label and a filter: "Free (local)", "Free", "Free tier (limited)" (estimated), "Paid" (with the price per 1M tokens on OpenRouter) or "Unknown". Gladiators can get several models (dealt out in turn); temperature, max tokens and thinking level are set per model.

![Provider cards: get-a-key and pricing links, free-tier filter](docs/saglayicilar.png)

**Resume where it stopped.** Every step is written to disk. If the browser closes or a model fails, the tournament stays consistent: while the server is running, reopening the page continues where it stopped; after a server restart, "Resume unfinished tournament" on the setup screen (or `--surdur`) carries on with the same draw. A failed step is requested again with "Retry".

**Look.** Four ready scenes (Colosseum, Ice, Night neon, Forest) and a "Custom" scene; in the scene editor every item can be dragged, added, deleted and recoloured. Gladiators' weapons, bodies and colours, the consuls' robes and accessories, and the emperor's name, title and crown can be set. Role names (Gladiator, Consul, Emperor) can be changed and are used in the model prompts too. Themes can be exported and imported. The interface follows the light/dark preference and can be switched by hand. Animation speed x1, x3 or "Skip".

| Scene editor | Light theme |
|---|---|
| ![Scene editor: drag items, palette, colour](docs/duzenleyici.png) | ![Light theme with the Ice scene preview](docs/acik_tema.png) |

**Language.** Interface, model prompts and command-line help in Turkish or English.

**Trial mode.** With `--sahte` every role uses a deterministic fake backend: no model calls, no network requests, and your real settings and unfinished tournament are not touched.

**Security model.** The server listens only on `127.0.0.1`; Host, Origin and a per-session token are checked. A key pasted on screen is kept only in memory and never written to any file or response. Key→address pairs from a settings file are not used without approval. Details, and what it does not protect against: [Security](#security).

**Zero dependencies.** Only the Python standard library and a single HTML file; no external CDN, fonts or packages.

## How it works (short)

```mermaid
flowchart LR
    G[Task + criterion] --> A[Each candidate writes a solution]
    A --> E[Single-elimination pairing]
    E --> M[Debate: turns in order]
    M --> Z[Consuls write sealed views]
    Z --> O[Seals opened, A/B vote]
    O -->|winner moves up| E
    O -->|final over| I[Emperor: final word, save]
```

![Ceremony: the emperor and the consuls take their seats by name, the gladiators enter](docs/toren.gif)

The detailed flow is in [How it works in detail](#how-it-works-in-detail) below.

## Example scenarios

**1. Picking a system prompt for a product (local, free).** `python colosseum.py` → Task: "Write a short, warm and clear system prompt for a language-learning app." Criterion: "Clarity, tone, brevity." In Models, pick two or three small models from Ollama; in Roles, give the gladiators one model and the three consuls different models; 8 candidates, 4 turns. The screen first shows the eight candidates' names and approaches, then seven duels play; the narration panel shows every turn, every view and votes like "Consul Cato → candidate". After the final you save the champion's prompt in the "final word" panel.

**2. Comparing a short code solution.** Task: "Write a Python function that removes duplicates from a list while keeping the order." Criterion: "Correctness, readability, complexity." The consuls do not run the code; they judge it as text, and the views may give concrete reasons such as O(n²), memory or readability. Test the winning code yourself.

**3. Local candidates, cloud judges.** Gladiators come from a local Ollama model (free, many calls), consuls from a cloud provider with a free tier (e.g. Groq or Gemini). "+ Add backend" → "API key" → provider card → paste the key (this session only) or type the name of an environment variable. With an environment-variable key, the first use asks "this key will be sent to this address". If you pick a paid model, the approximate number of calls the tournament will make is shown.

## FAQ

**How many model calls does it make?** With n candidates, s turns and k consuls, about `n + (n − 1) × (s + 2k)`. 8 candidates, 4 turns, 3 consuls: 78 calls.

**Does it need the internet?** Only if you use a cloud provider. With Ollama it runs fully locally; `--sahte` uses no network at all.

**Where is my key stored?** A key pasted on screen is not written anywhere and is forgotten when Colosseum exits. For a persistent key use an environment variable; the settings file then holds only the variable's name.

**Are solutions executed?** No. Even for coding tasks they are judged as text only.

**Is the result reliable?** It is decision support. Judges from the same model mostly vote unanimously, and a persuasive solution text can sway a judge. See [Known limits](#known-limits-and-observations).

**What if I close the browser?** The tournament waits at that step. If the server is still running, reopening the page continues where it stopped. If you stopped the server too, the setup screen offers "Resume unfinished tournament" after a restart (or use `--surdur`).

## Built with AI

Most of this project's code, tests and documentation were written with an AI coding assistant (Claude Code / Anthropic Claude), under the direction, decisions and review of the project owner. The design idea, the rules and the product decisions are the owner's.

The AI output may not have been reviewed line by line by a human; if you find a bug, please report it. All of the checks below were done by the AI assistant: automated tests (`testler/`, no network; the tournament state machine, settings/theme validation, key storage and leak rules, request checks, the HTTP client against a fake server), trying the interface in the browser in trial mode (via browser automation), a real tournament with small local models (Ollama), and a code reading of the server endpoints and of how the page writes to the DOM. Tests run on GitHub Actions on Windows, Linux (Ubuntu) and macOS, with Python 3.10 and the latest stable release, and pass. An end-to-end tournament with a real cloud provider has not been verified. No independent security audit has been done. Not covered by tests: the interface code (only text checks), end-to-end runs against real cloud providers. For known weaknesses see [Known limits](#known-limits-and-observations).

## How it works in detail

| Setup | Ceremony |
|---|---|
| ![Setup: model pool and picked models](docs/kurulum.png) | ![Ceremony: gladiators enter the arena](docs/toren.png) |
| **Duel** | **Champion** |
| ![A duel: the speaking gladiator attacks, the opponent blocks](docs/arena.png) | ![Champion in the middle, eliminated candidates on the left](docs/sampiyon.png) |

![Crowded tournament: 30 candidates, eliminated and waiting ones on the sides ("+N")](docs/kalabalik.png)

A tournament has three kinds of roles. The default names follow a Latin/Roman theme, and all of them can be changed on the setup screen or in the settings file:

- **Emperor (Marcus):** owns the tournament. When the final is over, picks the winning solution; the chosen solution can be saved under `cikti/`.
- **Consuls (Cato, Cicero, Brutus, ...):** the judges. They vote after every duel. There can be 1, 3 or 5 consuls; their order in the list is the seating and speaking order.
- **Gladiators:** the candidates. Between 2 and 128.

### A duel, step by step

1. Two gladiators are paired. The one listed first in the pairing speaks first.
2. They take `soz_sayisi` turns in order (a, b, a, b, ...). Each turn defends its own solution or criticises the other one.
3. Each consul writes a short view. In the default `kurul: bagimsiz` (independent) mode the views are sealed: each consul sees only the task, the criterion, the two solutions and the debate, not the other consuls' views. In `sirali` (in turn) mode each consul sees the earlier views. On stage the consuls speak one by one in both modes.
4. All views are opened and each consul votes in turn, seeing all views. Candidates are presented as A and B; which candidate is A is shuffled per match.
5. The majority wins. On a tie, the consul who cast the first valid vote in seating order (the head consul) decides. With no valid vote at all, the candidate listed first in the pairing wins.

### Single elimination, and "nobody dies"

The tournament is single elimination; there are no points or Elo. A losing candidate does not vanish: it gets up and walks to the "eliminated" area on the left. Winners wait on the right for their next match. The first-round draw uses the `tohum` (seed) value in `durum.json`; a tournament resumed from the same state file uses the same draw.

### Locked steps

The page asks for one step at a time. The server computes that step (at most one model call), writes it to `durum.json`, and changes its in-memory state only if the write succeeded. A new step is not requested until the animation is done. So there are no batched model calls in the background; if the browser tab is closed, the tournament stops at that point. An interrupted step is lost, but the state stays consistent and "Resume unfinished tournament" carries on.

## Setup and running

Requires Python 3.10 or newer. Standard library only; no `pip install`. A modern browser is needed.

```bash
python colosseum.py
```

The browser opens `http://127.0.0.1:8642/` with the setup screen. Setup has four steps: Task, Models, Roles, Look. When you press "Open the Colosseum", the settings are written to `colosseum.json` and the tournament starts.

To try the interface without any model first:

```bash
python colosseum.py --sahte
```

In this mode (trial mode) every role uses a fake (deterministic) backend; no model calls and no network requests are made. A made-up trial model list is shown and a "Trial mode" badge appears in the header. The fake backend is not offered on the setup screen; it is used only with this flag (and in tests). Trial mode does not write `colosseum.json` and keeps its tournament in a separate file (`durum.sahte.json`), so your real settings and unfinished tournament are not touched.

### Local use with Ollama

Install Ollama and pull a model (for example `ollama pull qwen3:8b`). In the "Models" step choose "+ Add backend", then "Local (Ollama)". Colosseum fetches the list of installed models itself (default address `http://127.0.0.1:11434`, can be changed); you click models in the list instead of typing names. If Ollama is not running you get a clear error and a "Try again" button.

Ollama models picked from the list come with thinking `off (fast)` (`dusunme: none`), which is much faster for thinking models. Thinking can be turned on per model in the selected row; see "Known limits" below. For API models the default is `model default` (the field is not sent).

### Use with an OpenAI-compatible endpoint

Choose "+ Add backend", then "API key". Pick one of the presets, or "Custom address" for your own OpenAI-compatible address. Presets (addresses checked against the official documentation on 2026-12-10; all of them list their models automatically, and every API connection also lets you add a model by hand):

| Provider | base_url |
|---|---|
| OpenAI | `https://api.openai.com/v1` |
| OpenRouter | `https://openrouter.ai/api/v1` |
| Groq | `https://api.groq.com/openai/v1` |
| Google AI Studio (Gemini) | `https://generativelanguage.googleapis.com/v1beta/openai` |
| Anthropic (Claude) | `https://api.anthropic.com/v1` |
| Cerebras | `https://api.cerebras.ai/v1` |
| DeepInfra | `https://api.deepinfra.com/v1/openai` |
| DeepSeek | `https://api.deepseek.com` |
| Fireworks AI | `https://api.fireworks.ai/inference/v1` |
| Hugging Face (Inference Providers) | `https://router.huggingface.co/v1` |
| Mistral | `https://api.mistral.ai/v1` |
| Moonshot (Kimi) | `https://api.moonshot.ai/v1` |
| Together AI | `https://api.together.ai/v1` |
| xAI (Grok) | `https://api.x.ai/v1` |

The provider list can be searched and filtered to "only providers with a free tier"; the common ones (OpenAI, OpenRouter, Groq, Gemini, Anthropic) come first and "Custom address" last. Anthropic's OpenAI-compatible endpoint rejects a temperature below 1 for newer Claude models; set the temperature to 1 for those.

Each preset card shows a short (estimated) free-tier note, a "Get a key" link and a "Pricing / limits" link (both open in a new tab). Whether a free tier exists, and its limits, depend on the provider and your account.

#### Providers with a free tier

| Provider | Key page | Note |
|---|---|---|
| Groq | https://console.groq.com/keys | Free plan with low limits; your account's limits page shows which models are included. |
| Google AI Studio (Gemini) | https://aistudio.google.com/apikey | Many Gemini models are on the free tier; some (e.g. pro-preview, image models) are paid only. |
| OpenRouter | https://openrouter.ai/keys | Some models are free (`:free` or price 0); Colosseum reads this exactly from the model list. |

Cerebras has no permanent free tier (trial credit only); Mistral's free tier could not be confirmed in the official docs. The address the key will be sent to is shown right below the key field. There are two ways to provide a key:

- **Paste it here (this session only):** the key is kept only in the Colosseum server's memory. It is never written to `colosseum.json`, `durum.json`, backups, logs, error messages or any server response (the screen only shows "key present", never any of its characters). It is forgotten when Colosseum exits.
- **Environment variable name (persistent):** the key lives in an environment variable on your computer, and the settings file holds only the variable's name (`api_key_env`):

```bash
export OPENAI_API_KEY="..."        # Linux / macOS
$env:OPENAI_API_KEY = "..."        # Windows PowerShell
```

"Fetch models" lists the models that key can use, fetched server side from the OpenAI-compatible `/models` endpoint. Keyed endpoints connect to remote addresses only over `https://`. A key from an environment variable asks for confirmation on first use (see the security section below).

For a sample settings file, copy `colosseum.ornek.json` to `colosseum.json` and edit it. Settings files from older versions (`arena.json`, or an older `colosseum.json` layout) are migrated automatically on start; the old file is not deleted.

### Command-line flags

| Flag | Meaning |
|---|---|
| `--gorev "..."` | Task, from the command line |
| `--gladyator N` | Number of candidates |
| `--port P` | Local server port (default 8642) |
| `--ayar file.json` | Settings file (default `colosseum.json`) |
| `--sahte` | Every role uses the fake backend (trial mode) |
| `--surdur` | Go straight back to the unfinished tournament (from `durum.json`) |
| `--tarayicisiz` | Do not open the browser; key approval is asked in the terminal |
| `--onayla` | Approve the key→address pairs in the settings/state file for this session |
| `--version` | Print the version |

`--help` summarises the same (in the interface language).

## Customisation

### Settings on the setup screen

- **Task:** the task to compete on (1-20000 characters).
- **Criterion:** what the judges should judge by (optional; the candidates see it too).
- **Numbers:** number of candidates, number of debate turns, and the model timeout (`zaman_asimi`, 10-3600 seconds per model call).
- **Model pool:** each backend you add on the left (local Ollama or an API) is a tab; on the right is the table of models it can use (with a search box for long lists). Click the models you want: a picked row turns green with a check mark. Picked models form the pool and are saved to `colosseum.json` (without the key).
- **Price label:** the model table has a "Price" column and an "All / Free / Paid" filter. Ollama models are "Free (local)"; OpenRouter models are labelled exactly from the list's own price fields (paid ones with the prompt/completion price per 1M tokens). For presets that do not report prices, the label comes from a hand-kept table based on the provider's published plan and is marked "estimated"; it depends on your account's plan. Custom addresses show "Unknown". When a paid model is picked, the approximate number of calls the tournament will make is shown (nothing is blocked).
- **Picked models:** in the Models and Roles steps, the models picked from all connections are listed together on the right, under the preview (connection, price label, "Remove" button).
- **Roles:** gladiators and consuls pick a model, not a backend; the lists show only models in the pool, and the backend follows from the model. If several models are picked for gladiators, they are dealt out to the candidates in turn. If all consuls use the same model, a warning says that this is in practice a single judge (nothing is blocked).
- **Thinking, temperature, max tokens:** per model in the pool, in the selected row. Thinking options are `model default`, `off (fast)`, `low`, `medium`, `high`, sent as the OpenAI-compatible `reasoning_effort`.
- **Views (`kurul`):** `bagimsiz` (default; sealed, all opened before the vote) or `sirali` (each consul sees the earlier views). An older `durum.json` without this field resumes with the old behaviour (`sirali`).

The settings file has a few more: `dil` (tr/en), `hiz` (0 skip, 1, 3), `ad_kaynagi` (`model`, `uret`, `elle`: names from the model, from a local generator, or by hand) and `gladyator_adlari`. With `ad_kaynagi: elle`, missing names are filled in by the local generator.

Each model in the pool has its own `max_tokens` (16-200000, default 4096) and `sicaklik` (temperature, 0-2). In the settings file, connections are in `baglantilar` and picked models in `arka_uclar`.

### Scenes and look

The theme is stored as the `tema` object in the settings file and shown live in the "Preview" area of the setup screen. The stage is a 320×180 pixel-art canvas; during the debate the speaking gladiator attacks with its weapon and the opponent blocks with its shield (simplified with reduced motion).

- `sahne` (scene): `koloseum`, `buz` (ice), `neon`, `orman` (forest), `ozel` (custom). Picking a ready scene applies its colours and layout; "Custom" keeps your colours.
- `seyirci` (crowd): `yok`, `az`, `cok` (none, few, many)
- `renk`: `zemin`, `tribun`, `duvar`, `sancak`, `altin` (`#rrggbb`)
- `imparator`: `ad`, `unvan`, `pelerin`, `tac_rengi`, `tac` (`tac`, `defne`, `migfer`, `yok`), `loca`
- `konsuller[]`: per consul, `cuppe` (robe) colour and `aksesuar` (`defne`, `baslik`, `yok`)
- `gladyatorler[]`: per gladiator, `zirh`, `tuy`, `ten`, `kalkan`, `silah` (`kilic`, `mizrak`, `yaba`, `balta`, `asa`, `topuz`), `govde` (`ince`, `iri`, `kisa`). Empty fields are derived from the name.

### Scene editor

In the "Custom" scene, "Edit scene" enlarges the preview into a full-width editor. Every item on stage (emperor and judges' boxes, banners, crowd blocks, gate, decorations, gladiator start points, waiting areas) can be dragged, or selected and moved with the arrow keys. Items from the other scenes (column, torch, icicle, neon sign, tree and more) can be added from the palette; items can be deleted, brought forward or sent back, and recoloured; there are "Undo" and "Reset". Position items (boxes, gate, start and waiting points) cannot be deleted, only moved. If an item covers the fighting area a warning appears, but it is not blocked.

The result is stored in the theme as `duzen` (`{"ogeler": [{"tur", "x", "y", "renk"}]}`) and travels with theme export/import. An imported layout is validated on the server: only known item types, integer positions inside the canvas, at most 80 items and `#rrggbb` colours are accepted.

### Light and dark

The interface (everything except the stage) follows the system light/dark preference; the "Dark theme" button in the top right switches it by hand and the choice is remembered in the browser. The stage uses its own theme colours and is not affected by this preference.

### Role names

`tema.roller` (`gladyator`, `gladyatorler`, `konsul`, `konsuller`, `imparator`) sets the names used in the interface and in model prompts. The task language is set with `dil`.

### Theme export and import

"Export theme" saves the theme to a file; "Import theme" loads one. An imported theme is validated on the server too.

## Security

See `NOTLAR.md` (Turkish) for the detailed model. In short:

**What it protects against**

- **Other websites and browser tabs:** the server listens only on `127.0.0.1`. Every request must carry a local `Host`; every state-changing POST must carry the same local `Origin` and the `X-Token`. The token is generated randomly on every start and embedded in the page.
- **A key pasted on screen:** kept only in the server's memory, bound to the address of the connection it was entered for; never written to any file, backup, log, error message or response (responses show only "present" and its source; no character of the key). If a remote server's error body contains any part of the key (6+ characters), the body is not shown at all, only the status code. If the model list cannot be fetched, the remote body is never returned; only the status code and a short hint ("check the key") appear. Keys are never sent to a remote `http://` address. The key is forgotten when Colosseum exits.
- **A malicious shared settings or state file:** every field goes through the same validation. Each key-carrying `(base_url, api_key_env)` pair is not used for any model call until approved in this session. The setup screen asks "this key will be sent to this address". When running in the terminal with `--tarayicisiz`, the pairs are printed and `--onayla` is required; otherwise the program exits with code 2. Approval is kept only in memory, never written to a file.
- **Key leaks through redirects:** the client does not follow 3xx redirects, so the `Authorization` header is never carried to another address.
- **Resource exhaustion:** request bodies are at most 200 KB and `Content-Length` is required. A model answer is at most 4 MB, a model list at most 1.5 MB. Sockets have timeouts.
- **XSS:** model output and imported themes are put on the page only via `textContent`. The page is served with a strict Content-Security-Policy.
- **Data loss:** when a new tournament is set up, the old `durum.json` is copied to a timestamped backup (the last 5 are kept). If a disk write fails, the in-memory state is rolled back.

**What it does not protect against**

- **A malicious local process running as the same user:** it can already read the disk and the environment variables.
- **An address you knowingly approve:** after approval the key goes to that address. The tool cannot know who owns it.
- **Prompt injection:** candidate and consul texts are sent in separate blocks with a per-call random delimiter, and the model is told not to follow instructions inside those blocks. This depends on the model complying. A persuasive solution text can still sway a judge. The result is decision support, not a security boundary.
- **The task and criterion text:** treated as your own instructions; not wrapped in delimiters.
- **The contents of `durum.json`:** only its `ayar` (settings) section is validated. A hand-corrupted tournament can make the tournament fail, but cannot leak a key.
- **The network:** the server speaks plain HTTP and binds only to loopback. There is no TLS; do not expose it to a network.

**Solutions are never executed.** Even for coding tasks, solutions are judged as text only.

**Open a settings file from someone else before running it.** A file with a keyed backend can send your key to the address you approve. Check the address on the approval screen.

## Privacy

- No telemetry, analytics, accounts or central server.
- Settings, tournament state and outputs stay only in files on your computer (`colosseum.json`, `durum.json`, `cikti/`).
- The API key is never written to disk. A key pasted on screen is kept only in memory; when an environment variable is used, the settings file holds only the variable's name.
- Network requests go only to the backends you add: local Ollama or the provider you choose. Task, criterion, candidate and consul texts are sent to that provider and nowhere else.
- The interface listens only on `127.0.0.1` and loads no external resources (fonts, CDNs).

## Known limits and observations

These points come from limited trials with a local model. They are not general evidence or measurements.

- **Same-model judges vote unanimously.** If all three consuls use the same model, the votes will usually be unanimous. Views are written by default without seeing each other (`kurul: bagimsiz`), which stops them copying each other, but the same model still tends toward the same judgement. For independent votes, give the consuls different models. Swapping the A/B labels can change the decision; the judgement is noisy.
- **Order effect.** Judges may tend to prefer the candidate presented first. This is why the A/B order is shuffled per match from the seed. It does not remove the order effect completely.
- **Thinking and speed.** With thinking on, a debate turn can take much longer, and the model can use up `max_tokens` on thinking and come back empty or cut off. So `dusunme: none` is recommended for local thinking models. An empty or truncated answer is no longer silent; it is shown as a clear error.
- **Diversity.** With thinking off, candidates in a writing task can be similar. If you need diversity, use a separate, thinking backend for the gladiators with a large `max_tokens`.
- **Format mimicry.** The model may imitate the block labels; these are stripped from the output. It also occasionally starts a turn with its own name.
- **Visibility.** At most 10 candidates are drawn on each side; the rest are shown as "+N".
- **Background tab.** While the tab is in the background, new steps play without animation.
- **Errors.** If a model call fails, the state does not advance; "Retry" asks for the same step again.
- **Approval is per session.** Every time the server restarts, keyed endpoints ask for approval again.
- **`zaman_asimi`** is a single global value, not per backend.
- **Long solutions** enter prompts as at most 6000 characters.
- **Out of scope (v1):** an Anthropic-specific client, streaming word-by-word speech, and uploading your own images. To use Anthropic, use its OpenAI-compatible endpoint.

## Tests

```bash
python -m unittest discover -s testler
```

The tests use no network; they run with the fake backend and a local fake HTTP server.

## License

MIT. See the `LICENSE` file.
