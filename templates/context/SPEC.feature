# spec: SPEC-XXX
Feature: Short capability name
  As a user or caller
  I want <capability>
  So that <outcome>

  Scenario: Primary happy path
    Given <precondition>
    When <action>
    Then <observable outcome>

  Scenario: Edge, stale, or missing-data case
    Given <limited or invalid precondition>
    When <action>
    Then <safe, explicit fallback or error>
