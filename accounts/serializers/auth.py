from rest_framework import serializers


class RequestOTPSerializer(serializers.Serializer):
    email = serializers.EmailField(required=False)
    phone = serializers.CharField(required=False)

    def validate(self, attrs):
        email = attrs.get("email")
        phone = attrs.get("phone")

        if not email and not phone:
            raise serializers.ValidationError("Either email or phone must be provided.")

        if email and phone:
            raise serializers.ValidationError(
                "Provide either email or phone, not both."
            )

        if phone:
            attrs["phone"] = phone.strip().replace(" ", "")

        return attrs


class VerifyOTPSerializer(serializers.Serializer):
    email = serializers.EmailField(required=False)
    phone = serializers.CharField(required=False)
    code = serializers.CharField(min_length=4, max_length=6)

    def validate(self, attrs):
        email = attrs.get("email")
        phone = attrs.get("phone")

        if not email and not phone:
            raise serializers.ValidationError("Either email or phone must be provided.")

        if email and phone:
            raise serializers.ValidationError(
                "Provide either email or phone, not both."
            )

        if phone:
            attrs["phone"] = phone.strip().replace(" ", "")

        return attrs
