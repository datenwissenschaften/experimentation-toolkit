---
name: ship-and-clean-up
description: Ship the winner of a decided A/B test to everyone and open a pull request that deletes the losing arm's code, configuration and assets. Use when judge_experiment names a winner, or when a decided test still has both arms in the code.
---

# Ship and clean up

A decided test is not done until only the winner remains. Losing arms left in the code
become flags nobody dares to remove.

## Preconditions

- A `judge_experiment` verdict whose `winner` is set and whose `vetoed_by` is empty. A
  vetoed treatment counts as lost: the control wins.
- The verdict's explanation from `explain-results`, for the pull request.

## Steps

1. Create a branch named after the experiment, such as `ship/music-comet-courier-r1`.
2. Make the winner the only behaviour: the default for everyone, not a variant.
3. Delete everything that only served the loser or the split: its code path, copy,
   assets, configuration entries, assignment and tracking of the experiment, and tests
   that only covered the loser. Search for the experiment and variant names to find them.
4. Keep tests of the winner's behaviour, and add one if the winner had none.
5. Run the repository's checks.
6. Open a pull request with `gh pr create`. Its description holds the explanation's
   Markdown brief and the verdict's numbers. Leave merging to the repository's rules.
7. Record the experiment as decided, with its `winner`, so the next `plan_experiments` run
   frees its alpha, and ask `write-challengers` for the next round.

## RetroSpeedLab example

`express_lane` won `music_comet_courier_r1` on `kept_rate`. The pull request
"music: Express Lane becomes the Pip Express theme" makes Express Lane the only take,
deletes the Rooftop Run take, removes `music_comet_courier_r1` from the experiment list
and its take selection from the games site, and notes in the game's changelog that the
gameplay is unchanged, so every run still replays frame for frame.
