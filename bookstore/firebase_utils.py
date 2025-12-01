import firebase_admin
from firebase_admin import credentials, storage
from django.conf import settings

_app = None


def get_firebase_app():
    """Initialise Firebase Admin SDK once and return the app instance."""
    global _app
    if _app is None:
        cred_path = settings.FIREBASE_CREDENTIALS_PATH
        bucket = settings.FIREBASE_STORAGE_BUCKET
        if cred_path and bucket:
            cred = credentials.Certificate(cred_path)
            _app = firebase_admin.initialize_app(cred, {'storageBucket': bucket})
        else:
            # Warn in development if Firebase is not yet configured
            import warnings
            warnings.warn(
                'Firebase credentials not configured. '
                'Set FIREBASE_ADMIN_SDK_JSON and FIREBASE_STORAGE_BUCKET in .env',
                stacklevel=2,
            )
    return _app


def upload_file(file_obj, destination_path: str) -> str:
    """
    Upload a file-like object to Firebase Storage.

    Args:
        file_obj: A file-like object (e.g. from request.FILES).
        destination_path: The path inside the storage bucket (e.g. 'covers/mybook.jpg').

    Returns:
        The public download URL string.
    """
    get_firebase_app()
    bucket = storage.bucket()
    blob = bucket.blob(destination_path)
    blob.upload_from_file(file_obj, content_type=getattr(file_obj, 'content_type', 'application/octet-stream'))
    blob.make_public()
    return blob.public_url


def delete_file(destination_path: str) -> None:
    """Delete a file from Firebase Storage by its path."""
    get_firebase_app()
    bucket = storage.bucket()
    blob = bucket.blob(destination_path)
    blob.delete()
