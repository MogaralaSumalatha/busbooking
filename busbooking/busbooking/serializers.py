from rest_framework import serializers
from .models import TicketBooking, TicketCancel, Payment


class TicketBookingSerializer(serializers.ModelSerializer):
    class Meta:
        model = TicketBooking
        fields = '__all__'  # or list specific fields

class TicketCancelSerializer(serializers.ModelSerializer):
    class Meta:
        model = TicketCancel
        fields = '__all__'


class PaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Payment
        fields = '__all__'