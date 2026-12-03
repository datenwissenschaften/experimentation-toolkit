Feature: Thompson-sampling allocation
  RetroSpeedLab's speedrun search splits its workers between worker kinds by how many
  frames each kind saves per worker second. A floor keeps every kind explored, and a
  hashed holdout of search turns keeps the static split as a control.

  Background:
    Given the Pip Express search measured its worker kinds
      | kind         | frames saved | improvements | worker seconds |
      | scouts       | 4000         | 40           | 36000          |
      | backtrackers | 600          | 12           | 36000          |
      | polishers    | 0            | 0            | 36000          |

  Scenario: The kind that saves the most frames gets the largest share
    When the search allocates with a floor of 5 percent
    Then "scouts" gets the largest share
    And every kind gets at least 5 percent
    And the shares add up to 1

  Scenario: Sixteen workers follow the shares, at least one of each kind
    When the search allocates with a floor of 5 percent
    And 16 workers are apportioned by the shares
    Then the worker counts add up to 16
    And every kind gets at least 1 worker
    And "scouts" gets the most workers

  Scenario: A hashed holdout keeps some search turns on the static split
    When 2000 search turns of Pip Express draw a holdout of 10 percent
    Then between 8 and 12 percent of the turns are held out

  Scenario: A floor that exceeds the workers is rejected
    When the search allocates with a floor of 40 percent
    Then the toolkit refuses with "exceeds 1"
