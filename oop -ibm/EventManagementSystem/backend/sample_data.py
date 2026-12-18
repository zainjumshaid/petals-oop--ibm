"""Creates fresh sample event objects each time the app starts."""

from .models.concert import Concert
from .models.event_record import EventRecord
from .models.seminar import Seminar
from .models.workshop import Workshop


def create_sample_events():
    rows = [
        ("E001", "Bloom: Spring Music Festival", "Concert", "2027-03-20", "18:30", "Rosewood Arena", 42, 320, "https://images.unsplash.com/photo-1459749411175-04bf5292ceea?auto=format&fit=crop&w=1000&q=85"),
        ("E002", "Indie Nights Live", "Concert", "2027-04-04", "19:00", "The Garden Stage", 28, 180, "https://images.unsplash.com/photo-1501386761578-eac5c94b800a?auto=format&fit=crop&w=1000&q=85"),
        ("E003", "Designing Your Future", "Seminar", "2027-02-12", "10:00", "North Hall, Room 204", 8, 90, "https://images.unsplash.com/photo-1544531586-fde5298cdd40?auto=format&fit=crop&w=1000&q=85"),
        ("E004", "Women in Technology Forum", "Seminar", "2027-03-07", "13:00", "Innovation Centre", 0, 120, "https://images.unsplash.com/photo-1515187029135-18ee286d815b?auto=format&fit=crop&w=1000&q=85"),
        ("E005", "Floral Watercolour Workshop", "Workshop", "2027-02-21", "11:00", "Studio Petal", 24, 24, "https://images.unsplash.com/photo-1513364776144-60967b0f800f?auto=format&fit=crop&w=1000&q=85"),
        ("E006", "Build a Tiny Website", "Workshop", "2027-03-14", "09:30", "Digital Lab 3", 18, 30, "https://images.unsplash.com/photo-1516321318423-f06f85e504b3?auto=format&fit=crop&w=1000&q=85"),
        ("E007", "Campus Culture Day", "University Events", "2027-02-27", "12:00", "Central Quad", 0, 500, "https://images.unsplash.com/photo-1523580494863-6f3031224c94?auto=format&fit=crop&w=1000&q=85"),
        ("E008", "Spring Formal: Rosé & Roses", "University Events", "2027-04-17", "20:00", "Grand Atrium", 35, 220, "https://images.unsplash.com/photo-1511795409834-ef04bbd61622?auto=format&fit=crop&w=1000&q=85"),
        ("E009", "Interfaculty Football Final", "Sports Events", "2027-03-28", "15:00", "University Stadium", 5, 800, "https://images.unsplash.com/photo-1522778119026-d647f0596c20?auto=format&fit=crop&w=1000&q=85"),
        ("E010", "Sunrise Yoga in the Gardens", "Sports Events", "2027-04-10", "07:00", "Botanical Gardens", 12, 45, "https://images.unsplash.com/photo-1506126613408-eca07ce68773?auto=format&fit=crop&w=1000&q=85"),
        ("E011", "Future of Clean Energy Summit", "Conferences", "2027-05-06", "09:00", "City Convention Centre", 55, 260, "https://images.unsplash.com/photo-1475721027785-f74eccf877e2?auto=format&fit=crop&w=1000&q=85"),
        ("E012", "Creative Minds Conference", "Conferences", "2027-05-22", "09:30", "Riverside Conference Hall", 48, 190, "https://images.unsplash.com/photo-1505373877841-8d25f7d46678?auto=format&fit=crop&w=1000&q=85"),
    ]
    event_classes = {"Concert": Concert, "Seminar": Seminar, "Workshop": Workshop}
    return [event_classes.get(row[2], EventRecord)(*row) for row in rows]
