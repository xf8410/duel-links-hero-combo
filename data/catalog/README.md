# Duel Links HERO 卡池清单

本目录用于从 Duel Links 的 Speed Duel 卡池中收窄 HERO 研究范围。

- `duel_links_hero_cards.json`：机器可读清单；英文名仅作来源索引留档。
- `duel_links_hero_cards.md`：中文优先的分组勾选清单，方便逐项标出“没有的卡”。
- `user_collection_status.json`：用户明确表示没有或已持有的卡（含收藏数量）；后续牌池收窄与规则模拟默认 `missing` 中的卡不可用。

## 范围

纳入：

- `Elemental HERO` / `Destiny HERO` / `Evil HERO` / `Vision HERO` / `Masked HERO`
- `Xtra HERO` / `Contrast HERO` / `Favorite HERO`
- `Elemental HERO Neos`、`Neo-Spacian`、`Neo Space`、`EN`、`Instant Contact` 等相关卡
- 名字或效果明确支援 HERO / 新宇的魔法、陷阱
- HERO 常用的融合支援：`Polymerization`、`Super Polymerization`、`Miracle Fusion`、`Fusion Destiny`、`Mask Change` 等

未纳入：

- Rush Duel 卡（`Rising HERO` 系列、`Elemental HERO ... Neos` 的 Rush 版本、`Fake Neos`、`Hero Descent` 等）
- 仅在卡名里带 “Hero” 但效果与 HERO 字段无关的卡
- 泛用手坑/泛用魔法陷阱（例如 `Forbidden Droplet`、`Book of Eclipse`、`Droll & Lock Bird` 等）

> 中文名先取简中卡库参考译名；Duel Links 游戏内译名可能不同，正式录入的卡牌原文仍以游戏内截图为准。
