import unittest
import math
from fastapi.testclient import TestClient
from app.main import app

VALID={'location':'Whitefield, Bangalore','carpet_area_sqft':1200,'floor_num':4,'bathroom':2,'balcony':1,'car_parking':1,'furnishing':'Furnished','transaction':'Resale','ownership':'Freehold','facing':'East','overlooking':'Garden/Park','status':'Ready to Move'}

class PredictionTests(unittest.TestCase):
    def setUp(self):
        self.context=TestClient(app);self.client=self.context.__enter__()
    def tearDown(self): self.context.__exit__(None,None,None)
    def predict(self,**kwargs): return self.client.post('/predict',json=VALID|kwargs)
    def test_health(self): self.assertEqual(self.client.get('/health').json(),{'status':'ok'})
    def test_metadata(self):
        meta=self.client.get('/metadata').json(); self.assertEqual(meta['data_source'],'synthetic'); self.assertEqual(meta['test_rows'],1011)
        self.assertIntegralPartition(meta)
    def assertIntegralPartition(self,m): self.assertEqual(m['usable_rows'],m['train_rows']+m['validation_rows']+m['test_rows'])
    def test_predict(self):
        r=self.predict(); self.assertEqual(r.status_code,200,r.text); d=r.json(); self.assertTrue(math.isfinite(d['predicted_price'])); self.assertGreater(d['predicted_price'],0);self.assertEqual(d['currency'],'INR'); self.assertEqual(d['data_source'],'synthetic')
    def test_missing_optional(self): self.assertEqual(self.predict(facing=None,overlooking=None).status_code,200)
    def test_unknown_location(self): self.assertTrue(any('other-location' in s for s in self.predict(location='Unknown district').json()['warnings']))
    def test_repeat(self): self.assertEqual(self.predict().json(),self.predict().json())
    def test_bad_area(self): self.assertEqual(self.predict(carpet_area_sqft=-100).status_code,422)
    def test_outside_range(self): self.assertEqual(self.predict(carpet_area_sqft=9999).status_code,422)
    def test_fractional_count(self): self.assertEqual(self.predict(bathroom=1.5).status_code,422)
    def test_enum(self): self.assertEqual(self.predict(furnishing='???').status_code,422)
    def test_blank(self): self.assertEqual(self.predict(location='  ').status_code,422)
    def test_extra(self): self.assertEqual(self.predict(price=123).status_code,422)
    def test_required(self): self.assertEqual(self.client.post('/predict',json={k:v for k,v in VALID.items() if k!='location'}).status_code,422)

if __name__=='__main__': unittest.main()
