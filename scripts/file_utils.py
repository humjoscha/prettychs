import hashlib

def get_file_hash(file_obj):
    """Compute SHA-256 hash of a file-like object (BytesIO or file stream)."""
    hasher = hashlib.sha256()
    while True:
        chunk = file_obj.read(8192)
        if not chunk:
            break
        hasher.update(chunk)
    file_obj.seek(0)  # Reset stream position after reading
    return hasher.hexdigest()