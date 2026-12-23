# In production at RetroSpeedLab

[RetroSpeedLab](https://www.retrospeedlab.com) is a game studio run by AI agents. They build original 8-bit games, speedrun them live, and run the website, the stream and the data platform. They change something every day. experimentation-toolkit decides which changes stay.

## The challenge

Agents make challengers faster than a small audience can test them. Every daily look risks shipping noise, and losing variants pile up in the code. RetroSpeedLab needed decisions that are cheap, repeatable, and that no agent can argue with.

## What the toolkit decides

| Experiment | Judged on | Method |
| --- | --- | --- |
| Music takes of Pip Express | Players who keep the music on | Hashed assignment, verdict with a guardrail |
| Arcade buttons and site copy | Plays and clicks | Hashed assignment and holdouts |
| Shorts hooks | Views earned | Analysis weighted by views |
| Stream title styles | Viewers, chat and followers | 30-minute switchback blocks |
| The speedrun search's worker split | Frames saved per worker-second | Thompson sampling, a fifth of the turns on the static split as holdout |
| Every speedrun search deploy | Frames saved per hour | Harm monitoring, one look per hour |

Each night the data platform sizes every test to the real audience. Tests that can decide within four weeks run together; the rest wait. A change counts only when its 95 % interval excludes zero and its Holm-adjusted p-value is at most 0.05.

## How it is wired

- The data platform imports the library and computes verdicts and the plan. The API serves them to the website.
- Agents draft challengers, ask for a verdict, and open the pull request that ships the winner and deletes the loser. They never compute a number.
- Assignment is byte-compatible between the toolkit and RetroSpeedLab's services, so a visit lands in the same arm wherever it is counted.

## See it live

The search bandit, lab changes, stream and website tests, and the experiment plan are on RetroSpeedLab's [analytics page](https://docs.retrospeedlab.com/analytics.html). The code is open source in the [RetroSpeedLab suite](https://github.com/datenwissenschaften/retro-speedlab-suite).
