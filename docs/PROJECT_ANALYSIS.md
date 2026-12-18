# Project analysis

## What the original concept requires

The README defines an economic protocol for autonomous software to discover a price, authenticate, pay, and obtain information. It is explicitly payment-rail agnostic and calls for an HTTP proof of concept before blockchain or real-money settlement. Actors are agents, publishers, and a protocol operator/gateway. The immediate business hypothesis is that high-frequency, low-value machine access can aggregate to meaningful publisher revenue; operator revenue is a small transaction/settlement fee.

## Explicit decisions preserved

- HTTP `402 Payment Required` is the discovery/access-control primitive.
- The unit payment path is separate from periodic external settlement.
- Machine identity, pricing, access rights, and auditability are first-class.
- The MVP uses fake balances; it must not imply real settlement.

## MVP assumptions

This repository implements a single-currency, custodial simulated-credit ledger for `READ` access. Agents hold a shared-secret credential (a local-development stand-in for a registered public key), publishers create fixed-price resources, and the operator charges 100 basis points. Values are integer micro-USD. SQLite provides the local ACID boundary.

## Open, material questions

The README intentionally does not select an operating country, licensed money movement model, payment rail, identity governance, rights/caching policy, or initial vertical. Those choices are required before real funds, credit, subscriptions, cross-publisher settlement, reputation, or training/redistribution rights can be built.

## Feasibility finding

The access-payment mechanism is feasible as a modular monolith. Per-request external rail charges are not viable at the proposed prices, so internal ledger posting plus batched settlement is essential. The economic viability and anti-fraud assumptions still need simulation and market research.
