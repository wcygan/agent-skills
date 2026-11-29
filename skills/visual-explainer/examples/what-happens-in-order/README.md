# What happens in order

Each figure shows what happens in what order, and who tells whom.

- [interleaving-lost-update.svg](interleaving-lost-update.svg): Two threads add one each, and the counter gains only one
- [interleaving-snapshot-read.svg](interleaving-snapshot-read.svg): A reader keeps seeing the value from its first read
- [interleaving-version-check.svg](interleaving-version-check.svg): A version check makes the second writer fail instead of overwriting
- [lanes-with-messages.svg](lanes-with-messages.svg): Messages carry a counter, so every receive is numbered after its send
- [lock-order-cycle.svg](lock-order-cycle.svg): Two transactions that lock the same rows in opposite order can deadlock
- [sequence-fencing-token.svg](sequence-fencing-token.svg): A fencing token lets storage reject a paused client's late write
- [sequence-idempotency-key.svg](sequence-idempotency-key.svg): A retry with the same key does not charge twice
- [sequence-oauth.svg](sequence-oauth.svg): The app never sees the password
- [sequence-two-phase-commit.svg](sequence-two-phase-commit.svg): No participant commits until every participant has voted yes
- [small-multiples-steps.svg](small-multiples-steps.svg): A rolling update never drops below three ready pods
