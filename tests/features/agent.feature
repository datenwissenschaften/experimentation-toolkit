Feature: The experimentation MCP server
  RetroSpeedLab's agents propose challengers, and the statistics decide through MCP
  tools: size a test, plan the portfolio, judge a running test and explain the result.

  Scenario: An agent finds four read-only tools
    When an agent connects over stdio
    Then it finds the tools "size_experiment, plan_experiments, judge_experiment, explain_result"
    And every tool is read-only

  Scenario: An agent sizes a new arcade test
    When an agent sizes a test of a 20 percent play rate for a 10 percent relative lift
    Then it needs 6510 visits per arm

  Scenario: An agent plans, judges and explains a Pip Express music round
    Given the music round "music_comet_courier_r1" of Pip Express with the takes "current" and "express_lane"
    And 5000 visits heard each take, and "express_lane" was kept 2850 times against 2600
    When the agent plans the experiments
    And the agent judges the round
    And the agent explains the result with its plan
    Then the explanation's headline is "music_comet_courier_r1: express_lane wins"

  Scenario: A round below its minimum sample is not judged yet
    Given the music round "music_comet_courier_r1" of Pip Express with the takes "current" and "express_lane"
    And 150 visits heard each take, and "express_lane" was kept 90 times against 70
    When the agent judges the round
    Then the verdict of "kept_rate" is "not enough data yet"

  Scenario: Invalid input comes back as a reason the agent can act on
    Given the music round "music_comet_courier_r1" of Pip Express with the takes "current" and "express_lane"
    And 5000 visits heard each take, and "express_lane" was kept 2850 times against 2600
    When the agent judges the round with a second primary metric
    Then the tool reports the error "exactly one primary metric"
