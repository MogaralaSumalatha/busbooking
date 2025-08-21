# busbooking/utils.py

def deduct_bus_capacity(bus, seats_to_deduct):
    """
    Deducts the bus capacity when a booking is made.
    """
    from .models import BusCapacity  # Delayed import inside the function

    bus_capacity = BusCapacity.objects.filter(bus=bus).first()

    if not bus_capacity:
        raise ValueError(f"No bus capacity record found for bus {bus.bus_number}")

    if bus_capacity.available_capacity < seats_to_deduct:
        raise ValueError(f"Not enough seats available on bus {bus.bus_number}.")

    # Deduct the seats from available capacity
    bus_capacity.available_capacity -= seats_to_deduct
    bus_capacity.save()


def restore_bus_capacity(bus, seats_to_restore):
    """
    Restores the bus capacity when a booking is canceled.
    """
    from .models import BusCapacity  # Delayed import inside the function

    bus_capacity = BusCapacity.objects.filter(bus=bus).first()

    if not bus_capacity:
        raise ValueError(f"No bus capacity record found for bus {bus.bus_number}")

    if bus_capacity.available_capacity + seats_to_restore > bus.capacity:
        raise ValueError(f"Restoring {seats_to_restore} seats exceeds the total capacity of bus {bus.bus_number}.")

    # Restore the seats to available capacity
    bus_capacity.available_capacity += seats_to_restore
    bus_capacity.save()


def pick_fare_for_booking(booking):
    """
    Selects the appropriate fare for the booking based on the source and destination stations.
    """
    from .models import Fare  # Delayed import inside the function

    # Get the distance between source and destination stations (in kilometers)
    distance = calculate_distance(booking.source_station, booking.destination_station)

    # Find the fare based on the distance
    fare = Fare.objects.filter(distance__gte=distance).order_by('distance').first()

    if not fare:
        raise ValueError(
            f"No fare found for the distance between {booking.source_station} and {booking.destination_station}")

    return fare


def calculate_distance(source_station, destination_station):
    """
    Calculate the distance between two stations. This function can be replaced with more complex logic if needed.
    """
    # For now, we assume a placeholder distance calculation. Replace it with actual logic as needed.
    return 100.0  # Just a placeholder for the distance in kilometers
