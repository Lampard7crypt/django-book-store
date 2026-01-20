from django.shortcuts import render
from django.db.models import Prefetch
from books.models import Genre, Book


def homepage_view(request):
    # Featured books — shown at the top
    featured_books = (
        Book.objects
        .filter(is_featured=True)
        .prefetch_related('genres', 'author')
        .select_related('author')[:12]
    )

    # Genre rows — each genre with up to 16 books
    # Only include genres that have at least one book
    genre_rows = []
    genres = Genre.objects.prefetch_related(
        Prefetch(
            'books',
            queryset=Book.objects.select_related('author').order_by('-created_at'),
            to_attr='recent_books',
        )
    )
    for genre in genres:
        books = genre.recent_books[:16]
        if books:
            genre_rows.append({'genre': genre, 'books': books})

    context = {
        'featured_books': featured_books,
        'genre_rows': genre_rows,
    }
    return render(request, 'core/home.html', context)


def search_view(request):
    from books.models import Book
    from accounts.models import User
    from django.db.models import Q

    query = request.GET.get('q', '').strip()
    books = []
    authors = []

    if query:
        books = (
            Book.objects
            .filter(
                Q(title__icontains=query) |
                Q(description__icontains=query) |
                Q(author__username__icontains=query) |
                Q(genres__name__icontains=query)
            )
            .select_related('author')
            .prefetch_related('genres')
            .distinct()
        )
        authors = (
            User.objects
            .filter(
                Q(username__icontains=query) |
                Q(first_name__icontains=query) |
                Q(last_name__icontains=query)
            )
            .exclude(books__isnull=True)  # Only authors who have posted books
            .distinct()
        )

    context = {
        'query': query,
        'books': books,
        'authors': authors,
    }
    return render(request, 'core/search.html', context)
