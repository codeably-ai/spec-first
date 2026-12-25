## ADDED Requirements

### Requirement: Shouted greeting
The greeting SHALL print in capitals ending with an exclamation mark when `--shout` is given,
and SHALL stay unchanged without it.

#### Scenario: Default greeting
- **WHEN** the user runs `greet Ada`
- **THEN** it prints `Hello, Ada.`

#### Scenario: Shouted greeting
- **WHEN** the user runs `greet Ada --shout`
- **THEN** it prints `HELLO, ADA!`

#### Scenario: No name given
- **WHEN** the user runs `greet` without a name
- **THEN** it greets `world`
