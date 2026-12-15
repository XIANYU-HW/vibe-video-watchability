# 更新记录 · Changelog

每一版记三样：加了或改了哪条规则、它是从什么反馈里来的、动了哪个技能。版本号按 [语义化版本](https://semver.org/lang/zh-CN/)：规则有增改升中间一位，只修措辞和脚本的毛病升最后一位，评分卡的格式或镜头表的格式有不兼容的改动升第一位。

Each release records what rule changed, what feedback it came from, and which skill it touches.

## 0.1.0 · 2026-12-14

第一版。从一个知识故事账号二十多期 AI 短片的制作流程里，把管“观感”的部分单独整理出来。

- `video-scoring`：选题卡（五种关系、三条拉近的路、按自己中位数分档）、成片卡（七项 100 分，四类题材的权重）、发布建议、三次评估的闭环。标了“推测”的格子和四类题材的权重还没有被验证。
- `video-info-density`：两种字的分法、三种算密的情况、四步处理顺序、一成的时长上限。`measure_density.py` 读通用镜头表。
- `video-visual-focus`：防对角、防顶上挂字。`measure_focus.py` 读成片，出总览图。
- `video-script-logic`：一行因果链、逻辑连读三问、换场和转折、当观众第一次听。
- `vibe-video-watchability`：总入口和整套的先后顺序。
