from django.urls import path
from . import views

urlpatterns = [
    path('api/book-ticket/', views.TicketBookingCreateView.as_view(), name='book_ticket'),
    path('api/cancel-ticket/', views.TicketCancelView.as_view(), name='cancel_ticket'),
    path('api/process-payment/', views.PaymentView.as_view(), name='process_payment'),
    path('api/available-buses/<str:route_id>/', views.available_buses, name='available_buses'),
    path('api/fares/<int:source_station_id>/<int:destination_station_id>/', views.fares, name='fares'),
]
