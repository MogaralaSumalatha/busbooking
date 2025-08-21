from django.db import models, transaction
from rest_framework.exceptions import ValidationError
from .utils import deduct_bus_capacity, restore_bus_capacity, pick_fare_for_booking


class Stations(models.Model):
    station_name = models.CharField(max_length=100, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        app_label = 'busbooking'  # Explicitly specifying the app label

    def __str__(self):
        return self.station_name


class Fare(models.Model):
    distance = models.DecimalField(max_digits=6, decimal_places=2)
    price = models.DecimalField(max_digits=6, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        app_label = 'busbooking'

    def __str__(self):
        return f"Fare for {self.distance}km = {self.price}"


class BusDetails(models.Model):
    bus_number = models.CharField(max_length=50, unique=True)
    route_number = models.CharField(max_length=50, null=True, blank=True)
    capacity = models.PositiveIntegerField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        app_label = 'busbooking'

    def __str__(self):
        return f"Bus {self.bus_number}"


class User(models.Model):
    first_name = models.CharField(max_length=50)
    last_name = models.CharField(max_length=50)
    contact_number = models.CharField(max_length=20)
    email_id = models.EmailField(unique=True)
    user_name = models.CharField(max_length=50, unique=True)
    password = models.CharField(max_length=128)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        app_label = 'busbooking'

    def __str__(self):
        return f"{self.first_name} {self.last_name}"


class Customer(models.Model):
    customer_number = models.CharField(max_length=50)
    first_name = models.CharField(max_length=50)
    last_name = models.CharField(max_length=50)
    contact_number = models.CharField(max_length=20)
    email_id = models.EmailField(unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        app_label = 'busbooking'

    def __str__(self):
        return f"{self.first_name} {self.last_name}"


class RouteTable(models.Model):
    route_number = models.CharField(max_length=50)
    station = models.ForeignKey(Stations, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        app_label = 'busbooking'

    def __str__(self):
        return f"Route {self.route_number} includes station {self.station}"


class BusCapacity(models.Model):
    bus = models.ForeignKey(BusDetails, on_delete=models.CASCADE, related_name='capacity_records')
    available_capacity = models.PositiveIntegerField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        app_label = 'busbooking'

    def clean(self):
        if self.available_capacity < 0:
            raise ValidationError("Available capacity cannot be negative.")
        if self.bus and self.available_capacity > self.bus.capacity:
            raise ValidationError("Available capacity cannot exceed the bus's total capacity.")

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Bus {self.bus.bus_number} capacity {self.available_capacity}"


class TicketBooking(models.Model):
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE)
    bus = models.ForeignKey(BusDetails, on_delete=models.CASCADE)
    seat_booked = models.PositiveIntegerField()
    fare = models.ForeignKey(Fare, on_delete=models.SET_NULL, null=True, blank=True)
    final_price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    source_station = models.ForeignKey(Stations, on_delete=models.CASCADE, related_name='bookings_as_source', null=True, blank=True)
    destination_station = models.ForeignKey(Stations, on_delete=models.CASCADE, related_name='bookings_as_destination', null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        app_label = 'busbooking'

    def save(self, *args, **kwargs):
        is_new = self.pk is None
        if is_new:
            deduct_bus_capacity(self.bus, self.seat_booked)
            if not self.fare:
                selected_fare = pick_fare_for_booking(self)
                if selected_fare:
                    self.fare = selected_fare
            if self.fare and not self.final_price:
                self.final_price = self.fare.price * self.seat_booked
        super().save(*args, **kwargs)


class TicketCancel(models.Model):
    ticket_booking = models.ForeignKey(TicketBooking, on_delete=models.CASCADE)
    seat_canceled = models.PositiveIntegerField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        app_label = 'busbooking'

    def save(self, *args, **kwargs):
        is_new = self.pk is None
        if is_new:
            booking = self.ticket_booking
            restore_bus_capacity(booking.bus, self.seat_canceled)
        super().save(*args, **kwargs)


class Payment(models.Model):
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE)
    ticket_booking = models.ForeignKey(TicketBooking, on_delete=models.CASCADE)
    total_amount_paid = models.DecimalField(max_digits=7, decimal_places=2)
    payment_mode = models.CharField(max_length=50)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        app_label = 'busbooking'

    def __str__(self):
        return f"Payment of {self.total_amount_paid} by {self.customer}"
