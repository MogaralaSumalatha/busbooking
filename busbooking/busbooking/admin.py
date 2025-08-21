from django.contrib import admin
from .models import (
    Stations,
    Fare,
    BusDetails,
    User,
    Customer,
    RouteTable,
    BusCapacity,
    TicketBooking,
    TicketCancel,
    Payment,
)


@admin.register(Stations)
class StationsAdmin(admin.ModelAdmin):
    list_display = ('station_name', 'created_at', 'updated_at')
    search_fields = ('station_name',)


@admin.register(Fare)
class FareAdmin(admin.ModelAdmin):
    list_display = ('distance', 'price', 'created_at', 'updated_at')


@admin.register(BusDetails)
class BusDetailsAdmin(admin.ModelAdmin):
    list_display = ('bus_number', 'route_number', 'capacity', 'created_at', 'updated_at')
    search_fields = ('bus_number', 'route_number')


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ('first_name', 'last_name', 'user_name', 'email_id', 'contact_number', 'created_at', 'updated_at')
    search_fields = ('first_name', 'last_name', 'user_name', 'email_id')


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ('customer_number', 'first_name', 'last_name', 'email_id', 'created_at', 'updated_at')
    search_fields = ('customer_number', 'first_name', 'last_name', 'email_id')


@admin.register(RouteTable)
class RouteTableAdmin(admin.ModelAdmin):
    list_display = ('route_number', 'station', 'created_at', 'updated_at')
    search_fields = ('route_number',)


@admin.register(BusCapacity)
class BusCapacityAdmin(admin.ModelAdmin):
    list_display = ('bus', 'available_capacity', 'created_at', 'updated_at')


@admin.register(TicketBooking)
class TicketBookingAdmin(admin.ModelAdmin):
    list_display = ('customer', 'bus', 'seat_booked', 'fare', 'final_price', 'source_station', 'destination_station', 'created_at')
    search_fields = ('customer__first_name', 'bus__bus_number')


@admin.register(TicketCancel)
class TicketCancelAdmin(admin.ModelAdmin):
    list_display = ('ticket_booking', 'seat_canceled', 'created_at')


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ('customer', 'ticket_booking', 'total_amount_paid', 'payment_mode', 'created_at')
    search_fields = ('customer__first_name', 'payment_mode')
