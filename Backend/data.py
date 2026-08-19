try:
    from .models import Property
except ImportError:
    from models import Property


properties = [
    Property(id=1, title="Modern 3 Bedroom Apartment", location="Lekki", property_type="Apartment", bedrooms=3, bathrooms=3, price=45_000_000, description="Modern apartment in a secure residential development."),
    Property(id=2, title="Luxury 3 Bedroom Flat", location="Ikoyi", property_type="Apartment", bedrooms=3, bathrooms=4, price=75_000_000, description="Spacious luxury apartment with premium finishes."),
    Property(id=3, title="Affordable 2 Bedroom Apartment", location="Yaba", property_type="Apartment", bedrooms=2, bathrooms=2, price=28_000_000, description="Contemporary apartment close to major amenities."),
    Property(id=4, title="4 Bedroom Family Duplex", location="Lekki", property_type="Duplex", bedrooms=4, bathrooms=4, price=85_000_000, description="Large family duplex with parking and private outdoor space."),
]
