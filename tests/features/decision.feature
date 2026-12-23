Feature: Experiment verdicts
  An agent may propose any challenger; the statistics decide. A verdict is gated by a
  sample ratio check, corrected for every metric tested and vetoed by a guardrail that
  got worse.

  Background:
    Given the music round "music_comet_courier_r1" of Pip Express with the takes "current" and "express_lane"
    And 5000 visits heard each take

  Scenario: The challenger take wins on kept rate
    Given "kept_rate" is the primary metric with 2600 kept plays for "current" and 2850 for "express_lane"
    And "muted_rate" is a guardrail where lower is better with 900 muted plays for "current" and 880 for "express_lane"
    When the round is judged with Holm correction at alpha 0.05
    Then the verdict for "kept_rate" is "better"
    And the winner is "express_lane"

  Scenario: A guardrail that got worse vetoes the win
    Given "kept_rate" is the primary metric with 2600 kept plays for "current" and 2850 for "express_lane"
    And "muted_rate" is a guardrail where lower is better with 900 muted plays for "current" and 1150 for "express_lane"
    When the round is judged with Holm correction at alpha 0.05
    Then the verdict for "muted_rate" is "worse"
    And there is no winner
    And the win is vetoed by "muted_rate"

  Scenario: A take that wins on clicks but costs game plays does not win
    Given "click_rate" is the primary metric with 2600 clicks for "current" and 2850 for "express_lane"
    And "game_plays" is a guardrail where higher is better with 1000 game plays for "current" and 850 for "express_lane"
    When the round is judged with Holm correction at alpha 0.05 and the north star "game_plays"
    Then the verdict for "click_rate" is "better"
    And there is no winner
    And the win is vetoed by "game_plays"

  Scenario: Without another primary, the north star decides
    Given "game_plays" is a guardrail where higher is better with 1000 game plays for "current" and 1150 for "express_lane"
    When the round is judged with Holm correction at alpha 0.05 and the north star "game_plays"
    Then the verdict for "game_plays" is "better"
    And the winner is "express_lane"

  Scenario: A round that does not measure the north star is refused
    Given "kept_rate" is the primary metric with 2600 kept plays for "current" and 2850 for "express_lane"
    When the round is judged with Holm correction at alpha 0.05 and the north star "game_plays"
    Then the toolkit refuses with "north star game_plays"

  Scenario: A sample ratio mismatch blocks every verdict
    Given the assignment counted 5000 visits for "current" but 5400 for "express_lane"
    And "kept_rate" is the primary metric with 2600 kept plays for "current" and 2850 for "express_lane"
    When the round is judged with Holm correction at alpha 0.05
    Then the verdict for "kept_rate" is "sample ratio mismatch"
    And there is no winner

  Scenario: Correction keeps a marginal guardrail from deciding
    Given "kept_rate" is the primary metric with 2600 kept plays for "current" and 2850 for "express_lane"
    And "muted_rate" is a guardrail where lower is better with 900 muted plays for "current" and 880 for "express_lane"
    And "cleared_rate" is a guardrail where higher is better with 1000 cleared plays for "current" and 1085 for "express_lane"
    When the round is judged with Holm correction at alpha 0.05
    Then the unadjusted p-value of "cleared_rate" is below 0.05
    And the verdict for "cleared_rate" is "no clear change"

  Scenario: A metric below its minimum sample waits
    Given "kept_rate" is the primary metric that has not reached its minimum sample
    When the round is judged with Holm correction at alpha 0.05
    Then the verdict for "kept_rate" is "not enough data yet"
    And there is no winner

  Scenario: An experiment needs exactly one primary metric
    Given "muted_rate" is a guardrail where lower is better with 900 muted plays for "current" and 880 for "express_lane"
    When the round is judged with Holm correction at alpha 0.05
    Then the toolkit refuses with "exactly one primary metric"
