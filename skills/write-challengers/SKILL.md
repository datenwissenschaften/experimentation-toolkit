---
name: write-challengers
description: Draft challenger variants for an A/B test from the current winner and the facts, then critique them before any goes live. Use when an experiment needs a new treatment, a test was decided and the next round needs a challenger, or someone asks for new copy, hooks, takes or layouts to test.
---

# Write challengers

Agents propose; statistics decide. A challenger is only worth traffic if it could beat
the current winner on the primary metric and cannot embarrass the product.

## Inputs

- The current winner, which becomes the control, and its primary metric and guardrails.
- The facts the variant may use: numbers, names and claims from the product, never invented.
- The losers of earlier rounds, so you do not test them again.
- The surface's limits, such as length, tone, brand and accessibility rules.

## Draft

1. Name the one hypothesis per challenger: what changes, and why it should move the primary
   metric. Change one thing, or the verdict cannot say what worked.
2. Draft three to five challengers. Use only the given facts.
3. Give each a short, stable variant slug in `snake_case`; it becomes the arm name.

## Critique

Review every draft as a separate critic pass, as if someone else wrote it. Reject a draft
that fails any check and say why:

- It changes more than one thing against the control.
- It states a number, name or claim that is not in the facts.
- It breaks the surface's limits or the brand rules.
- It repeats a variant that already lost.
- Its effect could not show on the primary metric within the planned weeks.

Keep at most the two strongest. Hand them to `plan-and-decide` to be sized before they run.

## RetroSpeedLab examples

- **Shorts hooks.** Say the `number` hook won ("1:01.00: the AI's new best on Level 1 of Pip
  Express"). Facts: the best human run is 1:52.30, 9.80 s behind the AI. Challenger
  `challenge`: "The best human run of Pip Express is 9.80 s behind the AI. Close the gap."
  The critic rejects "The fastest Pip Express run ever recorded", because the facts do not
  say so.
- **Music takes.** Round 1 of `music_comet_courier_r1` runs Pip Express's Rooftop Run theme
  against the Express Lane power-pop take. The next challenger changes only the music;
  gameplay stays unchanged, so every run still replays frame for frame.
- **The arcade.** `play_button` tests `current` against `race`. A challenger such as
  `race_the_ai` changes only the label, not the button's size or colour.
