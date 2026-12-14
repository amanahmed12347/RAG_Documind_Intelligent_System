"""Request validation for question answering."""

from rest_framework import serializers


class HistoryMessageSerializer(serializers.Serializer):
    role = serializers.CharField(max_length=32)
    content = serializers.CharField(allow_blank=True)


class AskSerializer(serializers.Serializer):
    question = serializers.CharField(allow_blank=False)
    topK = serializers.IntegerField(min_value=1, max_value=20, required=False)
    history = HistoryMessageSerializer(many=True, required=False, default=list)
