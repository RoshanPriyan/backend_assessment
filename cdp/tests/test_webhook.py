"""
Tests for webhook event ingestion API.

TODO for candidates: Complete these tests and add more edge cases.
"""
import pytest
from django.urls import reverse
from rest_framework import status
from cdp.domains.models import Event, TrackingUser


@pytest.mark.django_db
class TestEventIngest:
    """Tests for POST /api/webhook/events/"""
    
    def test_ingest_single_event_success(self, client, account, tracking_user):
        """
        Test ingesting a single event successfully.
        
        TODO: Verify event is created with correct data.
        """
        url = reverse('event-ingest')
        payload = {
            'api_key': account.api_key,
            'events': [
                {
                    'event_type': 'page_view',
                    'user_id': tracking_user.external_id,
                    'timestamp': '2024-01-15T12:00:00Z',
                    'properties': {
                        'page': '/home',
                        'referrer': 'google.com'
                    }
                }
            ]
        }
        
        response = client.post(url, payload, content_type='application/json')
        
        assert response.status_code == status.HTTP_200_OK
        assert response.data['processed'] == 1
        assert response.data['failed'] == 0
        
        # TODO: Verify event was created in database
        # assert Event.objects.filter(account=account).count() == 1
    
    def test_ingest_with_invalid_api_key(self, client):
        """
        Test that invalid API key returns 401.
        
        TODO: Complete this test.
        """
        url = reverse('event-ingest')
        payload = {
            'api_key': 'invalid_key',
            'events': [{'event_type': 'test'}]
        }
        
        response = client.post(url, payload, content_type='application/json')
        
        # TODO: Add assertions
        pass
    
    def test_deduplication_with_idempotency_key(self, client, account, tracking_user):
        """
        Test that events with same idempotency_key are deduplicated.
        
        TODO for candidates: Implement deduplication test.
        This is a CRITICAL feature to prevent duplicate events.
        """
        # TODO: Send same event twice with same idempotency_key
        # TODO: Verify only one event is created
        pass
    
    def test_batch_event_ingestion(self, client, account):
        """
        Test ingesting multiple events in one request.
        
        TODO: Test batch processing efficiency.
        """
        pass
    
    def test_missing_required_fields(self, client, account):
        """
        Test validation of required fields.
        
        TODO: Test various missing field scenarios.
        """
        pass


@pytest.mark.django_db
class TestEventStats:
    """Tests for GET /api/webhook/events/stats/"""
    
    def test_get_event_stats(self, client, account, create_events_bulk):
        """
        Test retrieving event statistics.
        
        TODO for candidates: This view has N+1 query problems!
        Add a test that counts queries and proves optimization.
        """
        # Create some events
        create_events_bulk(count=10)
        
        url = reverse('event-stats')
        response = client.get(url, {'api_key': account.api_key})
        
        assert response.status_code == status.HTTP_200_OK
        
        # TODO: Add query count assertion to prove N+1 is fixed
        # Use django-silk or pytest-django's assertNumQueries
    
    def test_multi_tenant_isolation(self, client, account, another_account, create_event):
        """
        Test that stats only show events for the authenticated account.
        
        TODO for candidates: Critical security test!
        Ensure account A cannot see account B's data.
        """
        # Create event for account A
        event_a = create_event(account=account)
        
        # Create event for account B
        # TODO: Create event for another_account
        
        # Request stats for account A
        url = reverse('event-stats')
        response = client.get(url, {'api_key': account.api_key})
        
        # TODO: Verify only account A's events are returned
        pass

