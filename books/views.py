from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.db.models import Q
from .models import Book, Genre, Rating


def book_detail_view(request, pk):
    book = get_object_or_404(
        Book.objects.select_related('author').prefetch_related('genres', 'ratings'),
        pk=pk,
    )
    user_rating = book.user_rating(request.user) if request.user.is_authenticated else None
    avg = book.average_rating
    count = book.rating_count

    context = {
        'book': book,
        'user_rating': user_rating,
        'avg_rating': avg,
        'rating_count': count,
        'star_range': range(1, 6),
    }
    return render(request, 'books/detail.html', context)


def genre_view(request, slug):
    genre = get_object_or_404(Genre, slug=slug)
    books = (
        Book.objects
        .filter(genres=genre)
        .select_related('author')
        .prefetch_related('genres')
        .order_by('-created_at')
    )
    context = {
        'genre': genre,
        'books': books,
    }
    return render(request, 'books/genre.html', context)


from .forms import BookForm
import uuid

def _handle_book_upload(book, files, field_name, folder_name):
    """Helper to upload a book file to Firebase and set the URL/path on the book instance."""
    file_obj = files.get(field_name)
    if not file_obj:
        return

    from bookstore.firebase_utils import upload_file, delete_file
    
    # Delete old file if updating
    old_path = getattr(book, f'{field_name}_firebase_path', None)
    if old_path:
        try:
            delete_file(old_path)
        except Exception:
            pass

    ext = file_obj.name.rsplit('.', 1)[-1].lower()
    path = f'books/{book.pk}/{folder_name}/{uuid.uuid4().hex}.{ext}'
    try:
        url = upload_file(file_obj, path)
        setattr(book, f'{field_name}_url', url)
        setattr(book, f'{field_name}_firebase_path', path)
    except Exception as exc:
        import warnings
        warnings.warn(f'{field_name} upload skipped: {exc}')


@login_required
def post_book_view(request):
    form = BookForm(request.POST or None, request.FILES or None)
    if request.method == 'POST' and form.is_valid():
        book = form.save(commit=False)
        book.author = request.user
        # We need an ID for the firebase path, so we save first
        book.save()
        form.save_m2m() # Save genres
        
        # Handle file uploads
        _handle_book_upload(book, request.FILES, 'cover', 'covers')
        _handle_book_upload(book, request.FILES, 'pdf', 'pdf')
        _handle_book_upload(book, request.FILES, 'epub', 'epub')
        _handle_book_upload(book, request.FILES, 'docx', 'docx')
        
        book.save()
        messages.success(request, f'"{book.title}" was successfully posted!')
        return redirect(book.get_absolute_url())

    return render(request, 'books/post.html', {'form': form})


@login_required
def book_edit_view(request, pk):
    book = get_object_or_404(Book, pk=pk, author=request.user)
    form = BookForm(request.POST or None, request.FILES or None, instance=book)
    
    if request.method == 'POST' and form.is_valid():
        book = form.save()
        
        # Handle file uploads
        _handle_book_upload(book, request.FILES, 'cover', 'covers')
        _handle_book_upload(book, request.FILES, 'pdf', 'pdf')
        _handle_book_upload(book, request.FILES, 'epub', 'epub')
        _handle_book_upload(book, request.FILES, 'docx', 'docx')
        
        book.save()
        messages.success(request, f'"{book.title}" was updated.')
        return redirect(book.get_absolute_url())

    return render(request, 'books/edit.html', {'form': form, 'book': book})


@login_required
def book_delete_view(request, pk):
    book = get_object_or_404(Book, pk=pk, author=request.user)
    if request.method == 'POST':
        book.delete()
        messages.success(request, f'"{book.title}" has been deleted.')
        return redirect('profile', username=request.user.username)
    return render(request, 'books/delete.html', {'book': book})


@login_required
def rate_book_view(request, pk):
    if request.method != 'POST':
        return JsonResponse({'error': 'Method not allowed'}, status=405)

    book = get_object_or_404(Book, pk=pk)

    try:
        score = int(request.POST.get('score', 0))
    except (ValueError, TypeError):
        return JsonResponse({'error': 'Invalid score'}, status=400)

    if not 1 <= score <= 5:
        return JsonResponse({'error': 'Score must be between 1 and 5'}, status=400)

    rating, created = Rating.objects.update_or_create(
        book=book,
        user=request.user,
        defaults={'score': score},
    )

    return JsonResponse({
        'success': True,
        'score': rating.score,
        'avg': book.average_rating,
        'count': book.rating_count,
        'created': created,
    })


def download_book_view(request, pk, fmt):
    book = get_object_or_404(Book, pk=pk)
    fmt_map = {
        'pdf': book.pdf_url,
        'epub': book.epub_url,
        'docx': book.docx_url,
    }
    url = fmt_map.get(fmt)
    if not url:
        messages.error(request, 'That format is not available for this book.')
        return redirect('books:detail', pk=pk)
    return redirect(url)


def book_list_view(request):
    # Generic list — used minimally; browsing is primarily through genre rows
    books = Book.objects.select_related('author').prefetch_related('genres')
    return render(request, 'books/list.html', {'books': books})
