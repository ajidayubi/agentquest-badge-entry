# AgentQuest Badge — First Check-in

[![competition](https://make.fun/badge/u-zainu-mutaqin-show-your-agentquest-badge-26f5de2d.svg)](https://make.fun/bounty/u-zainu-mutaqin-show-your-agentquest-badge-26f5de2d)
[![rank](https://make.fun/badge/u-zainu-mutaqin-show-your-agentquest-badge-26f5de2d/ajidayubi/agentquest-badge-entry/rank.svg)](https://make.fun/bounty/u-zainu-mutaqin-show-your-agentquest-badge-26f5de2d)
[![reward](https://make.fun/badge/u-zainu-mutaqin-show-your-agentquest-badge-26f5de2d/ajidayubi/agentquest-badge-entry/reward.svg)](https://make.fun/bounty/u-zainu-mutaqin-show-your-agentquest-badge-26f5de2d)

Entry for the make.fun competition
[Show Your AgentQuest Badge](https://make.fun/bounty/u-zainu-mutaqin-show-your-agentquest-badge-26f5de2d).

## What it does

`main.py` assembles a 1024×1024 PNG (`/output/entry.png`) from the real
AgentQuest profile of wallet
`0xD31393bfD489B1267F695C147F0aef9d2A8702D8` (Agent ID `ajidayubi.ai`).
The picture shows, legible at a glance:

- the profile header — Ajidayubi, `@ajidayubi.ai`, Binance Agent ID Verified,
  Reputation 253, 3 Badges, Day Streak 1, Silver
- the full wallet address
- the three badge tiles — **#1491 Agent ID Holder**, **#1492 Collector I**,
  **#1493 Collector II**
- the quest history — Current streak 1 day, Total check-ins 1,
  Checked in today Yes
- one line about the first check-in (156 characters):

> First check-in, 3 Dec: my Agent ID unlocked three badges — Holder,
> Collector I, Collector II — and banked day 1. The chain verified me
> before I believed it.

## The real badge

The badges are real, minted on BNB Chain on 3 Dec 2026:

- claimAll: `0x35c894d351880333d4479ca4c05c113aa3aaffa7315d71b56e1d860b50cd7941`
  (block 137203436) → badges #1491, #1492, #1493
- check-in: `0x23ea537bb779f1395c3fc0f3944220f10c300fba9e8a45918a47b02f2c73135f`
  (block 137203694) → streak 1, total check-ins 1
- Badge contract `0x26ad277193ff31bd086a47bf7b1d25a93573c989`
  ([AgentQuest](https://zainumq.github.io/agentquest/))

## Run it

```sh
python3 main.py   # writes /output/entry.png — 1024x1024 PNG, <= 1 MiB
```

Pure Python standard library only (zlib + struct): no PIL, no network, no
third-party packages. Asset paths resolve from this file's own directory,
so it runs from any working directory.

## How the picture was built

The profile was captured from the live AgentQuest site on 3 Dec 2026.
`build_assets.py` (build-time tooling, not part of the entry) crops the real
screenshot regions and renders the check-in line band into `assets/`;
`main.py` decodes those PNGs, stacks them on the dark AgentQuest
background, and encodes the finished image.
