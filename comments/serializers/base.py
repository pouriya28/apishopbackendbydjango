# comments/serializers/base
from imaplib import Commands

from rest_framework import serializers


class BaseCommentSerializer(serializers.ModelSerializer):
    """پایه برای متدهای کمکی"""

    def get_client_ip(self, request):
        x_forwarded_for = request.META.get("HTTP_X_FORWARDED_FOR")
        if x_forwarded_for:
            ip = x_forwarded_for.split(",")[0]
        else:
            ip = request.META.get("REMOTE_ADDR")
        return ip
