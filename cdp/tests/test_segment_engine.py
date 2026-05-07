"""
Tests for segment engine and audience computation.

TODO for candidates: These tests are stubs. Complete them to verify your implementation.
"""
import pytest
from django.utils import timezone
from datetime import timedelta

from cdp.audience.engine import SegmentEngine, refresh_segment
from cdp.domains.models import Segment, SegmentMembership


@pytest.mark.django_db
class TestSegmentEngine:
    """Tests for SegmentEngine class."""
    
    def test_time_window_days(self, account, tracking_user, create_events_bulk):
        # Create old purchases (35 days ago)
        create_events_bulk(count=5, event_type='purchase', days_ago=35)

        # Create recent purchases (10 days ago)
        create_events_bulk(count=3, event_type='purchase', days_ago=10)

        # Segment: purchases in last 30 days
        segment = Segment.objects.create(
            account=account,
            name="Recent Purchasers",
            filters={
                "rules": [
                    {
                        "type": "event",
                        "event_type": "purchase",
                        "timeframe": {"value": 30, "unit": "days"},
                        "operator": "exists"
                    }
                ],
                "logic": "AND"
            }
        )

        engine = SegmentEngine(segment)
        user_ids = engine.compute_membership()

        assert str(tracking_user.id) in user_ids


    def test_count_operator_greater_than(self, account, tracking_user, create_events_bulk):
        # Create 5 purchases
        create_events_bulk(count=5, event_type='purchase', days_ago=10)

        segment = Segment.objects.create(
            account=account,
            name="High Value Users",
            filters={
                "rules": [
                    {
                        "type": "event",
                        "event_type": "purchase",
                        "timeframe": {"value": 90, "unit": "days"},
                        "operator": "count",
                        "count": {"operator": ">=", "value": 3}
                    }
                ],
                "logic": "AND"
            }
        )

        engine = SegmentEngine(segment)
        user_ids = engine.compute_membership()

        assert str(tracking_user.id) in user_ids


    def test_not_exists_operator(self, account, tracking_user, create_event):
        # Create product view (no purchase)
        create_event(event_type='product_view')

        segment = Segment.objects.create(
            account=account,
            name="Non-Purchasers",
            filters={
                "rules": [
                    {
                        "type": "event",
                        "event_type": "purchase",
                        "timeframe": {"value": 30, "unit": "days"},
                        "operator": "not_exists"
                    }
                ],
                "logic": "AND"
            }
        )

        engine = SegmentEngine(segment)
        user_ids = engine.compute_membership()

        assert str(tracking_user.id) in user_ids


    def test_event_property_filtering(self, account, tracking_user, create_event):
        # High-value purchase
        create_event(
            event_type='purchase',
            properties={'amount': 150.00, 'currency': 'USD'}
        )

        # Low-value purchase
        create_event(
            event_type='purchase',
            properties={'amount': 50.00, 'currency': 'USD'}
        )

        segment = Segment.objects.create(
            account=account,
            name="High Value Purchasers",
            filters={
                "rules": [
                    {
                        "type": "event",
                        "event_type": "purchase",
                        "timeframe": {"value": 30, "unit": "days"},
                        "operator": "exists",
                        "properties": {
                            "amount": {"operator": ">", "value": 100}
                        }
                    }
                ],
                "logic": "AND"
            }
        )

        engine = SegmentEngine(segment)
        user_ids = engine.compute_membership()

        assert tracking_user.id in user_ids


    def test_and_logic_multiple_rules(self, account, tracking_user, create_event):
        create_event(event_type='purchase')
        create_event(event_type='newsletter_signup')

        segment = Segment.objects.create(
            account=account,
            name="AND Test",
            filters={
                "rules": [
                    {"type": "event", "event_type": "purchase", "operator": "exists"},
                    {"type": "event", "event_type": "newsletter_signup", "operator": "exists"}
                ],
                "logic": "AND"
            }
        )

        engine = SegmentEngine(segment)
        user_ids = engine.compute_membership()

        assert str(tracking_user.id) in user_ids


    def test_or_logic_multiple_rules(self, account, tracking_user, create_event):
        create_event(event_type='purchase')

        segment = Segment.objects.create(
            account=account,
            name="OR Test",
            filters={
                "rules": [
                    {"type": "event", "event_type": "purchase", "operator": "exists"},
                    {"type": "event", "event_type": "newsletter_signup", "operator": "exists"}
                ],
                "logic": "OR"
            }
        )

        engine = SegmentEngine(segment)
        user_ids = engine.compute_membership()

        assert str(tracking_user.id) in user_ids


    def test_sync_membership(self, account, tracking_user, segment):
        engine = SegmentEngine(segment)

        user_ids = {str(tracking_user.id)}
        results = engine.sync_membership(user_ids)

        assert results['added'] == 1
        assert results['removed'] == 0

        assert SegmentMembership.objects.filter(
            segment=segment,
            user=tracking_user
        ).exists()


@pytest.mark.django_db
class TestRefreshSegment:
    """Tests for refresh_segment function (used by Celery tasks)."""
    
    def test_refresh_segment_success(self, segment, tracking_user, create_events_bulk):
        """
        Test successful segment refresh.
        
        TODO: Verify segment membership updated.
        """
        create_events_bulk(count=5, event_type='purchase', days_ago=10)
        
        result = refresh_segment(str(segment.id))
        
        assert result['status'] == 'success'
        # TODO: Verify membership count updated
    
    def test_refresh_inactive_segment(self, segment):
        """
        Test that inactive segments are skipped.
        
        TODO: Verify skipped status.
        """
        segment.is_active = False
        segment.save()
        
        result = refresh_segment(str(segment.id))
        
        # TODO: Assert skipped
        pass

