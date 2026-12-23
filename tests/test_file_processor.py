from io import BytesIO
from PIL import Image
import pytest
from core.file_processor import process_upload

class Upload:
    def __init__(self, name, data): self.name, self._data = name, data
    def getvalue(self): return self._data

def test_png_upload_becomes_jpeg_data_url():
    buffer = BytesIO()
    Image.new("RGB", (12, 12), "white").save(buffer, format="PNG")
    images, text = process_upload(Upload("sample.png", buffer.getvalue()))
    assert images[0]["url"].startswith("data:image/jpeg;base64,")
    assert text == ""

def test_unsupported_file_rejected():
    with pytest.raises(ValueError): process_upload(Upload("sample.exe", b"abc"))
