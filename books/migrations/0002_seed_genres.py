from django.db import migrations
from django.utils.text import slugify

GENRES = [
    'Art & Design',
    'Biography & Memoir',
    'Business',
    'Children\'s',
    'Comics & Graphic Novels',
    'Drama',
    'Fantasy',
    'Fiction',
    'History',
    'Horror',
    'Mystery & Thriller',
    'Non-Fiction',
    'Philosophy',
    'Poetry',
    'Romance',
    'Science & Nature',
    'Science Fiction',
    'Self-Help',
    'Technology',
    'Young Adult',
]


def seed_genres(apps, schema_editor):
    Genre = apps.get_model('books', 'Genre')
    for name in GENRES:
        Genre.objects.get_or_create(name=name, defaults={'slug': slugify(name)})


def remove_genres(apps, schema_editor):
    Genre = apps.get_model('books', 'Genre')
    Genre.objects.filter(name__in=GENRES).delete()


class Migration(migrations.Migration):

    dependencies = [
        ('books', '0001_initial'),
    ]

    operations = [
        migrations.RunPython(seed_genres, reverse_code=remove_genres),
    ]
