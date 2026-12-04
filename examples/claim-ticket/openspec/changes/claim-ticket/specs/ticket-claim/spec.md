## ADDED Requirements

### Requirement: Exclusive ticket claim

The system SHALL assign at most one owner to a ticket within its workspace.

#### Scenario: First claim

- **WHEN** an authorized operator claims an open ticket
- **THEN** the ticket becomes claimed and a subsequent read returns that operator as owner

#### Scenario: Same operator retries

- **WHEN** the current owner repeats a claim
- **THEN** the system returns the same resource without changing its owner

#### Scenario: Two operators compete

- **WHEN** two distinct authorized operators concurrently claim the same open ticket
- **THEN** one succeeds and the other receives a conflict, with the winner retained on readback

### Requirement: Scoped access

The system SHALL restrict claims to authorized operators within the ticket's workspace.

#### Scenario: Operator sees the ticket but cannot claim

- **WHEN** a read-only member attempts a claim on a visible ticket
- **THEN** the request is forbidden and the owner remains unchanged

#### Scenario: Ticket is outside the caller's workspace

- **WHEN** an operator requests a ticket in a workspace they cannot see
- **THEN** the resource is reported as not found and no ownership changes
