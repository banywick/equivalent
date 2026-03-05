from rest_framework import viewsets, status, generics
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, BasePermission
from django.db.models import Count
from django.utils import timezone
from datetime import timedelta
from .models import EquivalentData
from .serializers import (
    EquivalentDataSerializer, 
    EquivalentDataCreateSerializer,
    BatchCreateSerializer
)


class APIKeyPermission(BasePermission):
    """Проверка API ключа в заголовке"""
    
    def has_permission(self, request, view):
        api_key = request.headers.get('X-API-Key')
        if not api_key:
            return False
        
        # Получаем список разрешенных ключей из настроек
        from django.conf import settings
        allowed_keys = getattr(settings, 'API_KEYS', [])
        
        return api_key in allowed_keys


class EquivalentDataViewSet(viewsets.ModelViewSet):
    """
    API для работы с эквивалентными данными
    """
    queryset = EquivalentData.objects.all()
    serializer_class = EquivalentDataSerializer
    permission_classes = [APIKeyPermission]
    
    def get_serializer_class(self):
        if self.action == 'create':
            return EquivalentDataCreateSerializer
        return super().get_serializer_class()
    
    def list(self, request, *args, **kwargs):
        """Получение списка данных с фильтрацией"""
        queryset = self.filter_queryset(self.get_queryset())
        
        # Фильтры из query params
        source_id = request.query_params.get('source_id')
        source_model = request.query_params.get('source_model')
        category = request.query_params.get('category')
        is_processed = request.query_params.get('is_processed')
        
        if source_id:
            queryset = queryset.filter(source_id=source_id)
        if source_model:
            queryset = queryset.filter(source_model=source_model)
        if category:
            queryset = queryset.filter(category=category)
        if is_processed is not None:
            queryset = queryset.filter(is_processed=is_processed.lower() == 'true')
        
        # Пагинация
        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['post'])
    def batch(self, request):
        """Пакетное создание записей"""
        serializer = BatchCreateSerializer(data=request.data)
        if serializer.is_valid():
            instances = serializer.save()
            return Response({
                'created': len(instances),
                'message': f'Successfully created {len(instances)} records'
            }, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=True, methods=['post'])
    def process(self, request, pk=None):
        """Отметить запись как обработанную"""
        instance = self.get_object()
        instance.is_processed = True
        instance.processed_at = timezone.now()
        instance.save(update_fields=['is_processed', 'processed_at'])
        return Response({'status': 'processed'})
    
    @action(detail=False, methods=['get'])
    def stats(self, request):
        """Получение статистики"""
        total = EquivalentData.objects.count()
        by_category = dict(
            EquivalentData.objects.values('category')
            .annotate(count=Count('id'))
            .values_list('category', 'count')
        )
        
        # За последние 24 часа
        last_day = timezone.now() - timedelta(days=1)
        recent = EquivalentData.objects.filter(created_at__gte=last_day).count()
        
        return Response({
            'total_records': total,
            'by_category': by_category,
            'last_24h': recent,
            'unprocessed': EquivalentData.objects.filter(is_processed=False).count()
        })