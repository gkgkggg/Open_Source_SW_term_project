import io
from pathlib import Path
import tempfile
import subprocess
import sys
import unittest
import numpy as np
import cv2
from app import create_app
from photosketch.core import Settings, decode_image, encode_png, transform


class PhotoSketchTests(unittest.TestCase):
    def setUp(self):
        self.photo = cv2.imdecode(np.fromfile(Path('samples/ducks.jpg'), np.uint8), cv2.IMREAD_COLOR)
        self.photo = cv2.resize(self.photo, (480, 216), interpolation=cv2.INTER_AREA)
        self.data = encode_png(self.photo)
        self.client = create_app().test_client()

    def test_styles_preserve_size_and_original(self):
        original = self.photo.copy()
        outputs = [transform(self.photo, Settings(style)) for style in ('pencil','ink','cartoon')]
        for result in outputs:
            self.assertEqual(result.shape, self.photo.shape)
            self.assertEqual(result.dtype, np.uint8)
            self.assertFalse(np.array_equal(result, original))
        self.assertTrue(np.array_equal(self.photo, original))
        self.assertFalse(np.array_equal(outputs[0], outputs[1]))
        self.assertTrue(set(np.unique(outputs[1])).issubset({0, 255}))

    def test_parameters_change_output(self):
        for style in ('pencil','ink','cartoon'):
            low = transform(self.photo, Settings(style, 0, 0))
            high = transform(self.photo, Settings(style, 100, 100))
            self.assertFalse(np.array_equal(low, high), style)

    def test_unicode_path_and_png_round_trip(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / '오리 사진.png'
            path.write_bytes(self.data)
            self.assertTrue(np.array_equal(decode_image(path.read_bytes()), self.photo))

    def test_large_image_is_resized(self):
        large = np.zeros((100, 3000, 3), np.uint8)
        result = decode_image(encode_png(large))
        self.assertEqual(result.shape[:2], (73, 2200))

    def test_api_styles_and_invalid_upload(self):
        self.assertEqual(self.client.get('/').status_code, 200)
        with self.client.get('/sample') as sample:
            self.assertEqual(sample.status_code, 200)
        for style in ('pencil','ink','cartoon'):
            response = self.client.post('/api/transform',data={
                'image':(io.BytesIO(self.data),'오리.png'),'style':style,
                'strength':'65','texture':'40'})
            self.assertEqual(response.status_code, 200)
            self.assertTrue(response.json['result'].startswith('data:image/png;base64,'))
            self.assertEqual(response.json['settings']['style'],style)
            response.close()
        self.assertEqual(self.client.post('/api/transform').status_code,400)
        response=self.client.post('/api/transform',data={'image':(io.BytesIO(b'not an image'),'bad.png')})
        self.assertEqual(response.status_code,400)
        response.close()

    def test_invalid_parameters_are_rejected(self):
        for style,strength,texture in [('unknown',50,50),('pencil',101,50),('ink',50,-1)]:
            with self.assertRaises(ValueError):Settings(style,strength,texture)
        response=self.client.post('/api/transform',data={
            'image':(io.BytesIO(self.data),'photo.png'),'strength':'abc'})
        self.assertEqual(response.status_code,400)
        response.close()

    def test_cli_output_and_overwrite_protection(self):
        with tempfile.TemporaryDirectory() as folder:
            output=Path(folder)/'result.png'
            command=[sys.executable,'cli.py','samples/ducks.jpg','-o',str(output)]
            first=subprocess.run(command,capture_output=True)
            self.assertEqual(first.returncode,0,first.stderr)
            before=output.read_bytes()
            second=subprocess.run(command,capture_output=True)
            self.assertNotEqual(second.returncode,0)
            self.assertEqual(output.read_bytes(),before)
            self.assertEqual(subprocess.run(command+['--overwrite'],capture_output=True).returncode,0)

    def test_oversized_request_is_rejected(self):
        response=self.client.post('/api/transform',data=b'x'*(22*1024*1024),content_type='application/octet-stream')
        self.assertEqual(response.status_code,413)
        self.assertIn('20MB',response.json['error'])
        response.close()


if __name__=='__main__':unittest.main()
