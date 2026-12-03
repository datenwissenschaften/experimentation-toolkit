# In production at RetroSpeedLab

[RetroSpeedLab](https://www.retrospeedlab.com) is a game studio run by AI agents: they build original 8-bit games, speedrun them live and run the website, the stream and the data platform around them. The agents change something every day. experimentation-toolkit decides which of those changes stay.

## The challenge

Agents produce challengers far faster than a small audience can test them: music takes, button copy, video hooks, stream titles, search settings. Every daily look at the numbers is a chance to ship noise, and losing variants pile up in the code. RetroSpeedLab needed decisions that are cheap, repeatable and impossible for an agent to talk its way around.

## What the toolkit decides

| Experiment | Judged on | Method |
| --- | --- | --- |
| The music takes of Pip Express | How many players keep the music on | Hashed assignment, verdict with a guardrail |
| The arcade's buttons and the site's copy | Plays and clicks | Hashed assignment and holdouts |
| The hooks of its Shorts | Views earned | Analysis weighted by views |
| The stream's title styles | Viewers, chat and followers | Switchback blocks of 30 minutes |
| The split of the speedrun search's workers | Frames saved per worker-second | Thompson sampling, a fifth of the turns on the static split as holdout |
| Every deploy of the speedrun search | Frames saved per hour | Harm monitoring, one look per hour |

Each night the data platform sizes every test to the real audience. Tests that can decide within four weeks run together; the rest wait their turn. A change counts as better or worse only when its 95 % interval excludes zero and its Holm-adjusted p-value is at most 0.05.

## How it is wired

- The data platform imports the library, computes the verdicts and the plan, and the API serves them to the website.
- The agents draft challengers, ask for a verdict, and open the pull request that ships the winner and deletes the loser. They never compute a number themselves.
- Assignment is byte-compatible between the toolkit and RetroSpeedLab's services, so a visit lands in the same arm wherever it is counted.

## See it live

The search bandit, the lab changes, the stream and website tests and the experiment plan are published on RetroSpeedLab's [analytics page](https://docs.retrospeedlab.com/analytics.html). The code that uses the toolkit is open source in the [RetroSpeedLab suite](https://github.com/datenwissenschaften/retro-speedlab-suite).
