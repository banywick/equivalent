from rest_framework import serializers
from .models import EquivalentData

class EquivalentDataSerializer(serializers.ModelSerializer):
    class Meta:
        model = EquivalentData
        fields = '__all__'
        read_only_fields = ['id', 'created_at']


class EquivalentDataCreateSerializer(serializers.Serializer):
    source_id = serializers.CharField(max_length=255)
    source_model = serializers.CharField(max_length=100)
    source_app = serializers.CharField(max_length=100, default='main', required=False)
    category = serializers.ChoiceField(choices=EquivalentData.CATEGORY_CHOICES)
    priority = serializers.ChoiceField(choices=EquivalentData.PRIORITY_CHOICES, required=False, default='medium')
    payload = serializers.JSONField()
    metadata = serializers.JSONField(required=False, default=dict)
    tags = serializers.JSONField(required=False, default=list)
    source_created_at = serializers.DateTimeField(required=False, allow_null=True)

    def create(self, validated_data):
        return EquivalentData.objects.create(**validated_data)


class BatchCreateSerializer(serializers.Serializer):
    items = EquivalentDataCreateSerializer(many=True)
    
    def create(self, validated_data):
        items = [EquivalentData(**item) for item in validated_data['items']]
        return EquivalentData.objects.bulk_create(items)