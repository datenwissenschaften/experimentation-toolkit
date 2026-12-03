Feature: Stakeholder explanations
  RetroSpeedLab's agents report every result to people who do not read p-values. The
  explanation says what was tested, what won, how sure we are and what comes next, and
  it is built from the numbers alone, so the same result always reads the same.

  Scenario: The winning Pip Express music take is explained
    Given the music round "music_comet_courier_r1" where "express_lane" raised kept_rate from 2600 to 2850 of 5000 plays against "current"
    When the result is explained
    Then the headline reads "music_comet_courier_r1: express_lane wins"
    And what happened reads "express_lane raised kept_rate from 52.0% to 57.0% (+5.0 percentage points, +9.6% relative)."
    And how sure we are mentions "below the 0.05 threshold"
    And what comes next reads "Ship express_lane to everyone and delete the current code path."

  Scenario: A win vetoed by a guardrail keeps the current take
    Given the music round "music_comet_courier_r1" where "express_lane" raised kept_rate from 2600 to 2850 of 5000 plays against "current"
    And the guardrail muted_rate rose from 900 to 1150 of 5000 plays
    When the result is explained
    Then the headline reads "music_comet_courier_r1: current stays, a guardrail got worse"
    And what comes next mentions "without hurting muted_rate"

  Scenario: A Shorts hook test that needs more Shorts says how long to wait
    Given the Shorts hook test "shorts_hook" where "question" has not reached its minimum sample against "number"
    And the plan expects 6 more weeks to reach 12 Shorts per arm
    When the result is explained
    Then the headline reads "shorts_hook: too early to tell"
    And what comes next reads "Keep it running: about 6.0 more weeks to reach 12 per arm."

  Scenario: A broken traffic split asks for a restart
    Given the arcade test "play_button" where "race" got 5400 visits against 5000 for "current"
    When the result is explained
    Then the headline reads "play_button: no result, the traffic split is off"
    And what comes next reads "Fix the assignment or its logging, then restart the experiment."

  Scenario: The same result always reads the same
    Given the music round "music_comet_courier_r1" where "express_lane" raised kept_rate from 2600 to 2850 of 5000 plays against "current"
    When the result is explained twice
    Then both explanations are identical
