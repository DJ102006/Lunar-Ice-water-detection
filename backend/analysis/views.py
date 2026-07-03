from pathlib import Path
from uuid import uuid4

from django.conf import settings
from django.core.files.storage import FileSystemStorage
from rest_framework import status
from rest_framework.parsers import FormParser, MultiPartParser
from rest_framework.response import Response
from rest_framework.views import APIView

from analysis.serializers import LunarImageAnalysisSerializer
from analysis.services.image_processor import analyze_lunar_image


class AnalyzeLunarImageView(APIView):
    parser_classes = [MultiPartParser, FormParser]

    def post(self, request):
        serializer = LunarImageAnalysisSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        uploaded_image = serializer.validated_data["image"]
        region = serializer.validated_data.get("region", "unknown")

        upload_storage = FileSystemStorage(location=settings.MEDIA_ROOT / "uploads")
        result_storage = FileSystemStorage(location=settings.MEDIA_ROOT / "results")

        upload_extension = Path(uploaded_image.name).suffix.lower() or ".png"
        upload_name = upload_storage.save(f"{uuid4()}{upload_extension}", uploaded_image)
        input_path = Path(upload_storage.path(upload_name))

        output_name = f"{input_path.stem}_annotated.png"
        output_path = Path(result_storage.location) / output_name

        try:
            result = analyze_lunar_image(input_path, output_path, region=region)
        except ValueError as exc:
            return Response({"error": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
        except RuntimeError as exc:
            return Response({"error": str(exc)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

        original_url = request.build_absolute_uri(settings.MEDIA_URL + f"uploads/{upload_name}")
        annotated_url = request.build_absolute_uri(settings.MEDIA_URL + f"results/{output_name}")

        return Response(
            {
                "status": "success",
                "region": region,
                "confidence": result["confidence"],
                "original_image_url": original_url,
                "annotated_image_url": annotated_url,
                "detected_regions": result["detected_regions"],
            }
        )
