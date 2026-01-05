from django.contrib import admin
from .models import Genre, Book, Rating


@admin.register(Genre)
class GenreAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug', 'book_count')
    prepopulated_fields = {'slug': ('name',)}
    search_fields = ('name',)
    ordering = ('name',)

    @admin.display(description='Books')
    def book_count(self, obj):
        return obj.books.count()


class RatingInline(admin.TabularInline):
    model = Rating
    extra = 0
    readonly_fields = ('user', 'score', 'created_at', 'updated_at')
    can_delete = False


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = (
        'title', 'author', 'is_featured', 'rating_display',
        'format_icons', 'created_at',
    )
    list_filter = ('is_featured', 'genres', 'created_at')
    search_fields = ('title', 'author__username', 'author__first_name', 'description')
    filter_horizontal = ('genres',)
    readonly_fields = ('created_at', 'updated_at')
    list_editable = ('is_featured',)
    inlines = [RatingInline]
    ordering = ('-created_at',)

    fieldsets = (
        ('Book Info', {
            'fields': ('title', 'description', 'author', 'genres', 'is_featured'),
        }),
        ('Cover Image', {
            'fields': ('cover_url', 'cover_firebase_path'),
        }),
        ('Downloadable Files', {
            'fields': (
                'pdf_url', 'pdf_firebase_path',
                'epub_url', 'epub_firebase_path',
                'docx_url', 'docx_firebase_path',
            ),
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',),
        }),
    )

    @admin.display(description='Avg Rating')
    def rating_display(self, obj):
        avg = obj.average_rating
        return f'{avg} / 5  ({obj.rating_count} ratings)' if avg else '—'

    @admin.display(description='Formats')
    def format_icons(self, obj):
        parts = []
        if obj.pdf_url:
            parts.append('PDF')
        if obj.epub_url:
            parts.append('ePUB')
        if obj.docx_url:
            parts.append('DOCX')
        return ', '.join(parts) if parts else '—'


@admin.register(Rating)
class RatingAdmin(admin.ModelAdmin):
    list_display = ('book', 'user', 'score', 'updated_at')
    list_filter = ('score',)
    search_fields = ('book__title', 'user__username')
    readonly_fields = ('created_at', 'updated_at')
    ordering = ('-updated_at',)
