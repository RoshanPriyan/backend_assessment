# INGESTION_DESIGN.md

## Event Ingestion Pipeline (100K events/sec)

------------------------------------------------------------------------

## Overview

Current system handles \~1K events/sec using direct API → DB, which
doesn't scale.\
To support **100K events/sec**, we use an **asynchronous, queue-based
architecture**.

------------------------------------------------------------------------

## Architecture

Client → API (Django) → Kafka → Workers (Celery) → PostgreSQL → Segment
Engine

------------------------------------------------------------------------

## Technology Choices

-   Kafka: High-throughput event streaming, partitioning, durability\
-   Celery Workers: Async processing, scalable consumers\
-   PostgreSQL: Event storage and querying

------------------------------------------------------------------------

## Data Flow

1.  Client sends events to API\
2.  API validates and pushes to Kafka\
3.  Kafka buffers and distributes events\
4.  Workers consume and process events\
5.  Events stored in PostgreSQL\
6.  Segment Engine uses stored data

------------------------------------------------------------------------

## Scaling Strategy

-   Horizontal scaling (API + workers)\
-   Kafka partitioning (by account_id/user_id)\
-   DB indexing on account, event_type, timestamp

------------------------------------------------------------------------

## Failure Handling

-   Kafka replication prevents data loss\
-   Worker retries for failures\
-   Queue buffers events if DB is down

------------------------------------------------------------------------

## Deduplication

-   Use unique event_id\
-   Ignore duplicates using DB/cache check

------------------------------------------------------------------------

## Ordering

-   Maintained within partition\
-   Global ordering not guaranteed (acceptable)

------------------------------------------------------------------------

## Backpressure

-   Kafka buffers spikes\
-   Workers process at steady rate

------------------------------------------------------------------------

## Monitoring

Track: - Events/sec\
- Kafka lag\
- Worker failures\
- API latency

------------------------------------------------------------------------

## Summary

-   Scales to 100K events/sec\
-   Uses queue-based async processing\
-   Ensures reliability and performance
