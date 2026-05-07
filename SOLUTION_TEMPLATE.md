# Solution Document

**Candidate Name**: [ Roshan ]  
**Date**: [ 07.05.2026 ]  
**Experience Level**: Mid-Level (4-6 years)  
**Time Spent**: [Hours spent]

---

## Tasks Completed

### ✅ Core Tasks (Select at least 4)

- [ ] **Task 1**: Segment Engine - Time-Windowed Filtering
- [ ] **Task 2**: Retry & Backoff - Fix Integration Client
- [ ] **Task 3**: Performance - N+1 Queries & Indexes
- [ ] **Task 4**: Multi-Tenancy - Data Isolation Audit
- [ ] **Task 5**: Idempotency - Safe Segment Exports
- [ ] **Task 6**: Rate Limiting - Distributed Coordination
- [ ] **Bonus 7**: System Design - Event Ingestion Pipeline
- [ ] **Bonus 8**: Observability - Structured Logging

---

## Implementation Details

### Task 1: Segment Engine - Time-Windowed Filtering

**Status**: [ Completed ]

**What I Built**:
- [Added time window filtering using timedelta]
- [Supported days, hours, and minutes]

**Design Decisions**:
- [Used Python timedelta for flexibility]
- [Added fallback for unknown units (default to days)]

**Challenges Faced**:
- [Initially only days were supported]
- [Fixed by adding conditions for hours and minutes]

**Testing**:
- [Tested with different units (days, hours, minutes)]
- [Verified correct filtering based on timestamp]

**Performance**:
- [Filtering done at DB level using timestamp__gte]
- [No extra queries added]

---

### Task 2: Retry & Backoff Implementation

**Status**: [Completed]

**Implementation Summary**:
```python
# Example of your exponential backoff formula
wait_time = min(base_delay * (2 ** attempt) + random(0, jitter), max_delay)
```

**Key Features**:
- [ ] Exponential backoff
- [ ] Jitter to prevent thundering herd
- [x] Respect Retry-After headers
- [x] Error classification (retryable vs non-retryable)
- [x] Configurable timeouts

**Trade-offs**:
- [Used simple logic instead of complex retry frameworks to keep code readable]
- [Jitter range kept small (±500ms) for simplicity]
- [Did not implement circuit breaker to avoid over-complication]

---

### Task 3: Performance Optimization

**Status**: [Completed / Partially Completed / Not Started]

**N+1 Queries Fixed**:
1. **SegmentListView**: [Describe fix]
   - Before: X queries
   - After: Y queries
   - Improvement: Z%

2. **SegmentMembershipView**: [Describe fix]

3. **EventStatsView**: [Describe fix]

**Indexes Added**:
```sql
-- Example indexes
CREATE INDEX idx_events_account_type_timestamp 
  ON events(account_id, event_type, timestamp);

CREATE INDEX idx_memberships_segment_status
  ON segment_memberships(segment_id, export_status);
```

**Justification**:
- [Why these indexes?]
- [What queries do they optimize?]
- [Any disk space considerations?]

**Performance Results**:
| View | Before | After | Improvement |
|------|--------|-------|-------------|
| SegmentListView | 500ms | 50ms | 10x faster |
| ... | ... | ... | ... |

---

### Task 4: Multi-Tenancy Security Audit

**Status**: [Completed / Partially Completed / Not Started]

**Files Audited**:
- [ ] `cdp/webhook/views.py`
- [ ] `cdp/audience/views.py`
- [ ] `cdp/audience/engine.py`
- [ ] `cdp/integrations/views.py`
- [ ] `cdp/utilities/tasks.py`

**Vulnerabilities Found**:
1. [Describe any data leakage risks]
2. [Missing account filters]

**Fixes Applied**:
```python
# Example fix
# BEFORE: Missing account filter
events = Event.objects.filter(event_type='purchase')

# AFTER: Account filtered
events = Event.objects.filter(account=account, event_type='purchase')
```

**Recommendations**:
- [Suggestions for preventing future issues]
- [Code review checklist items]

---

### Task 5: Idempotency Implementation

**Status**: [Completed / Partially Completed / Not Started]

**Strategy**:
- [Describe your approach to making exports idempotent]

**State Tracking**:
- [How do you use SegmentExport model?]
- [Handling partial failures?]

**Edge Cases Handled**:
- [ ] Task fails after creating audience
- [ ] Task fails mid-export (some users sent)
- [ ] Task retried after partial success
- [ ] Network timeout during API call
- [ ] Duplicate audience prevention

**Testing**:
- [How did you test idempotency?]

---

### Task 6: Rate Limiting

**Status**: [Completed / Partially Completed / Not Started]

**Algorithm Used**: [Token Bucket / Sliding Window / Fixed Window]

**Implementation**:
```python
# Example code snippet
def check_rate_limit(integration_id, limit):
    # Your implementation
    pass
```

**Redis Data Structure**:
- [Key schema]
- [Expiration strategy]

**Handling Failures**:
- [What happens if Redis is down?]
- [Graceful degradation strategy?]

---

## System Design (Bonus Task 7)

**Status**: Completed

[See INGESTION_DESIGN.md for detailed architecture]

**Key Decisions**:
1. [Technology choices]
      - [Used Kafka as the message queue for high-throughput ingestion and durability]
      - [Used Celery workers for asynchronous processing of events]
      - [Used PostgreSQL for storing processed events and enabling downstream querying]
2. [Scaling strategy]
      - [Horizontal scaling of API servers and Celery workers]
      - [Kafka partitioning (based on account_id or user_id) to enable parallel processing]
      - [Database indexing on frequently queried fields (account, event_type, timestamp)]
3. [Failure handling]
      - [Kafka replication ensures no data loss during broker failures]
      - [Celery retries failed tasks automatically]
      - [Queue acts as a buffer when downstream systems (DB) are unavailable]
---

## Structured Logging (Bonus Task 8)

**Status**: [Completed]

**Implementation Summary**:
- [Request IDs are generated at the start of every API request using uuid.uuid4() and stored in a ContextVar (request_id_var) so they are accessible throughout the request lifecycle.
The same request_id is passed explicitly into Celery tasks as an argument, ensuring traceability across async boundaries (API → Celery worker).Celery tasks reuse the received request_id in all structured logs to maintain consistent request tracking across distributed components.
]
- [How do they propagate through async tasks?]

**Example Logs**:
```json
{
  "timestamp": "2024-01-15T12:00:00Z",
  "level": "INFO",
  "message": "Segment refresh completed",
  "request_id": "req_abc123",
  "segment_id": "seg_xyz",
  "duration_ms": 350
}
```

---

## Testing Strategy

**Test Coverage**: [X%]

**Types of Tests Added**:
1. **Unit Tests**: [Count]
   - [Key business logic tested]

2. **Integration Tests**: [Count]
   - [API endpoints tested]

3. **Performance Tests**: [Count]
   - [Query optimization verified]

**How to Run Tests**:
```bash
# All tests
pytest

# Specific module
pytest cdp/tests/test_segment_engine.py

# With coverage
pytest --cov=cdp --cov-report=html
```

---

## What I'd Do With More Time

### Immediate Next Steps (1-2 hours)
1. [Task 1]
2. [Task 2]

### Medium Term (1 week)
1. [Feature 1]
2. [Feature 2]

### Long Term (1 month)
1. [Architecture improvement 1]
2. [Scaling strategy 2]

---

## Trade-offs and Decisions

### Decision 1: [Title]
**Context**: [What was the problem?]  
**Options Considered**:
1. Option A: [Pros/Cons]
2. Option B: [Pros/Cons]

**Decision**: [Chose Option X]  
**Rationale**: [Why?]

### Decision 2: [Title]
...

---

## Setup and Deployment

### Local Development
```bash
# Setup
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Database
docker-compose up -d postgres redis
python manage.py migrate
python manage.py loaddata fixtures/*.json

# Run
python manage.py runserver
celery -A config worker -l info
```

### Docker
```bash
docker-compose up
docker-compose exec api python manage.py migrate
docker-compose exec api python manage.py loaddata fixtures/*.json
```

### Testing My Changes
```bash
# Run specific test
pytest cdp/tests/test_segment_engine.py::TestSegmentEngine::test_time_window_days -v

# Run all tests
pytest
```

---

## Code Quality

**Linting**:
```bash
ruff check .    # No errors
mypy .          # Type checking passed
```

**Test Coverage**:
```bash
pytest --cov=cdp --cov-report=html
# Coverage: [X%]
```

---

## Questions and Clarifications

### Question 1: [Topic]
**Context**: [What was unclear?]  
**Assumption**: [What I assumed]  
**Alternative**: [What I'd do differently if clarified]

---

## Acknowledgments

- [Any resources or documentation used]
- [Any assumptions made about requirements]

---

## Contact

**Email**: [your.email@example.com]  
**GitHub**: [github.com/yourusername]  
**LinkedIn**: [linkedin.com/in/yourprofile]

---

Thank you for the opportunity to work on this assessment! I'm excited to discuss my solutions and learn more about the team's approach to these challenges.

