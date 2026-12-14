"""Document management and upload API views."""

from rest_framework import status
from rest_framework.parsers import FormParser, MultiPartParser
from rest_framework.response import Response
from rest_framework.views import APIView

from config.exceptions import BadRequest
from documents import repository
from documents.serializers import DocumentSerializer, UploadResponseSerializer
from documents.services import ingestion


class DocumentListView(APIView):
    serializer_class = DocumentSerializer

    def get(self, request):
        return Response(repository.list_by_user(request.user.email))


class DocumentDetailView(APIView):
    serializer_class = DocumentSerializer

    def delete(self, request, document_id):
        ingestion.delete_document(request.user.email, document_id)
        return Response(status=status.HTTP_204_NO_CONTENT)


class UploadView(APIView):
    parser_classes = [MultiPartParser, FormParser]
    serializer_class = UploadResponseSerializer

    def post(self, request):
        uploaded_file = request.FILES.get("file")
        if uploaded_file is None:
            raise BadRequest("File is required.")
        return Response(ingestion.ingest(uploaded_file, request.user.email))


class MultiUploadView(APIView):
    parser_classes = [MultiPartParser, FormParser]
    serializer_class = UploadResponseSerializer

    def post(self, request):
        uploaded_files = request.FILES.getlist("files")
        if not uploaded_files:
            raise BadRequest("Files are required.")
        results = [
            ingestion.ingest(uploaded_file, request.user.email)
            for uploaded_file in uploaded_files
        ]
        return Response(results)
