"""
Webhook API for ingesting tracking events.

This endpoint receives high-volume event data from customer websites.
Must be performant and handle edge cases properly.

KNOWN ISSUES (for candidates to fix):
1. Missing proper schema validation
2. No rate limiting
3. Deduplication logic incomplete
4. Missing proper error handling
5. No request logging/correlation IDs
"""
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.utils import timezone
from django.db import transaction
import uuid
import logging
import structlog
from middleware.request_id import request_id_var
from cdp.domains.models import Account, TrackingUser, Event
from config.celery import sync_task


logger = structlog.get_logger(__name__)


class EventIngestView(APIView):
    """
    POST /api/webhook/events
    
    Accepts tracking events from customer websites.
    
    Expected payload:
    {
        "api_key": "account_api_key",
        "events": [
            {
                "event_type": "page_view",
                "user_id": "user123",
                "anonymous_id": "anon_xyz",
                "timestamp": "2024-01-01T12:00:00Z",
                "properties": {
                    "page": "/home",
                    "referrer": "google.com"
                },
                "idempotency_key": "optional_unique_key"
            }
        ]
    }
    
    TODO for candidates:
    - Add proper request validation (Pydantic schema)
    - Implement complete deduplication logic
    - Add rate limiting per account
    - Handle batch processing efficiently
    - Add structured logging with correlation IDs
    """
    
    def post(self, request):
        # TODO: Add request validation - currently accepts any JSON!
        data = request.data
        logger.info("Event ingestion request received",
            request_id=request_id_var.get(),
            event_count=len(data.get("events", []))
        )
        
        # Basic API key authentication
        api_key = data.get('api_key')
        if not api_key:
            return Response(
                {'error': 'api_key is required'},
                status=status.HTTP_401_UNAUTHORIZED
            )
        
        try:
            account = Account.objects.get(api_key=api_key)
        except Account.DoesNotExist:
            logger.warning("Invalid API key", request_id=request_id_var.get())
            return Response(
                {'error': 'Invalid API key'},
                status=status.HTTP_401_UNAUTHORIZED
            )
        
        # TODO: Add rate limiting here!
        # Mid-level engineers should implement per-account rate limits
        
        events_data = data.get('events', [])
        if not events_data:
            return Response(
                {'error': 'No events provided'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Process events (ISSUE: Not optimized for batch inserts)
        processed_count = 0
        failed_count = 0
        
        for event_data in events_data:
            try:
                # TODO: Validate event schema properly
                event_type = event_data.get('event_type')
                user_id = event_data.get('user_id')
                anonymous_id = event_data.get('anonymous_id')
                
                if not event_type:
                    failed_count += 1
                    continue
                
                # Get or create user
                user = None
                if user_id:
                    user, _ = TrackingUser.objects.get_or_create(
                        account=account,
                        external_id=user_id,
                        defaults={'anonymous_id': anonymous_id}
                    )
                
                # Deduplication (INCOMPLETE IMPLEMENTATION)
                idempotency_key = event_data.get('idempotency_key')
                if idempotency_key:
                    # TODO: This check is inefficient and has race conditions!
                    if Event.objects.filter(
                        account=account,
                        idempotency_key=idempotency_key
                    ).exists():
                        continue  # Skip duplicate
                
                # Create event
                event_timestamp = event_data.get('timestamp')
                if event_timestamp:
                    event_timestamp = timezone.datetime.fromisoformat(
                        event_timestamp.replace('Z', '+00:00')
                    )
                else:
                    event_timestamp = timezone.now()
                
                Event.objects.create(
                    account=account,
                    user=user,
                    event_type=event_type,
                    properties=event_data.get('properties', {}),
                    timestamp=event_timestamp,
                    idempotency_key=idempotency_key
                )
                sync_task.delay(events_data, str(account.id))
                processed_count += 1
                logger.info("Event processed successfully",
                            request_id=request_id_var.get(),
                            event_type=event_type,
                            account_id=str(account.id)
                            )
                
            except Exception as e:
                # TODO: Better error handling and logging
                logger.error("Failed to process event", request_id=request_id_var.get(), error=str(e))
                failed_count += 1
                continue
        
        return Response({
            'success': True,
            'processed': processed_count,
            'failed': failed_count
        })


class EventBatchView(APIView):
    """
    Optimized batch event ingestion (for candidates to implement).
    
    TODO: Implement this using bulk_create for better performance.
    Should handle:
    - Bulk user lookups
    - Bulk event insertion
    - Proper transaction handling
    - Efficient deduplication
    """
    
    def post(self, request):
        return Response(
            {'error': 'Not implemented - TODO for mid-level candidates'},
            status=status.HTTP_501_NOT_IMPLEMENTED
        )


class EventStatsView(APIView):
    """
    Get event statistics for an account.
    
    WARNING: This view has N+1 query problems!
    Candidates should optimize the queries.
    """
    
    def get(self, request):
        api_key = request.query_params.get('api_key')
        if not api_key:
            return Response(
                {'error': 'api_key is required'},
                status=status.HTTP_401_UNAUTHORIZED
            )
        
        try:
            account = Account.objects.get(api_key=api_key)
        except Account.DoesNotExist:
            return Response(
                {'error': 'Invalid API key'},
                status=status.HTTP_401_UNAUTHORIZED
            )
        
        # N+1 QUERY PROBLEM: Each event fetches its user separately!
        # TODO for candidates: Optimize this with select_related
        events = Event.objects.filter(account=account)[:100]
        
        event_stats = []
        for event in events:
            event_stats.append({
                'event_type': event.event_type,
                'user_id': event.user.external_id if event.user else None,  # N+1!
                'timestamp': event.timestamp.isoformat(),
            })
        
        return Response({
            'total_events': Event.objects.filter(account=account).count(),
            'recent_events': event_stats
        })

