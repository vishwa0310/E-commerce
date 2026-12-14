from rest_framework import viewsets

from .models import Address
from .serializers import AddressSerializer


class AddressViewSet(viewsets.ModelViewSet):
    serializer_class = AddressSerializer

    def get_queryset(self):  # a user can only ever see their OWN addresses
        return Address.objects.filter(user=self.request.user)

    def _fix_default(self, address):
        if address.is_default:
            Address.objects.filter(user=self.request.user).exclude(pk=address.pk).update(is_default=False)

    def perform_create(self, serializer):
        first = not Address.objects.filter(user=self.request.user).exists()
        address = serializer.save(user=self.request.user, is_default=first or serializer.validated_data.get("is_default", False))
        self._fix_default(address)

    def perform_update(self, serializer):
        self._fix_default(serializer.save())
