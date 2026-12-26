# bot00

> **bot00** is a fork of [GrowBot](https://github.com/britcruise9/GrowBot) by Art of the Problem. It runs on its own server at bot.container23.com, with your own model keys. See [DEPLOY.md](DEPLOY.md) to host it, and [server/](server/) for the server and robot relay.

bot00 is an AI creature that lives in your phone and grows up from its own experiences.
**bot00's brain now lives in [bot00-brain](https://github.com/phillipzakas/bot00-brain)**, written from scratch under the MIT license. This repo is the earlier version, based on GrowBot and under its noncommercial license: a web app that runs in the browser of a phone, tablet or computer.
Give it a body and it can move, too. bot00's own body is a small printed robot on four mecanum wheels, in [bot00-slab](https://github.com/phillipzakas/bot00-slab). The two-servo body from the original project is still covered here.

See both parts at a glance: [bot00 v.00](https://claude.ai/artifact/DHYWDtBvmKABHPZKV7ca2j).

Try it at [bot.container23.com](https://bot.container23.com) · [Launch video](https://www.youtube.com/watch?v=mIfmUHiMN3U)

## What's in this repo

| folder | what it is |
|---|---|
| **[app/](app/)** | A read-only copy of browser code bot.container23.com serves, including remembered images ([visual-memory.js](app/v3/visual-memory.js)). For reading and borrowing. The full app needs the bot00 server in [server/](server/); [DEPLOY.md](DEPLOY.md) sets it up. You can also [run the app on localhost](#run-it-on-localhost) with a local model. |
| **[server/](server/)** | bot00's own server: it serves the app, calls the AI model with your key, makes the voice and links the phone to the robot. |
| **[firmware/](firmware/)** | The chip software for the Pico 2 W. The same files the build guide installs. |
| **[policies/](policies/)** | The six moves the robot runs today, byte for byte the files bot.container23.com serves. |
| **[train/](train/)** | The walk kit: check, tune, train and score a walk with `gb.py`. |
| **[body/](body/stock/)** | The stock body: its wiring (`body.json`) and its sim body (`body.xml`). |
| **[sim/](sim/)** | The walk sim behind [bot.container23.com/walk](https://bot.container23.com/walk). |
| **[ports/](ports/)** | bot00 on other machines. First up: a robot lawnmower. |
| **[hardware/](hardware/)** | Body STLs to print, and a paper cutout template if you have no printer. |
| **[agent-harness/](agent-harness/)** | Run your own model as the mind, from a terminal, no account. |

The docs: [BUILD.md](BUILD.md) builds the body, [BOM.md](BOM.md) lists the parts, [PORTING.md](PORTING.md) puts the brain in your own robot, [AGENTS.md](AGENTS.md) changes the walk with your AI agent, [CONTRIBUTING.md](CONTRIBUTING.md) says how to send changes.

## Build and run

1. Build the body with the guide at [bot.container23.com/build](https://bot.container23.com/build). It has photos and a USB installer that sets up the chip. About 30 minutes, no soldering.
2. Open [bot.container23.com](https://bot.container23.com) on the phone that rides the robot. The last step of the build guide pairs the two.

Building your own robot, with wheels, more motors or another board? Read [bot.container23.com/body-docs.html](https://bot.container23.com/body-docs.html). Want your own AI to drive a bot00? Read [bot.container23.com/agent-docs.html](https://bot.container23.com/agent-docs.html).

bot00 is a private, single-key build: the server holds one OpenRouter key and every phone you let in uses it. There are no credits or payments. You can also set your own OpenRouter key in the app, or [run a model on your own computer](https://bot.container23.com/local-brain.html).

## What it runs

The robot runs six moves. They are in [policies/](policies/), listed with their sha256 in [policies/index.json](policies/index.json).

| Move | File | Made by | Made for |
|---|---|---|---|
| Forward walk | [forward.json](policies/forward.json) | Codex, 09-30: a rhythm plus a 4 degree learned correction | the stock body (`b7f7b6e7`) |
| Forward walk, phone with no gyro | [forward-no-gyro.json](policies/forward-no-gyro.json) | Codex, 10-01 | the stock body (`b7f7b6e7`) |
| Spin right | [spin-right.json](policies/spin-right.json) | Claude, 10-04 | the stock body (`b7f7b6e7`) |
| Spin left | [spin-left.json](policies/spin-left.json) | Claude, 10-04 | the stock body (`b7f7b6e7`) |
| Backward walk | [backward.json](policies/backward.json) | Harsh Dadwal ([bhookhakela](https://github.com/bhookhakela)), DR-RMA | an older body. The robot runs it today as its default walk |
| Escape spin | [escape-spin.json](policies/escape-spin.json) | Harsh Dadwal ([bhookhakela](https://github.com/bhookhakela)), v4 | an older body. Rewired for this one and bench-checked 09-30 |

The stock body is [body/stock/](body/stock/). Every walk the kit makes is stamped with the hash of its body (the stock body's starts with `b7f7b6e7`).

## Change the walk

Make your bot00 walk slower, faster, further or steadier, or walk well again after you change the body. In robotics, a "policy" is the motion brain that controls how bot00's legs move: a rhythm, or a neural network. Two ways to make your own, both end with one file, `my-walk.json`, that you run on your robot with [Try my walk](https://bot.container23.com/tester/mywalk.html).

- **In your browser:** [bot.container23.com/walk](https://bot.container23.com/walk). Move three sliders (tempo, stride, stance), watch it walk in a simulator and score it beside the stock walk. Nothing to install.
- **With an AI helper:** paste this into Claude Code, Codex, Cursor, ChatGPT or Gemini: "Read AGENTS.md in github.com/britcruise9/GrowBot and help me train a new bot00 walk. If you have terminal access on my computer (like Claude Code, Codex, or Cursor), clone the repo and run the steps for me. If you are a normal chat window (like ChatGPT or Gemini), act as my guide and walk me through running each command on my computer one step at a time." [AGENTS.md](AGENTS.md) takes it from setup to the file: try a new rhythm first, train only if a rhythm cannot reach the goal. Everything runs on your computer.

The advanced path searches a MuJoCo physics simulation for a strong base rhythm (`seed`), then trains a small neural network on top of it that corrects each leg by a few degrees (`train`). Last, it walks both on the same simulated tries and checks statistically whether the trained walk really beats the simple rhythm (`eval`), and if it does not, you keep the simple one.

Got a `my-walk.json` for the stock body? Drop it back into [bot.container23.com/walk](https://bot.container23.com/walk) to watch it in 3D, score it and, on the robot's own phone, send it straight to your bot00.

Test a new walk on a soft floor, and keep a hand close the first time.

## Run it on localhost

You can also run the app in [app/](app/) on your own computer with a local model. You need Node 18 or newer and Ollama.

1. Start Ollama with a 16k context: `OLLAMA_CONTEXT_LENGTH=16384 ollama serve`
2. From this repo's folder: `node local-server.mjs`
3. Open http://localhost:8080
4. Go to BRAIN > Settings > your own key > open the key panel > DIY: YOUR OWN SERVER. Set the URL to `http://localhost:8080/local-llm/v1`, type your model's name, then tap TEST AND USE. If you tap Wake before you save this, you get a 501 brain error.

The server URL has to match the address you opened. Opened http://localhost:8080? Use the localhost URL above. Opened http://127.0.0.1:8080? Use `http://127.0.0.1:8080/local-llm/v1`.

[local-server.mjs](local-server.mjs) serves app/ and passes `/local-llm/v1/` on to Ollama at 127.0.0.1:11434. The proxy only accepts this page. It refuses requests from other websites, and it does not pass on Ollama's other routes, such as downloading or deleting models.

This small local server leaves out what the full one in [server/](server/) does. So on localhost the ears (speech-to-text) and the robot voice are off, and you type to chat. The app's own DIY card still says his ears ride the cloud. On localhost they do not, so ignore that line. You can set `WHISPER_URL` to your own speech-to-text server, but that is untested.

The page still reaches two outside sites: an analytics script that counts the visit, and Google Fonts.

## Why open

Top down home robots are the scary version: corporate machines nobody outside can inspect. Bottom up is safer: millions of small robots you fully control. Open it, read it, retrain it, use any model you want.

## Get help

Ask in the original project's [Discord](https://discord.gg/wCnAVaH4zR), or open an issue or PR ([CONTRIBUTING.md](CONTRIBUTING.md)).

## Background

V0 learned to walk from scratch on a Pi, wired sensor by sensor over a year. It is preserved at the [v0 tag](https://github.com/britcruise9/GrowBot/releases/tag/v0). V1 moved the brain to the phone: more powerful, way cheaper.

## License

- **Code**, including app/, firmware/, train/ and sim/: [PolyForm Noncommercial 1.0.0](LICENSE). Use it, change it, share it, just not commercially. Commercial licence: ask the original author at info@growbot.dev
- **The libraries in [sim/vendor/](sim/vendor/README.md)** (MuJoCo, three.js, qrcode-generator) keep their own licences: Apache 2.0 and MIT.
- **Hardware and docs**: [CC BY-NC 4.0](hardware/LICENSE.md), credit Art of the Problem.

Made by [Art of the Problem](https://www.youtube.com/@ArtOfTheProblem).
