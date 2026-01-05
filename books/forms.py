from django import forms
from .models import Book


class BookForm(forms.ModelForm):
    # These are not in the database directly; we handle them manually to upload to Firebase
    cover = forms.ImageField(
        required=False,
        widget=forms.FileInput(attrs={'class': 'form-control', 'accept': 'image/png,image/jpeg,image/webp'})
    )
    pdf = forms.FileField(
        required=False,
        widget=forms.FileInput(attrs={'class': 'form-control', 'accept': 'application/pdf'})
    )
    epub = forms.FileField(
        required=False,
        widget=forms.FileInput(attrs={'class': 'form-control', 'accept': 'application/epub+zip'})
    )
    docx = forms.FileField(
        required=False,
        widget=forms.FileInput(attrs={'class': 'form-control', 'accept': 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'})
    )

    class Meta:
        model = Book
        fields = ('title', 'description', 'genres')
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Book Title'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 5, 'placeholder': 'What is the book about?'}),
            'genres': forms.SelectMultiple(attrs={'class': 'form-control genre-select-hidden'}),
        }

    def clean(self):
        cleaned_data = super().clean()
        pdf = cleaned_data.get('pdf')
        epub = cleaned_data.get('epub')
        docx = cleaned_data.get('docx')
        
        # When creating (no instance PK yet) or if the instance doesn't have files
        if not self.instance.pk or not self.instance.has_files:
            if not any([pdf, epub, docx]):
                if not self.instance.pk:
                    raise forms.ValidationError("You must upload at least one book format (PDF, ePUB, or DOCX).")
                elif not self.instance.has_files:
                    # Editing, but somehow all files were deleted (currently we don't have a UI for deleting files, but just in case)
                    pass
        return cleaned_data
