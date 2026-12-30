# duel-links-hero-combo

> 游戏王 Duel Links「英雄（HERO）」卡组组合建模研究框架。

## 这是干什么的

本仓库专门研究 **英雄卡组展开组合（combo lines）**：

- 输入：当前公开状态（手牌、场上、墓地、除外、额外卡组、回合/阶段、LP、技能等）+ 上一步动作；
- 输出：下一步动作，或一条展开路线；
- 目标：从真实对局/回放数据里做行为克隆，学习「什么起手应该走哪条英雄展开路线」。

这是独立于 [`duel-links-lite`](https://github.com/xf8410/duel-links-lite) 的新仓库：
`duel-links-lite` 负责卡牌查库/离线伴侣，本仓库只负责组合模型与训练流水线。

> 说明：当前 v0 是**数据规范 + 可运行的下一个动作预测基线（n-gram 回溯行为克隆）**，
> 不是已经训练好的上分 AI。`data/hero_sample.jsonl` 是手工合成的 6 条样本，
> 只用于跑通流水线，不代表真实对局数据或真实胜率。

## 快速开始

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# Linux/macOS: source .venv/bin/activate
pip install -e .
python -m unittest discover -s tests -v
python -m hero_combo.train --data data/hero_sample.jsonl --out artifacts/metrics.json
```

## 数据格式（JSONL）

每行是一条完整的组合演示：

```json
{
  "id": "synthetic-hero-001",
  "archetype": "HERO",
  "source": "synthetic",
  "result": "win",
  "deck": ["ヒーローアライブ", "E・HERO エアーマン"],
  "steps": [
    {
      "state": {
        "turn": 1, "phase": "main1", "life_points": 4000,
        "hand": ["ヒーローアライブ"], "field": [],
        "graveyard": [], "banished": [],
        "extra_deck": ["M・HERO ダーク・ロウ"],
        "deck_count": 17, "skills": []
      },
      "action": "activate:ヒーローアライブ"
    }
  ]
}
```

- `steps[].state`：执行该动作**之前**的公开状态；
- `action`：统一写成 `动作类型:卡名`，例如 `activate:` / `summon:` / `special_summon:` / `search:` / `attack:`；
- `result`：`win` / `loss` / `unknown`；
- `source`：`synthetic`（合成样例）、`replay`（真实回放）、`selfplay`（自对弈）；
- 同一 `id` 的组合只会落在训练集或验证集之一，避免步骤级泄漏。

## 目录

```
src/hero_combo/   数据模型、采样、训练、评估
data/             样本 JSONL（当前仅 synthetic）
tests/            标准库 unittest
.github/workflows CI：测试 + 跑一遍基线
```

## 规则本体

做削手卡搭配/组合评估前，先看 [`docs/RULES_ONTOLOGY.md`](docs/RULES_ONTOLOGY.md)：
把「发动无效 / 效果无效 / cost / 取对象 / 不取对象 / 时点」拆成独立维度，
避免把不同机制的卡混成一个强度分。

没有真实回放数据时，默认路线是**规则驱动的组合搜索与约束评估**，
而不是硬做行为克隆；行为克隆只在拿到真实对局数据后作为补充。

## 卡池清单

[`data/catalog/`](data/catalog/) 下维护 Duel Links Speed Duel 口径的 HERO 相关卡池清单：

- [`duel_links_hero_cards.md`](data/catalog/duel_links_hero_cards.md)：分组勾选清单，用于标出没有的卡；
- [`duel_links_hero_cards.json`](data/catalog/duel_links_hero_cards.json)：机器可读版本；
- 不包含 Rush Duel 卡，也不包含泛用手坑/泛用魔陷。

## 下一步方向

1. 从 `duel-links-lite` 或真实对局记录导入英雄卡组回放，转成上述 JSONL；
2. 增加合法动作掩码（不能支付的卡/格子/目标禁止采样）；
3. 将基线替换为序列模型（Transformer/GRU），按 `result` 做胜负加权或优势估计；
4. 输出 combo 路线、胜率与失败分支分析。

## 边界

- 只做离线研究与训练，不包含在线自动打牌、注入、改包或任何绕过游戏规则的功能。
- 所有系数、baseline 指标都只是当前数据下的经验结果，不宣称官方公式或强度结论。
