Feature: Deploy harm monitoring
  Every deploy of RetroSpeedLab's speedrun search is a before/after experiment. The
  frames saved per hour are checked after every new hour, without inflating the false
  alarm rate, so a harmful deploy is rolled back within hours.

  Background:
    Given the Pip Express search saved about 150 frames per hour in the 72 hours before a deploy

  Scenario: A deploy that slows the search is flagged within hours
    Given it saves about 90 frames per hour in the 24 hours after the deploy
    When the deploy is monitored for harm over at most 72 hours at alpha 0.05
    Then harm is detected within 12 hours

  Scenario: A harmless deploy is not flagged
    Given it saves about 152 frames per hour in the 12 hours after the deploy
    When the deploy is monitored for harm over at most 72 hours at alpha 0.05
    Then no harm is detected

  Scenario: One hour after the deploy is too early to look
    Given it saves about 90 frames per hour in the 1 hours after the deploy
    When the deploy is monitored for harm over at most 72 hours at alpha 0.05
    Then the toolkit refuses with "at least two finite observations"
