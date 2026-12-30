# Prompt for Claude Code

Clone this repo, open Claude Code inside it, fill in the `[brackets]` and paste:

```text
Use the garmin-topo-faces skill and build me a watch face based on this repo.

My watch: [model, e.g. Forerunner 265]
Theme: [name and colors, e.g. "Ultra Blue", blue accent on black]
Map: [keep / sparser / denser / different pattern]
Data: [keep everything / remove ... / add ...]
Label language: [English / Ukrainian / other]
References: [images attached / none]

How to work:
1. First check that my watch is supported and which tools are installed. Install what is missing, and tell me what to click where my Garmin account sign-in is needed.
2. Make one change at a time and show a simulator screenshot with sample data after each, both active and always-on.
3. Do not redo anything I did not ask for.
4. When I am happy, build the .prg and help me put it on the watch.
5. Commit and push only when I ask.
```
