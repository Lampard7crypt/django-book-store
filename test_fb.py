import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'bookstore.settings')
django.setup()

from bookstore.firebase_utils import upload_file
import tempfile
import sys

try:
    with tempfile.NamedTemporaryFile(suffix='.txt', delete=False) as f:
        f.write(b'Hello World')
        temp_name = f.name
    
    with open(temp_name, 'rb') as f:
        url = upload_file(f, 'test/test_upload.txt')
    print('SUCCESS: Uploaded to', url)
except Exception as e:
    import traceback
    traceback.print_exc()
    sys.exit(1)
