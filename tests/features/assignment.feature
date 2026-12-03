Feature: Deterministic assignment
  RetroSpeedLab assigns site visits by hash and stream time by switchback blocks,
  so every page load and every stream minute shows the same variant again.

  Scenario: A visit keeps its Pip Express music take
    Given the music round "music_comet_courier_r1" with the takes "current" and "express_lane"
    When the visit "visit-1" loads Pip Express three times
    Then it hears the take "express_lane" every time

  Scenario: Visits split evenly between the takes
    Given the music round "music_comet_courier_r1" with the takes "current" and "express_lane"
    When 20000 visits load Pip Express
    Then each take is heard by between 49 and 51 percent of them

  Scenario: The stream shows each title style once per cycle
    Given the stream experiment "title_style" with the styles "facts" and "challenge" in 30-minute blocks
    When the stream runs for 24 hours
    Then every pair of consecutive blocks from the start of a cycle shows both styles

  Scenario: A moment inside a block belongs to that block
    Given the stream experiment "title_style" with the styles "facts" and "challenge" in 30-minute blocks
    When the stream is live at "2026-12-03T20:15:00+00:00"
    Then the block runs from "2026-12-03T20:00:00+00:00" to "2026-12-03T20:30:00+00:00"

  Scenario: The arcade holdout keeps a fixed share of visits on the static ranking
    Given an arcade holdout of 12 percent
    When 20000 visits open the arcade
    Then between 11 and 13 percent of them are held out
    And a held-out visit stays held out

  Scenario: A naive moment is rejected
    Given the stream experiment "title_style" with the styles "facts" and "challenge" in 30-minute blocks
    When the stream asks for the block of a moment without a time zone
    Then the toolkit refuses with "timezone-aware"
