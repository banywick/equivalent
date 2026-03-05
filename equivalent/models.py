from django.db import models
from django.utils import timezone

class EquivalentData(models.Model):
    """
    Модель для хранения эквивалентных данных
    """
    CATEGORY_CHOICES = [
        ('user_action', 'Действие пользователя'),
        ('system_event', 'Системное событие'),
        ('document', 'Документ'),
        ('metric', 'Метрика'),
        ('audit', 'Аудит'),
        ('custom', 'Пользовательское'),
    ]

    PRIORITY_CHOICES = [
        ('low', 'Низкий'),
        ('medium', 'Средний'),
        ('high', 'Высокий'),
        ('critical', 'Критический'),
    ]

    # Идентификация источника
    source_id = models.CharField(max_length=255, db_index=True)
    source_model = models.CharField(max_length=100, db_index=True)
    source_app = models.CharField(max_length=100, db_index=True, default='main')
    
    # Классификация
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES, db_index=True)
    priority = models.CharField(max_length=20, choices=PRIORITY_CHOICES, default='medium')
    
    # Данные
    payload = models.JSONField()
    metadata = models.JSONField(default=dict)
    tags = models.JSONField(default=list)  # Храним как JSON массив
    
    # Временные метки
    created_at = models.DateTimeField(default=timezone.now, db_index=True)
    source_created_at = models.DateTimeField(null=True, blank=True)
    
    # Статус
    is_processed = models.BooleanField(default=False, db_index=True)
    processed_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        db_table = 'equivalent_data'
        indexes = [
            models.Index(fields=['source_id', 'source_model']),
            models.Index(fields=['-created_at']),
            models.Index(fields=['category', 'is_processed']),
        ]
        ordering = ['-created_at']