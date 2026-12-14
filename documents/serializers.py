"""OpenAPI serializers for document endpoints."""

from rest_framework import serializers


class DocumentSerializer(serializers.Serializer):
    id = serializers.CharField()
    userId = serializers.CharField()
    fileName = serializers.CharField()
    chunkCount = serializers.IntegerField()
    uploadedAt = serializers.CharField()


class UploadResponseSerializer(serializers.Serializer):
    documentId = serializers.CharField()
    fileName = serializers.CharField()
    chunksStored = serializers.IntegerField()
