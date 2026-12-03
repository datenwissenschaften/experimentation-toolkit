Feature: Portfolio planning
  RetroSpeedLab runs several experiments at once on the arcade site and on the stream.
  The planner sizes them, splits each surface's alpha among those that can decide in
  time, queues the rest and picks each experiment's fastest primary metric.

  Background:
    Given plans sized for alpha 0.05, power 0.8 and a 10 percent relative effect
    And experiments must decide within 4 weeks of an 8-week data window
    And a primary metric only changes for a 1.5 times faster decision

  Scenario: Two arcade tests share the site's alpha and a slow one queues
    Given the site experiment "play_button" with 3000 visits per arm per week and a play rate of 20 percent
    And the site experiment "board_cta" with 2000 visits per arm per week and a play rate of 20 percent
    And the site experiment "hero_text" with 300 visits per arm per week and a play rate of 10 percent
    When the portfolio is planned
    Then "play_button" is running at alpha 0.025
    And "board_cta" is running at alpha 0.025
    And "hero_text" is queued at alpha 0.0167
    And "hero_text" cannot decide within the window

  Scenario: When nothing fits the horizon, the fastest experiment runs alone
    Given the site experiment "hero_text" with 300 visits per arm per week and a play rate of 10 percent
    And the site experiment "win_dialog" with 200 visits per arm per week and a play rate of 10 percent
    When the portfolio is planned
    Then "hero_text" is running at alpha 0.05
    And "win_dialog" is queued at alpha 0.025

  Scenario: A decided experiment frees its alpha
    Given the site experiment "play_button" with 3000 visits per arm per week and a play rate of 20 percent
    And "play_button" was decided for "race"
    And the site experiment "board_cta" with 2000 visits per arm per week and a play rate of 20 percent
    When the portfolio is planned
    Then "play_button" is decided
    And "board_cta" is running at alpha 0.05

  Scenario: The stream picks the primary metric that decides soonest
    Given the stream experiment "title_style" with 168 blocks per arm per week and the metrics
      | metric                  | mean | standard deviation |
      | chat_messages_per_block | 12   | 6                  |
      | average_viewers         | 40   | 4                  |
    When the portfolio is planned
    Then the primary metric of "title_style" is "average_viewers"

  Scenario: The primary metric does not flip with noise
    Given the stream experiment "title_style" with 168 blocks per arm per week and the metrics
      | metric                  | mean | standard deviation |
      | chat_messages_per_block | 12   | 6                  |
      | new_followers_per_block | 2    | 0.9                |
    And "chat_messages_per_block" was the primary metric of "title_style"
    When the portfolio is planned
    Then the primary metric of "title_style" is "chat_messages_per_block"

  Scenario: A horizon beyond the data window is rejected
    When plans must decide within 9 weeks of an 8-week data window
    Then the toolkit refuses with "within its data window"
