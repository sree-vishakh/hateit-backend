"""
Usage:
  python manage.py seed_data
"""
from django.core.management.base import BaseCommand
from hateit.apps.voting.models import Category, VotableItem


SEED = {
    "common":     ["Traffic Jams", "Mondays", "Slow Wi-Fi", "Alarm Clocks", "Mosquitoes"],
    "people":     ["Napoleon", "Einstein", "Genghis Khan", "Nikola Tesla", "Cleopatra"],
    "countries":  ["India", "USA", "Germany", "Japan", "Brazil"],
    "religion":   ["Hinduism", "Islam", "Christianity", "Buddhism", "Sikhism"],
    "characters": ["Darth Vader", "Thanos", "Joker", "Voldemort", "Hannibal Lecter"],
    "movies":     ["Inception", "The Godfather", "Avengers Endgame", "Parasite", "RRR"],
    "books":      ["1984", "Harry Potter", "The Alchemist", "Sapiens", "Geronimo Stilton"],
}


class Command(BaseCommand):
    help = "Seed categories and sample votable items."

    def handle(self, *args, **options):
        for slug, items in SEED.items():
            cat, _ = Category.objects.get_or_create(slug=slug, defaults={"label": slug.title()})
            for name in items:
                obj, created = VotableItem.objects.get_or_create(category=cat, name=name)
                if created:
                    self.stdout.write(self.style.SUCCESS(f"  Created: [{slug}] {name}"))
                else:
                    self.stdout.write(f"  Exists:  [{slug}] {name}")

        self.stdout.write(self.style.SUCCESS("\nSeed complete."))
