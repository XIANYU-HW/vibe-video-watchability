# vibe-video-watchability

English · [中文说明](README.zh-CN.md)

**Not prettier frames. Easier watching.**

A set of Agent Skills for AI-made videos (vibe-coded animation, explainer shorts, music-driven shorts). Everyone is working on image quality. These skills work on something else: whether a viewer can follow the video, watch it comfortably, and want to finish it.

AI-made videos fail in a few predictable ways:

- Too much lands on screen at once, and viewers say "too fast".
- Every shot is composed on its own. Each frame looks fine, but across shots the focal point wanders away from the subtitle and the eye keeps jumping.
- The script skips steps. The model knows the whole background, so every line seems clear to it.
- A "he" or "it" that could be two different things.

The rules here come from producing 20+ AI-made short videos for a story-driven knowledge channel. Each rule traces back to real viewer feedback or a real redo.

## What's inside

One entry skill and four skills that also work on their own:

| Skill | What it does | Ships with |
|---|---|---|
| [`vibe-video-watchability`](skills/vibe-video-watchability/SKILL.md) | Entry point: the full pass and the order to run it in | |
| [`video-scoring`](skills/video-scoring/SKILL.md) | Scoring and grading. A topic card grades the idea, a cut card scores the finished video, the two give a publish recommendation, and a post-publish review calibrates the system. No view-count predictions: tiers are relative to the creator's own baseline, so it is not tied to a platform or a genre | Two card templates |
| [`video-info-density`](skills/video-info-density/SKILL.md) | Information density. Separates text the viewer must read from text that is only atmosphere, finds crowded shots and dense stretches, and slows down only where needed | `measure_density.py`, reads a shot list |
| [`video-visual-focus`](skills/video-visual-focus/SKILL.md) | Visual focus. Measures how far the most eye-catching thing in each shot sits from the subtitle, and flags shots that pull the eye to the opposite corner | `measure_focus.py`, reads the video |
| [`video-script-logic`](skills/video-script-logic/SKILL.md) | Script logic and subject review. One-line causal chain, a three-question read-through, scene changes and turns | Review output format |

The skill files are written in Chinese. Agents read them fine in any language, and the density script's rules are tuned for Chinese scripts with basic English support.

## Install

Copy the folders under `skills/` into your skills directory. Each folder works alone, so copy only the ones you want.

```bash
git clone https://github.com/XIANYU-HW/vibe-video-watchability
cp -r vibe-video-watchability/skills/* ~/.claude/skills/     # Claude Code, personal
# or into .claude/skills/ inside a project
```

## Use

Ask in plain words:

- "Run the full watchability pass on this video."
- "Is this topic worth making? Grade it."
- "Can viewers follow this script? Check the logic and the subjects."
- "Is this storyboard too dense?"
- "This cut is tiring to watch. Find the shots that cause it."

The two scripts also run without an agent:

```bash
# Density: reads the shot list only, no rendering, takes a second or two
python3 skills/video-info-density/scripts/measure_density.py \
    skills/video-info-density/examples/shots.example.json \
    --terms skills/video-info-density/examples/terms.example.txt

# Visual focus: needs ffmpeg, numpy, Pillow
python3 skills/video-visual-focus/scripts/measure_focus.py video.mp4 shots.json --out out/
python3 skills/video-visual-focus/scripts/measure_focus.py video.mp4 --auto --out out/   # no shot list
```

The shot list format is shown in [`shots.example.json`](skills/video-info-density/examples/shots.example.json).

## Install as a plugin

In Claude Code, the repository is also a plugin marketplace, which makes updates one command:

```
/plugin marketplace add XIANYU-HW/vibe-video-watchability
/plugin install vibe-video-watchability@vibe-video-watchability
```

## Updates

This project keeps moving with the videos it came from. When a new rule earns its place, or data overturns an old one, it lands here. See the [changelog](CHANGELOG.md) for what changed and why, and [how the project is maintained](docs/MAINTAINING.md). Feedback from other genres is welcome, especially on the parts of the scoring marked as guesses.

## Scope and limits

- The default is a landscape video with subtitles at the bottom. Script flags cover other layouts.
- The scripts are filters, not judges. A person reviews everything they flag.
- The topic tiers come from one channel's data. Cells marked as guesses, and the weights for other genres, are not validated yet. Calibrate with your own results as section 6 of `video-scoring` describes.
- An AI agent cannot hear audio or see continuous motion. Those two are yours to judge.

## About

Made by [废纸收藏家](https://github.com/XIANYU-HW). I make short story videos with AI, one almost every day. These skills are the part of that workflow that kept the videos watchable, pulled out so other people can use it.

MIT licensed.
