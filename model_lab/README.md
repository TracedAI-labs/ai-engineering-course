# Model Lab

A side lab about **models**, not the rebooking agent. Nothing here is imported by `app/`.

Every script in this folder is a toy that shows one mechanism on a tiny made-up dataset. The numbers it prints illustrate how the mechanism behaves; they are not real results and say nothing about real passengers or real model quality.

## Data

`data/raw_messages.jsonl` — about 50 invented Paperplane Air passenger messages, one JSON object per line:

- `id` — message id
- `text` — what the passenger wrote
- `intent` — `rebook`, `refund`, `baggage` or `other`
- `event` — which (invented) storm the message came from

The file is deliberately dirty: it contains planted duplicates, near-duplicates, a bad label, an empty message and a few booking codes, so later steps have something to find.
