from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, permissions, generics
from .models import TicketBooking, TicketCancel, Payment, BusDetails, BusCapacity
from .serializers import TicketBookingSerializer, TicketCancelSerializer, PaymentSerializer
from django.shortcuts import get_object_or_404
from django.http import JsonResponse
from .models import Fare, Stations



# TicketBooking Views
class TicketBookingCreateView(generics.CreateAPIView):
    queryset = TicketBooking.objects.all()
    serializer_class = TicketBookingSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        bookings = TicketBooking.objects.all()
        serializer = TicketBookingSerializer(bookings, many=True)
        return Response(serializer.data)

    def post(self, request):
        serializer = TicketBookingSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class TicketBookingDetailView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self, pk):
        return get_object_or_404(TicketBooking, pk=pk)

    def get(self, request, pk):
        booking = self.get_object(pk)
        serializer = TicketBookingSerializer(booking)
        return Response(serializer.data)

    def put(self, request, pk):
        booking = self.get_object(pk)
        serializer = TicketBookingSerializer(booking, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, pk):
        booking = self.get_object(pk)
        booking.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


# TicketCancel Views
class TicketCancelView(generics.CreateAPIView):
    queryset = TicketCancel.objects.all()
    serializer_class = TicketCancelSerializer

    def get(self, request):
        cancellations = TicketCancel.objects.all()
        serializer = TicketCancelSerializer(cancellations, many=True)
        return Response(serializer.data)

    def post(self, request):
        serializer = TicketCancelSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class TicketCancelDetailView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self, pk):
        return get_object_or_404(TicketCancel, pk=pk)

    def get(self, request, pk):
        cancel = self.get_object(pk)
        serializer = TicketCancelSerializer(cancel)
        return Response(serializer.data)

    def put(self, request, pk):
        cancel = self.get_object(pk)
        serializer = TicketCancelSerializer(cancel, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, pk):
        cancel = self.get_object(pk)
        cancel.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


# Payment Views
class PaymentView(generics.ListCreateAPIView):
    queryset = Payment.objects.all()
    serializer_class = PaymentSerializer

    def get(self, request):
        payments = Payment.objects.all()
        serializer = PaymentSerializer(payments, many=True)
        return Response(serializer.data)

    def post(self, request):
        serializer = PaymentSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class PaymentDetailView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self, pk):
        return get_object_or_404(Payment, pk=pk)

    def get(self, request, pk):
        payment = self.get_object(pk)
        serializer = PaymentSerializer(payment)
        return Response(serializer.data)

    def put(self, request, pk):
        payment = self.get_object(pk)
        serializer = PaymentSerializer(payment, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, pk):
        payment = self.get_object(pk)
        payment.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

def available_buses(request, route_id):
    try:
        # Get buses on the given route
        buses = BusDetails.objects.filter(route_number=route_id)
        response_data = []

        for bus in buses:
            # Get latest capacity record for each bus
            capacity_record = BusCapacity.objects.filter(bus=bus).order_by('-updated_at').first()
            available_capacity = capacity_record.available_capacity if capacity_record else bus.capacity

            response_data.append({
                'bus_number': bus.bus_number,
                'route_number': bus.route_number,
                'available_capacity': available_capacity,
            })

        return JsonResponse({'buses': response_data}, status=200)

    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


def fares(request, source_station_id, destination_station_id):
    try:
        source = Stations.objects.get(id=source_station_id)
        destination = Stations.objects.get(id=destination_station_id)

        # For example, calculate a dummy distance (you can replace this with real logic)
        distance = abs(source.id - destination.id) * 10  # placeholder distance logic

        # Get the closest fare matching the distance
        fare_obj = Fare.objects.filter(distance__gte=distance).order_by('distance').first()

        if fare_obj:
            return JsonResponse({
                'source': source.station_name,
                'destination': destination.station_name,
                'estimated_distance': distance,
                'price': float(fare_obj.price)
            }, status=200)
        else:
            return JsonResponse({'error': 'No fare found for this distance.'}, status=404)

    except Stations.DoesNotExist:
        return JsonResponse({'error': 'One or both station IDs are invalid.'}, status=400)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)