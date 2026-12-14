"""Question answering API views."""

import json

from django.http import StreamingHttpResponse
from rest_framework.response import Response
from rest_framework.views import APIView

from chat.serializers import AskSerializer
from chat.services import qa


def _sse_event(payload):
    return f"data: {payload}\n\n"


def _event_stream(data, user_id):
    try:
        for event in qa.answer_stream(data, user_id):
            yield _sse_event(event)
    except Exception as exc:
        yield _sse_event(
            json.dumps({"content": f"[Error: {exc}]", "sources": None})
        )
        yield _sse_event("[DONE]")


class AskView(APIView):
    serializer_class = AskSerializer

    def post(self, request):
        serializer = AskSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        return Response(qa.answer(serializer.validated_data, request.user.email))


class AskStreamView(APIView):
    serializer_class = AskSerializer

    def post(self, request):
        serializer = AskSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        response = StreamingHttpResponse(
            _event_stream(serializer.validated_data, request.user.email),
            content_type="text/event-stream",
        )
        response["Cache-Control"] = "no-cache"
        response["X-Accel-Buffering"] = "no"
        return response
