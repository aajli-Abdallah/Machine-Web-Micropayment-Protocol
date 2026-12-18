# Machine Web Micropayment Protocol

> Current implementation status: local, simulated-credit MVP. It is not a real-money payment processor.

## Copyright and author

Copyright © 2026 AAJLI Abdallah. All rights reserved.
Email: [ingenieur.aajli@gmail.com](mailto:ingenieur.aajli@gmail.com) · GitHub: [aajli-Abdallah](https://github.com/aajli-Abdallah) · Website: [aajli.com](https://aajli.com)

This repository now contains a working first technical prototype for the concept below: a publisher can register a priced machine resource, an agent discovers its price through HTTP `402 Payment Required`, makes an authenticated simulated-credit payment, and obtains a receipt to access the resource. The ledger uses integer micro-USD units and balanced, append-only postings.

Implemented safeguards include atomic SQLite transactions, idempotency keys, HMAC machine authentication, single-use nonce replay detection, receipt-gated access, and automated integrity tests. The project deliberately does not settle real funds, store card data, or claim regulatory compliance.

## Run the MVP

Python 3.11+ is the only requirement.

```powershell
$env:PYTHONPATH = 'src'
python -m mwmp.server --database mwmp.db
```

Run validation with:

```powershell
$env:PYTHONPATH = 'src'
python -m unittest discover -s tests -v
```

See [API reference](docs/API_REFERENCE.md) for endpoint/signing details and [development status](docs/DEVELOPMENT_STATUS.md) for completed and deferred work. The architecture, data model, security model, threat model, deployment guidance, testing scope, and roadmap are in [docs](docs/).

---

## Overview

The internet was primarily designed around **human visitors**.

A typical economic model is:

```text
Human → Website → Information
                 ↓
              Ads / Subscription
                 ↓
              Publisher
```

The rise of AI agents, autonomous software, and robots changes this model.

A single agent may consult hundreds or thousands of webpages while performing a task, but machine traffic has little or no advertising value. At the same time, AI systems can extract significant economic value from the information they consume.

This creates a potential problem:

```text
More machine consumption
        ↓
Less valuable advertising traffic
        ↓
Less publisher revenue
        ↓
Lower incentive to create/maintain information
```

This project explores a different model:

> **Machines should be able to automatically pay publishers for consuming their information.**

The goal is to create an economic layer for the **agentic web**.

---

# 1. Core Concept

A website can declare:

```text
Human access: FREE

Machine access:
$0.0000001 / page
```

An AI agent requests the page.

The website responds with its price.

The agent evaluates whether the information is worth the cost.

If it is:

```text
Agent
  ↓
Payment
  ↓
Website
  ↓
Content
```

The payment can be extremely small, allowing billions of machine interactions to generate meaningful aggregate revenue.

---

# 2. The Vision

The project should not be limited to:

> "Bots pay for webpages."

The larger vision is:

> **A machine-to-machine economic protocol for accessing information on the internet.**

Potential resources include:

- Webpages
- APIs
- Databases
- News
- Research
- Technical documentation
- Financial information
- Product information
- Datasets
- Images
- Maps
- Specialized knowledge
- Premium archives

The internet could evolve from:

```text
Human Web
```

into:

```text
Human Web
     +
Agentic Web
     +
Machine Economy
```

---

# 3. Basic Protocol

A conceptual interaction could look like:

```text
Agent
  │
  │ GET /article
  ▼
Website
  │
  │ 402 Payment Required
  │ Price: $0.0000001
  ▼
Agent
  │
  │ Payment authorization
  ▼
Website
  │
  │ 200 OK
  ▼
Content
```

HTTP already contains the `402 Payment Required` status code, making it a potentially useful foundation.

The protocol could eventually define machine-readable information such as:

```text
Price
Payment methods
Machine-access policy
Agent identity requirements
Rate limits
Licensing conditions
Bulk pricing
Subscription options
```

---

# 4. Micropayments

The fundamental principle is:

> **Very small individual payments + enormous machine traffic = meaningful publisher revenue.**

Example:

| Machine requests | Price/request | Publisher revenue |
|---:|---:|---:|
| 1M | $0.00001 | $10 |
| 10M | $0.00001 | $100 |
| 100M | $0.00001 | $1,000 |
| 1B | $0.00001 | $10,000 |
| 10B | $0.00001 | $100,000 |

The exact price is not determined.

The project needs to investigate realistic pricing based on:

- Information value
- Publisher economics
- Agent economics
- Traffic volume
- Transaction costs
- Content type
- Freshness
- Licensing rights

---

# 5. Cryptocurrency

Bitcoin was initially considered as an example payment unit.

For example:

```text
0.00000001 BTC
```

However, individual on-chain Bitcoin transactions for every webpage request are unlikely to be practical.

A realistic architecture would separate:

```text
Micropayment layer
        ↓
Accounting / balances
        ↓
Periodic settlement
        ↓
Blockchain / payment network
```

Potential payment technologies include:

- Bitcoin
- Lightning
- Stablecoins
- Other cryptocurrencies
- Fiat payment rails
- Prepaid credits

The protocol should ideally remain **payment-rail agnostic**.

The important concept is not the cryptocurrency itself.

The important concept is:

> **Machine-readable, machine-executable payment.**

---

# 6. Machine Identity

A major problem is distinguishing legitimate machine traffic from fake traffic.

The protocol may require machine identities based on cryptographic credentials.

Conceptually:

```text
Agent ID
Public Key
Wallet
Reputation
Payment history
```

A request could contain:

```text
Agent-ID: XYZ
Payment authorization: ABC
Requested resource: /article
```

The publisher could then determine:

- Who is requesting the content?
- Can the requester pay?
- Has the requester behaved reliably?
- What access is allowed?

---

# 7. Reputation

Identity could eventually support a machine reputation system.

Example:

```text
Agent A
Payment reliability: 99.9%
Reputation: High

Publisher B
Content reliability: 98%
Reputation: High
```

Reputation could influence:

- Access
- Pricing
- Rate limits
- Credit
- Bulk access
- Fraud prevention

This creates the possibility of a broader **machine economy**, not just payments.

---

# 8. Dynamic Pricing

Publishers could determine their own pricing.

Example:

```text
Basic article       $0.00001
Premium article     $0.001
Breaking news       $0.01
API request         $0.005
Dataset download    $1
Historical archive  $5
```

Pricing could depend on:

- Demand
- Rarity
- Freshness
- Quality
- Data size
- Usage rights
- Agent reputation
- Volume

The protocol therefore becomes an information marketplace.

---

# 9. Different Types of Machine Access

A future protocol could distinguish:

```text
READ
SEARCH
API
DOWNLOAD
CACHE
TRAIN
REDISTRIBUTE
```

Example:

```text
READ          $0.00001
SEARCH        $0.00002
API           $0.001
DOWNLOAD      $0.01
TRAINING      $10
REDISTRIBUTE  $100
```

This moves the concept beyond simple webpage crawling toward **machine content licensing**.

---

# 10. Caching Problem

A major economic challenge is that an agent may pay once and reuse information thousands or millions of times.

Example:

```text
Agent → Publisher
        $0.0001

Agent stores information

1,000,000 users
        ↓
Agent answers questions
```

The publisher only received $0.0001.

Therefore the protocol may eventually need multiple economic models:

### Access payment

Pay when retrieving information.

### Usage payment

Compensation based on downstream use.

### Licensing

Separate rights for persistent storage, training, or redistribution.

### Subscription

Fixed monthly payment for access to a publisher or network.

This problem needs significant research before defining the final protocol.

---

# 11. Subscription Model

Individual micropayments may not always be optimal.

An agent could instead have:

```text
$10/month machine-information budget
```

The system distributes revenue among publishers according to actual consumption.

Conceptually:

```text
Agent
  ↓
$10/month
  ↓
Machine Information Network
  ├── Publisher A
  ├── Publisher B
  ├── Publisher C
  └── Publisher D
```

This could resemble:

> **Spotify economics for machine information.**

---

# 12. Business Model

The project could operate as infrastructure rather than as a publisher.

Potential revenue:

```text
Transaction fee
Settlement fee
Subscription
Enterprise API
Identity services
Reputation services
Analytics
Content licensing infrastructure
```

Example:

```text
Machine traffic
      ↓
Payment network
      ↓
Publisher
```

The network could charge a small percentage:

```text
0.1%
0.5%
1%
```

At sufficiently large machine traffic volumes, even tiny transaction fees could become significant.

---

# 13. Two-Sided Network

The project has a classic network-effect problem.

There are two main sides:

```text
Agents  ←────────→  Protocol  ←────────→  Publishers
```

Agents need publishers using the protocol.

Publishers need agents using the protocol.

Therefore adoption is likely to be the hardest problem.

The initial market should probably focus on information where:

1. Machine consumption already has high economic value.
2. Publishers already understand paid access.
3. Agents have a strong reason to pay.

Potential initial markets:

- Financial data
- Professional databases
- Research
- Specialized technical information
- Premium APIs
- Enterprise datasets
- High-value industry information

---

# 14. Possible Architecture

```text
                    MACHINE WEB

        ┌──────────────────────────────┐
        │            Agents            │
        │ AI / Robots / Autonomous SW  │
        └──────────────┬───────────────┘
                       │
                       ▼
              ┌─────────────────┐
              │ Machine Gateway │
              └────────┬────────┘
                       │
        ┌──────────────┼──────────────┐
        │              │              │
        ▼              ▼              ▼
    Identity        Payment       Reputation
        │              │              │
        └──────────────┼──────────────┘
                       ▼
              ┌─────────────────┐
              │   Publishers    │
              └─────────────────┘
```

Possible components:

### Agent SDK

Allows AI agents to:

- Discover prices
- Authenticate
- Pay
- Retrieve content
- Track spending

### Publisher SDK

Allows websites to:

- Set prices
- Accept payments
- Identify machine traffic
- Manage access
- Track revenue

### Gateway

Provides compatibility with websites that don't directly integrate.

### Settlement Layer

Aggregates micropayments and performs periodic settlement.

### Identity Layer

Handles machine identities and authentication.

### Reputation Layer

Tracks machine and publisher reliability.

---

# 15. Gateway Approach

Universal adoption should not be required initially.

A gateway could sit between agents and websites:

```text
Agent
  ↓
Machine Web Gateway
  ↓
Internet
  ↓
Website
```

The gateway could:

1. Identify machine traffic.
2. Determine whether payment is required.
3. Pay the publisher.
4. Retrieve the content.
5. Return the content to the agent.
6. Record the transaction.

This could provide a way to bootstrap the network before websites implement the protocol natively.

---

# 16. Major Problems to Solve

## 16.1 Bot identification

How can a website know that a request is actually from an agent?

## 16.2 Fraud

How do we prevent:

```text
Publisher → fake bots → publisher
```

from generating fake revenue?

## 16.3 Payment costs

How can payments remain economically viable when individual transactions may be worth fractions of a cent?

## 16.4 Caching

How should publishers be compensated when information is consumed repeatedly after a single retrieval?

## 16.5 Adoption

Why would the first agents and publishers use the protocol?

## 16.6 Pricing

What is the correct price for a webpage, API request, dataset, or piece of information?

## 16.7 Content quality

Should high-quality publishers receive higher prices?

## 16.8 Licensing

How should the protocol distinguish reading, caching, training, and redistribution?

## 16.9 Privacy

Machine identities and transaction histories could reveal sensitive information about what agents are researching.

## 16.10 Centralization

A payment intermediary could become a major centralized gatekeeper.

The protocol should investigate whether settlement, identity, and reputation can remain sufficiently decentralized.

---

# 17. Core Hypothesis

The fundamental hypothesis is:

> **As machine consumption of internet information increases, advertising will become less effective as the primary monetization mechanism for machine traffic. A standardized micropayment protocol could allow autonomous agents to directly compensate information providers.**

This hypothesis needs to be tested rather than assumed.

---

# 18. First Economic Experiment

Before building a blockchain or full protocol, construct a simulation.

Variables:

```text
Number of agents
Pages consumed / agent / day
Average payment / page
Publisher adoption
Publisher traffic
Payment-network fee
Gateway fee
Caching rate
Agent information budget
```

Test scenarios:

```text
1M requests/day
10M requests/day
100M requests/day
1B requests/day
10B requests/day
1T requests/day
```

Calculate:

```text
Agent cost
Publisher revenue
Network revenue
Payment costs
Settlement costs
Economic surplus
```

The objective is to determine whether realistic parameters produce a viable economy.

---

# 19. First Technical Prototype

Do not start with cryptocurrency.

Build a minimal HTTP proof of concept:

```text
Agent
   ↓
GET webpage
   ↓
Server
   ↓
402 Payment Required
   ↓
Price returned
   ↓
Agent authorizes simulated payment
   ↓
Server verifies payment
   ↓
Content returned
```

Use fake balances initially.

The prototype should demonstrate:

```text
Price discovery
Payment authorization
Machine identity
Access control
Accounting
Publisher revenue tracking
```

Only after proving the mechanism should a real payment rail be introduced.

---

# 20. Long-Term Vision

The ultimate goal is not simply:

> "Bots pay websites."

It is:

> **Build an economic protocol that allows autonomous software to discover, purchase, consume, and license information across the internet.**

Potential evolution:

```text
Phase 1
Machine webpage payments

        ↓

Phase 2
Machine APIs and datasets

        ↓

Phase 3
Machine identity + reputation

        ↓

Phase 4
Content licensing

        ↓

Phase 5
Machine information marketplace

        ↓

Phase 6
General machine-to-machine economy
```

The ambitious end state is a web where:

```text
Humans consume information mostly through
traditional free / advertising / subscription models.

Machines consume information through
automated economic transactions.
```

---

# 21. Key Strategic Principle

**Do not build a new cryptocurrency first.**

The valuable part of the idea is the protocol and economic system:

```text
Machine
   ↓
Identity
   ↓
Price discovery
   ↓
Payment
   ↓
Access
   ↓
Usage / licensing
   ↓
Publisher compensation
```

The underlying payment mechanism can be Bitcoin, Lightning, stablecoins, fiat, or another system.

If the economic protocol proves useful, the payment infrastructure can be optimized afterward.

---

# 22. Open Research Questions

The project should investigate:

1. How many webpages will future agents consume per task?
2. What is the realistic economic value of one machine webpage request?
3. What micropayment level is meaningful to publishers?
4. What micropayment level is acceptable to agents?
5. How much machine traffic could exist by 2030–2035?
6. How much current web revenue depends on human advertising traffic?
7. How will AI search and agentic browsers change publisher economics?
8. What existing protocols already attempt machine payments?
9. Can HTTP 402 become a practical foundation?
10. Can Lightning or stablecoins support the required transaction volume?
11. How should machine identity work?
12. How do we prevent fake traffic?
13. How should caching be priced?
14. How should training rights differ from reading rights?
15. How can the network bootstrap publishers and agents simultaneously?
16. What is the minimum viable protocol?
17. What is the smallest market where the system could become economically self-sustaining?

---

# 23. Working Definition

**Machine Web Micropayment Protocol**

> A standardized economic layer allowing autonomous agents and software to pay information providers automatically for machine consumption, with support for identity, pricing, micropayments, access control, usage rights, reputation, and settlement.

---

# 24. Current Project Status

**Stage:** Early concept / research

**Not yet decided:**

- Protocol architecture
- Payment technology
- Cryptocurrency vs stablecoin vs fiat
- Identity mechanism
- Pricing model
- Licensing model
- Business model
- Initial market
- Governance
- Decentralization requirements

**Immediate objective:**

> Determine whether the economic model is sufficiently attractive to justify building the protocol.

**First milestone:**

> Build an economic simulation and identify realistic parameters under which both agents and publishers benefit.
