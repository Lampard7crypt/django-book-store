from django.conf import settings
from django.db import models
from django.db.models import Avg
from django.urls import reverse
from django.utils.text import slugify
from django.core.validators import MinValueValidator, MaxValueValidator


class Genre(models.Model):
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=120, unique=True, blank=True)

    class Meta:
        ordering = ['name']
        verbose_name = 'Genre'
        verbose_name_plural = 'Genres'

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse('books:genre', kwargs={'slug': self.slug})

    def __str__(self):
        return self.name


class Book(models.Model):
    title = models.CharField(max_length=300)
    description = models.TextField()
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='books',
    )
    genres = models.ManyToManyField(Genre, related_name='books', blank=True)
    is_featured = models.BooleanField(default=False, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    # Cover image — stored in Firebase Storage
    cover_url = models.URLField(blank=True, default='')
    cover_firebase_path = models.CharField(max_length=500, blank=True, default='')

    # Downloadable files — each format is optional
    pdf_url = models.URLField(blank=True, default='')
    pdf_firebase_path = models.CharField(max_length=500, blank=True, default='')

    epub_url = models.URLField(blank=True, default='')
    epub_firebase_path = models.CharField(max_length=500, blank=True, default='')

    docx_url = models.URLField(blank=True, default='')
    docx_firebase_path = models.CharField(max_length=500, blank=True, default='')

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Book'
        verbose_name_plural = 'Books'

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse('books:detail', kwargs={'pk': self.pk})

    # ── Computed properties ──────────────────────────────────────────────

    @property
    def average_rating(self):
        """Return the average score rounded to 1 decimal place, or None."""
        result = self.ratings.aggregate(avg=Avg('score'))
        return round(result['avg'], 1) if result['avg'] else None

    @property
    def rating_count(self):
        return self.ratings.count()

    @property
    def available_formats(self):
        """Return a list of (format_key, label, url) tuples for uploaded files."""
        formats = []
        if self.pdf_url:
            formats.append(('pdf', 'PDF', self.pdf_url))
        if self.epub_url:
            formats.append(('epub', 'ePUB', self.epub_url))
        if self.docx_url:
            formats.append(('docx', 'DOCX', self.docx_url))
        return formats

    @property
    def has_files(self):
        return bool(self.pdf_url or self.epub_url or self.docx_url)

    def user_rating(self, user):
        """Return this user's Rating object for this book, or None."""
        if not user or not user.is_authenticated:
            return None
        return self.ratings.filter(user=user).first()


class Rating(models.Model):
    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name='ratings')
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='ratings',
    )
    score = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('book', 'user')
        ordering = ['-updated_at']
        verbose_name = 'Rating'
        verbose_name_plural = 'Ratings'

    def __str__(self):
        return f"{self.user.username} rated \"{self.book.title}\": {self.score}/5"
