import hashlib
import json
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient
from app.main import app
from app.core.config import get_settings
from app.services.inference import ModelService
from app.schemas.metadata import ModelMetadata
from test_prediction import VALID


class BundleTests(unittest.TestCase):
    """Regression checks for model-version consistency and real fitted support."""

    def setUp(self):
        self.original = Path(get_settings().model_path)
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name) / 'house_price.pkl'
        for name in ('house_price.pkl', 'metadata.json', 'locations.json'):
            shutil.copy2(self.original.with_name(name), self.path.with_name(name))

    def update_metadata(self, change):
        meta_path = self.path.with_name('metadata.json')
        meta = json.loads(meta_path.read_text())
        change(meta)
        meta_path.write_text(json.dumps(meta))

    def test_valid_bundle_digest_and_features(self):
        service = ModelService(str(self.path))
        self.assertEqual(service.metadata.model_sha256, hashlib.sha256(self.path.read_bytes()).hexdigest())
        self.assertIn('other', service.known_locations)
        self.assertEqual(len(service.known_locations), len(service.metadata.locations))

    def test_mismatched_pickle_never_deserialized(self):
        self.path.write_bytes(b'stale artifact')
        with patch('app.services.inference.joblib.load') as load:
            with self.assertRaisesRegex(RuntimeError, 'bundle unavailable'):
                ModelService(str(self.path))
            load.assert_not_called()

    def test_mismatched_catalog_never_deserialized(self):
        self.path.with_name('locations.json').write_text('["not the fitted catalog"]')
        with patch('app.services.inference.joblib.load') as load:
            with self.assertRaisesRegex(RuntimeError, 'bundle unavailable'):
                ModelService(str(self.path))
            load.assert_not_called()

    def test_old_metadata_requires_retraining(self):
        self.update_metadata(lambda m: m.pop('schema_version'))
        with self.assertRaisesRegex(RuntimeError, 'Re-run'):
            ModelService(str(self.path))

    def test_mixed_numeric_bounds_rejected(self):
        self.update_metadata(lambda m: m['numeric_ranges'].update(carpet_area_sqft=[2,1]))
        with self.assertRaisesRegex(RuntimeError, 'bundle unavailable'):
            ModelService(str(self.path))

    def test_bad_version_rejected_before_pickle_load(self):
        self.update_metadata(lambda m: m.update(sklearn_version='0.0.0'))
        with patch('app.services.inference.joblib.load') as load:
            with self.assertRaisesRegex(RuntimeError, 'bundle unavailable'):
                ModelService(str(self.path))
            load.assert_not_called()

    def test_fitted_category_mismatch_rejected(self):
        self.update_metadata(lambda m: m['categories']['facing'].append('North-West'))
        with self.assertRaisesRegex(RuntimeError, 'bundle unavailable'):
            ModelService(str(self.path))

    def test_inconsistent_partition_rejected(self):
        self.update_metadata(lambda m: m.update(test_rows=1))
        with self.assertRaisesRegex(RuntimeError, 'bundle unavailable'):
            ModelService(str(self.path))

    def test_wrong_model_selection_rejected(self):
        self.update_metadata(lambda m: m.update(model_name='Median baseline'))
        with self.assertRaisesRegex(RuntimeError, 'bundle unavailable'):
            ModelService(str(self.path))


class SupportTests(unittest.TestCase):
    def test_all_numeric_features_reject_extrapolation(self):
        with TestClient(app) as c:
            meta=ModelMetadata.model_validate(c.get('/metadata').json())
            for field in ['floor_num','bathroom','balcony','car_parking']:
                with self.subTest(field=field):
                    hi=int(meta.numeric_ranges[field][1])+1
                    r=c.post('/predict',json=VALID|{field:hi})
                    self.assertEqual(r.status_code,422,r.text)
                    self.assertIn('outside development-data range',r.json()['detail'])

    def test_unseen_category_rejected(self):
        with TestClient(app) as c:
            self.assertNotIn('North-West',c.get('/metadata').json()['categories']['facing'])
            r=c.post('/predict',json=VALID|{'facing':'North-West'})
            self.assertEqual(r.status_code,422)
            self.assertIn('not supported',r.json()['detail'])

    def test_result_reference_error_matches_active_bundle(self):
        with TestClient(app) as c:
            meta=c.get('/metadata').json()
            r=c.post('/predict',json=VALID)
            self.assertEqual(r.status_code,200,r.text)
            result=r.json()
            self.assertEqual(result['model_sha256'],meta['model_sha256'])
            self.assertEqual(result['test_mae_inr'],meta['test_metrics']['mae_inr'])
            self.assertEqual(result['test_rows'],meta['test_rows'])

    def test_missing_model_all_endpoints_clear_503(self):
        # Enter lifespan normally then simulate readiness loss.
        with TestClient(app) as c:
            service=app.state.model_service
            try:
                app.state.model_service=None
                self.assertEqual(c.get('/health').status_code,503)
                self.assertEqual(c.get('/metadata').status_code,503)
                self.assertEqual(c.post('/predict',json=VALID).status_code,503)
            finally:
                app.state.model_service=service
