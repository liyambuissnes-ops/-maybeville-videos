# Maybeville: rules for every AI working here (ChatGPT/Codex reads this file by itself)

Emotional 3D toy-style YouTube Shorts, made with Blender 5.2 + Python, rendered on this PC.
You share this project with Claude. Files are the only memory you share: if it isn't written down here, the other AI doesn't know it.

## Start of every job
1. Read `plans/BOARD.md`. Take only a job marked FREE or one Liyams gives you; write your name and the time on its line.
2. Read `plans/HANDOFF-new-account.md` (rules + reading order), then only the files your job names.
3. Code jobs: work in your OWN git worktree on a branch called `codex/<job>`, started from `bug-guard`. Never edit in the main folder
   while another AI is building there.

## End of every job
1. Run `tools\bug_check.ps1` on what you changed. It must say OK. Look at one still per contact moment too.
2. Commit on your branch, locally. Only your own files.
3. Write `plans/handoffs/<date>-<job>.md`, max 15 lines: what changed (files), how it was checked (real output), what is still
   broken, the exact next step. Never write "done" for something you didn't check.
4. Update the job's line on `plans/BOARD.md`.

## Hard rules
- Liyams has ADHD: next action first, short numbered steps, plain words, honest.
- No push, post, schedule, download or purchase without their yes. No Obsidian reading or writing without their yes.
- One render at a time on this PC. Check for a running blender.exe first; never stop someone else's render.
- Never weaken the bug checker or its limits to get a pass. No -AllowClips, -SkipScan or -MaxPops.
- Flat matte crisp look, no clay, no shine, no noses. Take the style of reference reels, never their story, shots or layout.
- A video's plan and camera are locked after the approved test frame. New ideas go to the next video.
- ChatGPT does Blender work only. Sound effects, music, video reviews and story ideas belong to Claude: never make or edit sound files.
