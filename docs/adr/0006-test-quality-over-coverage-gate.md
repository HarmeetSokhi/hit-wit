# Judge tests by what they catch, not by a coverage percentage

We set no coverage gate. Coverage shows which lines ran, not whether tests check anything. Instead: write tests first, map every story's acceptance criteria to named tests, use property-based tests for invariants, and run mutation testing on the core. Branch coverage is reported as information only.

## Considered Options

- **Fixed coverage threshold (for example 90%)**: easy to measure, but invites tests that raise the number without catching bugs.
