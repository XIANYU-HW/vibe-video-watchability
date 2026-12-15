# vibe-video-watchability

[English](README.md) · 中文

提升 AI 生成视频观感的一组技能（Agent Skills）。

用 AI 做视频，现在大家都在解决画质。这一套不管画质，管的是另一件事：**观众看得舒不舒服、跟不跟得上、愿不愿意看完。**

AI 做的视频在观感上的毛病很固定：

- 信息一股脑堆上屏，观众说“太快了”；
- 每个镜头单独构图都好看，连起来视觉重点到处飘，和字幕一上一下，看着累；
- 文稿跳步，AI 自己知道全部背景，所以觉得每一句都通；
- 一个“他”指不清是谁。

这些规则来自一个知识故事类账号二十多期 AI 短片的制作过程，每一条都对应一次真实的观众反馈或返工。

## 里面有什么

一个总入口，四样可以单独调用的能力：

| 技能 | 做什么 | 附带 |
|---|---|---|
| [`vibe-video-watchability`](skills/vibe-video-watchability/SKILL.md) | 总入口：整套怎么走、先后顺序 | |
| [`video-scoring`](skills/video-scoring/SKILL.md) | 评分分级。选题卡判题材档，成片卡给观感分，合成发布建议，发布后复盘校准。不预测播放量，按创作者自己的基线分档，不绑定平台和题材 | 两张卡的模板 |
| [`video-info-density`](skills/video-info-density/SKILL.md) | 信息密度判定。分清“要读懂的字”和“气氛字”，找出挤的镜头和密的段，给出不拖节奏的放慢办法 | `measure_density.py`，只读镜头表 |
| [`video-visual-focus`](skills/video-visual-focus/SKILL.md) | 画面视觉集中。量每个镜头最抓眼的东西离字幕多远，找出重点被拉到对角、要读的字挂在最顶上的镜头 | `measure_focus.py`，读成片 |
| [`video-script-logic`](skills/video-script-logic/SKILL.md) | 文稿的逻辑性和主语审查。一行因果链，逻辑连读三问，换场和转折 | 审查输出格式 |

## 安装

把 `skills/` 下的文件夹拷进你的技能目录。只想要其中一样，就只拷那一个文件夹，每个都能独立工作。

```bash
git clone https://github.com/XIANYU-HW/vibe-video-watchability
cp -r vibe-video-watchability/skills/* ~/.claude/skills/        # Claude Code，个人级
# 或者拷到项目里的 .claude/skills/
```

其他支持 Agent Skills 的工具，放进它对应的技能目录即可。在 claude.ai 里可以把单个技能文件夹打成 zip 上传。

## 怎么用

装好以后直接说：

- “帮我把这条视频的观感整套过一遍”（总入口）
- “这个选题值不值得做，打个分”
- “这份脚本观众跟不跟得上，查一下逻辑和主语”
- “这份分镜信息量是不是太大了”
- “这条成片看着累，帮我找找是哪些镜头”

两个脚本也可以脱离技能直接跑：

```bash
# 信息密度：只读镜头表，不用渲染，一两秒
python3 skills/video-info-density/scripts/measure_density.py \
    skills/video-info-density/examples/shots.example.json \
    --terms skills/video-info-density/examples/terms.example.txt

# 视觉重心：需要 ffmpeg、numpy、Pillow
python3 skills/video-visual-focus/scripts/measure_focus.py video.mp4 shots.json --out out/
python3 skills/video-visual-focus/scripts/measure_focus.py video.mp4 --auto --out out/   # 没有镜头表时
```

镜头表的格式见 [`shots.example.json`](skills/video-info-density/examples/shots.example.json)。

## 作为插件安装

在 Claude Code 里，这个仓库本身也是一个插件市场，更新只要一条命令：

```
/plugin marketplace add XIANYU-HW/vibe-video-watchability
/plugin install vibe-video-watchability@vibe-video-watchability
```

## 持续更新

这个项目会跟着它出身的那些视频一起往前走。新的规则站住了脚，或者旧的规则被数据推翻了，都会更新到这里。改了什么、为什么改，见[更新记录](CHANGELOG.md)；项目怎么维护，见[维护说明](docs/MAINTAINING.md)。欢迎别的题材的反馈，尤其是评分里标了“推测”的部分。

## 适用范围和局限

- 默认是带字幕的横版视频，字幕在底部。竖版、字幕在别处的，用脚本的参数调。
- 密度脚本的规则是按中文文稿写的，英文只做了基本支持。
- 脚本都是筛子，不是裁判。报出来的要人逐个判断。
- 评分里的题材档来自一个账号的数据，表里标了“推测”的格子和换题材的权重还没有被验证。请照 `video-scoring` 第六节用自己的数据校准。
- AI 听不到声音，也看不到连续的运动。这两样需要你自己判断。

## 关于作者

作者：[废纸收藏家](https://github.com/XIANYU-HW)。我用 AI 做讲故事的短视频，差不多一天一条。这组技能是那套工作流里专门管“观感”的部分，单独拿出来给别人用。

采用 MIT 许可。
