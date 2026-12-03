"""
View for uploading vehicle images to Cloudinary.
"""

from __future__ import annotations

from drf_spectacular.utils import OpenApiResponse, extend_schema
from rest_framework import status
from rest_framework.parsers import FormParser, MultiPartParser
from rest_framework.permissions import IsAuthenticated
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.core.exceptions import BusinessAPIException
from apps.core.serializers import ErrorEnvelopeSerializer
from apps.parking.services.upload import process_uploaded_image, save_processed_image


class VehicleImageUploadView(APIView):
    """Upload a vehicle photo and return its secure Cloudinary URL."""

    permission_classes = [IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser]

    @extend_schema(
        tags=["Vehicles"],
        summary="Tải lên ảnh phương tiện",
        description="Nhận tệp hình ảnh qua multipart/form-data (field `image`), kiểm tra an toàn và tải lên Cloudinary.",
        request={
            "multipart/form-data": {
                "type": "object",
                "properties": {
                    "image": {"type": "string", "format": "binary"},
                },
                "required": ["image"],
            }
        },
        responses={
            200: OpenApiResponse(
                description="Tải ảnh lên thành công",
                response={
                    "type": "object",
                    "properties": {"image_url": {"type": "string", "format": "uri"}},
                },
            ),
            400: ErrorEnvelopeSerializer,
            502: ErrorEnvelopeSerializer,
        },
    )
    def post(self, request: Request) -> Response:
        image_file = request.FILES.get("image")
        if image_file is None:
            raise BusinessAPIException(
                code="VEHICLE_IMAGE_REQUIRED",
                message="Vui lòng chọn tệp hình ảnh để tải lên.",
                status_code=status.HTTP_400_BAD_REQUEST,
            )

        processed = process_uploaded_image(image_file)
        _, secure_url = save_processed_image(processed, folder_prefix="vehicles")
        return Response({"image_url": secure_url}, status=status.HTTP_200_OK)
