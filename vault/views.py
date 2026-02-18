from drf_spectacular.types import OpenApiTypes
from rest_framework import viewsets, permissions, status, throttling
from .models import SecureNote
from .serializers import NoteSerializer, RegisterSerializer
from drf_spectacular.utils import extend_schema, OpenApiParameter, OpenApiResponse
from rest_framework.views import APIView
from rest_framework.response import Response

@extend_schema(
    tags=['Vault'],
    description='مدیریت امن یادداشت‌های شخصی',
parameters=[
        OpenApiParameter(
            name='id',
            type=OpenApiTypes.INT,
            location=OpenApiParameter.PATH,
            description='شناسه عددی یادداشت',
        )
    ]
)
class SecureNoteViewSet(viewsets.ModelViewSet):
    serializer_class = NoteSerializer
    permission_classes = [permissions.IsAuthenticated]

    @extend_schema(summary='لیست یادداشت‌های کاربر')
    def get_queryset(self):
        # user sees only his owN notes
        return SecureNote.objects.filter(user=self.request.user)

    @extend_schema(summary='لیست یادداشت‌های کاربر')
    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)

    @extend_schema(summary='دریافت جزئیات یادداشت')
    def retrieve(self, request, *args, **kwargs):
        return super().retrieve(request, *args, **kwargs)

    @extend_schema(summary='ایجاد یادداشت جدید')
    def create(self, request, *args, **kwargs):
        return super().create(request, *args, **kwargs)

    @extend_schema(summary='بروزرسانی یادداشت')
    def update(self, request, *args, **kwargs):
        return super().update(request, *args, **kwargs)

    @extend_schema(summary='حذف یادداشت')
    def destroy(self, request, *args, **kwargs):
        return super().destroy(request, *args, **kwargs)

    @extend_schema(summary='ایجاد یادداشت جدید')
    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

@extend_schema(
    tags=['Auth'],
    description='ثبت‌نام کاربر جدید در سیستم'
)
class RegisterView(APIView):
    permission_classes = [permissions.AllowAny]
    throttle_classes = [throttling.AnonRateThrottle]

    @extend_schema(
        summary='ثبت‌نام کاربر جدید',
        request=RegisterSerializer,
        responses={
            201: OpenApiResponse(description='کاربر با موفقیت ساخته شد'),
            400: OpenApiResponse(description='خطا در اعتبارسنجی داده‌ها'),
            429: OpenApiResponse(description='تعداد درخواست‌ها بیش از حد مجاز است'),
        }
    )
    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            return Response({
                'message': 'کاربر با موفقیت ساخته شد',
                'username': user.username
            }, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)