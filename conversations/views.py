"""Conversation API views."""

from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from config.exceptions import BadRequest
from conversations import repository
from conversations.serializers import (
    ConversationCreateSerializer,
    ConversationRenameSerializer,
)


class ConversationListView(APIView):
    serializer_class = ConversationCreateSerializer

    def get(self, request):
        return Response(repository.list_by_user(request.user.email))

    def post(self, request):
        serializer = ConversationCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        title = serializer.validated_data.get("title", "New Chat")
        conversation = repository.create(request.user.email, title)
        return Response(
            repository.serialize(conversation),
            status=status.HTTP_201_CREATED,
        )


class ConversationDetailView(APIView):
    serializer_class = ConversationRenameSerializer

    def patch(self, request, conversation_id):
        conversation = repository.find_by_user_and_id(
            request.user.email, conversation_id
        )
        if not conversation:
            raise BadRequest("Conversation not found")

        serializer = ConversationRenameSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        title = serializer.validated_data.get("title", conversation.get("title"))
        updated = repository.rename(request.user.email, conversation_id, title)
        return Response(repository.serialize(updated))

    def delete(self, request, conversation_id):
        conversation = repository.find_by_user_and_id(
            request.user.email, conversation_id
        )
        if not conversation:
            raise BadRequest("Conversation not found")
        repository.delete(request.user.email, conversation_id)
        return Response(status=status.HTTP_204_NO_CONTENT)
