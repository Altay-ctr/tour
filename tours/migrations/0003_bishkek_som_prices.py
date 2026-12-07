from decimal import Decimal

from django.db import migrations


def update_demo_catalog(apps, schema_editor):
    Tour = apps.get_model("tours", "Tour")
    TourDetails = apps.get_model("tours", "TourDetails")
    database = schema_editor.connection.alias
    demo_prices = {
        "Утро в предгорьях": Decimal("1800.00"),
        "Лесная тропа": Decimal("1200.00"),
        "Дорога к горизонту": Decimal("3500.00"),
    }
    for title, price in demo_prices.items():
        tour = Tour.objects.using(database).filter(title=title).first()
        if tour:
            tour.price = price
            tour.save(update_fields=["price"])
            TourDetails.objects.using(database).filter(tour=tour).update(
                meeting_point="Конный клуб, Бишкек" if title == "Утро в предгорьях" else "Бишкек (уточняется при подтверждении)"
            )


class Migration(migrations.Migration):
    dependencies = [("tours", "0002_demo_catalog")]
    operations = [migrations.RunPython(update_demo_catalog, migrations.RunPython.noop)]
