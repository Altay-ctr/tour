from django.db import migrations


def add_demo_catalog(apps, schema_editor):
    Category = apps.get_model("tours", "Category")
    Tour = apps.get_model("tours", "Tour")
    TourDetails = apps.get_model("tours", "TourDetails")
    examples = [
        ("Конный", "horse", "Утро в предгорьях", "Спокойная прогулка верхом по открытым предгорным тропам. Подходит для знакомства с верховой ездой.", "1800.00", 120, "Конный клуб, Бишкек"),
        ("Пеший", "hiking", "Лесная тропа", "Неспешный маршрут среди хвойного леса с остановками на видовых площадках.", "1200.00", 180, "Бишкек (уточняется при подтверждении)"),
        ("Мото", "moto", "Дорога к горизонту", "Демонстрационный маршрут для знакомства с окрестностями и красивыми горными дорогами.", "3500.00", 240, "Бишкек (уточняется при подтверждении)"),
    ]
    for category_name, slug, title, description, price, duration, meeting_point in examples:
        category, _ = Category.objects.using(schema_editor.connection.alias).get_or_create(
            slug=slug, defaults={"name": category_name}
        )
        tour, _ = Tour.objects.using(schema_editor.connection.alias).get_or_create(
            title=title,
            defaults={"description": description, "price": price, "duration_minutes": duration, "is_active": True},
        )
        tour.categories.add(category)
        TourDetails.objects.using(schema_editor.connection.alias).get_or_create(
            tour=tour, defaults={"meeting_point": meeting_point, "maximum_group_size": 6, "equipment_included": True}
        )


class Migration(migrations.Migration):
    dependencies = [("tours", "0001_initial")]
    operations = [migrations.RunPython(add_demo_catalog, migrations.RunPython.noop)]
