'''Reproducible, leakage-resistant training for the original India housing project.'''
from __future__ import annotations
import argparse
import json
import re
from pathlib import Path
import hashlib
import sklearn

import joblib
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, root_mean_squared_error, r2_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.dummy import DummyRegressor

ROOT=Path(__file__).resolve().parents[1]
NUM=['carpet_area_sqft','floor_num','bathroom','balcony','car_parking']
CAT=['location_grouped','Furnishing','Transaction','Ownership','facing','overlooking','Status']
FEATURES=NUM+CAT

def numeric(text):
    if pd.isna(text): return np.nan
    m=re.search(r'[-+]?\d+(?:\.\d+)?',str(text).replace(',',''))
    return float(m.group()) if m else np.nan

def price(text):
    if pd.isna(text): return np.nan
    s=str(text).lower().strip()
    if 'call' in s: return np.nan
    n=numeric(s)
    return n*(1e7 if 'crore' in s or re.search(r'\bcr\b',s) else 1e5 if 'lac' in s or 'lakh' in s else 1)

def area(text):
    n=numeric(text)
    s=str(text).lower()
    return n*10.7639 if 'sqm' in s or 'sq m' in s or 'sq.m' in s else n

def floor(text):
    s=str(text).lower().strip()
    if s.startswith('ground'): return 0
    if s.startswith('basement'): return -1
    return numeric(text)

def clean(raw):
    # Fixed input screening only; no target thresholds or learned statistics.
    required=['Amount(in rupees)','Carpet Area','Floor','Bathroom','Balcony','Car Parking','location']+CAT[1:]
    missing=set(required)-set(raw.columns)
    if missing: raise ValueError(f'Missing dataset columns: {sorted(missing)}')
    d=raw.drop_duplicates(subset=[c for c in raw.columns if c!='Index']).copy()
    out=pd.DataFrame(index=d.index)
    out['price']=d['Amount(in rupees)'].map(price)
    # Do not substitute super area for carpet area; they are different measures.
    out['carpet_area_sqft']=d['Carpet Area'].map(area)
    out['floor_num']=d['Floor'].map(floor)
    for orig,dest in [('Bathroom','bathroom'),('Balcony','balcony'),('Car Parking','car_parking')]:
        out[dest]=d[orig].map(numeric)
        out.loc[out[dest]<0,dest]=np.nan
    out.loc[out.floor_num < -1,'floor_num']=np.nan
    out['location_grouped']=d.location.fillna('other').astype(str).str.strip().replace('','other')
    for c in CAT[1:]: out[c]=d[c].astype('object').where(d[c].notna(),np.nan)
    out=out[np.isfinite(out.price)&(out.price>0)&np.isfinite(out.carpet_area_sqft)&(out.carpet_area_sqft>0)]
    # Exact cloned rows after parsing also removed before partitioning; no split leakage.
    return out.drop_duplicates().reset_index(drop=True)

def pipeline(reg):
    prep=ColumnTransformer([
      ('num',Pipeline([('imputer',SimpleImputer(strategy='median')),('scale',StandardScaler())]),NUM),
      ('cat',Pipeline([('imputer',SimpleImputer(strategy='most_frequent')),('encoder',OneHotEncoder(handle_unknown='ignore'))]),CAT)])
    return Pipeline([('prep',prep),('model',reg)])

def metrics(y,p):
    return {'mae_inr':float(mean_absolute_error(y,p)), 'rmse_inr':float(root_mean_squared_error(y,p)), 'r2':float(r2_score(y,p))}

def run(csv:Path, source:str):
    raw=pd.read_csv(csv); d=clean(raw)
    # Validation chooses the model. The test set stays untouched until selection is over.
    develop,test=train_test_split(d,test_size=.20,random_state=42)
    train,val=train_test_split(develop,test_size=.25,random_state=43)
    locs=train['location_grouped'].value_counts().head(50).index.tolist()
    def group(x):
        x=x.copy(); x.loc[~x.location_grouped.isin(locs),'location_grouped']='other'; return x
    train,val,test,develop=map(group,(train,val,test,develop))
    def candidates():
        return {'Median baseline':DummyRegressor(strategy='median'), 'Linear regression':LinearRegression(),
                'Random forest':RandomForestRegressor(n_estimators=120,max_depth=16,min_samples_leaf=3,random_state=42,n_jobs=2)}
    scores={}
    for name,reg in candidates().items():
        m=pipeline(reg).fit(train[FEATURES],train.price)
        scores[name]=metrics(val.price,m.predict(val[FEATURES]))
    winner=min(scores,key=lambda n: scores[n]['mae_inr'])
    # Keep mapping frozen; then refit selected model on train+validation only.
    m=pipeline(candidates()[winner]).fit(develop[FEATURES],develop.price)
    pred=m.predict(test[FEATURES]); report=metrics(test.price,pred)
    test_baseline=metrics(test.price,np.full(len(test),develop.price.median()))
    modeldir=ROOT/'backend/models'; modeldir.mkdir(exist_ok=True)
    model_file=modeldir/'house_price.pkl'
    joblib.dump(m,model_file)
    # Derive scenario support from the final development split and fitted encoder,
    # not the holdout or a stale frontend list from an earlier training run.
    ranges={name:[float(develop[name].min()),float(develop[name].max())] for name in NUM}
    encoder=m.named_steps['prep'].named_transformers_['cat'].named_steps['encoder']
    learned={name:sorted(map(str,choices)) for name,choices in zip(CAT,encoder.categories_)}
    categories={api:learned[feature] for api,feature in {
      'furnishing':'Furnishing','transaction':'Transaction','ownership':'Ownership',
      'facing':'facing','overlooking':'overlooking','status':'Status'}.items()}
    metadata={'data_source':source,'model_name':winner,'raw_rows':len(raw),'usable_rows':len(d),'train_rows':len(train),'validation_rows':len(val),'test_rows':len(test),'validation_scores':scores,'test_metrics':report,'test_median_baseline':test_baseline,
      'schema_version':1,'numeric_ranges':ranges,'area_range_sqft':ranges['carpet_area_sqft'],
      'locations':learned['location_grouped'],'categories':categories,
      'source_sha256':hashlib.sha256(csv.read_bytes()).hexdigest(),
      'model_sha256':hashlib.sha256(model_file.read_bytes()).hexdigest(),
      'sklearn_version':sklearn.__version__,
      'selection_metric':'validation MAE; final held-out test after selection','evaluation_limit':'Synthetic demonstration only; real-market validity not established' if source=='synthetic' else 'Random holdout, not a geographic or temporal generalization test'}
    # Write the descriptor last, so an interrupted/mixed bundle fails integrity checks.
    (modeldir/'locations.json').write_text(json.dumps(metadata['locations'],indent=2),encoding='utf-8')
    descriptor=modeldir/'metadata.json.tmp'
    descriptor.write_text(json.dumps(metadata,indent=2,allow_nan=False),encoding='utf-8')
    descriptor.replace(modeldir/'metadata.json')
    # Real evaluation visualization. Symlog keeps extreme and possible negative values visible.
    fig,(ax,bar)=plt.subplots(1,2,figsize=(12.8,6.5),gridspec_kw={'width_ratios':[1.55,1]},layout='constrained',facecolor='#f3f6f7')
    for a in (ax,bar): a.set_facecolor('#ffffff'); a.spines[['top','right']].set_visible(False)
    ax.scatter(test.price/1e5,pred/1e5,c='#1f7985',alpha=.45,s=18,edgecolors='none'); lower=min(test.price.min(),pred.min())/1e5; upper=max(test.price.max(),pred.max())/1e5
    ax.plot([lower,upper],[lower,upper],ls='--',color='#d27a35',label='Perfect prediction'); ax.set_xscale('symlog',linthresh=10);ax.set_yscale('symlog',linthresh=10)
    ax.set(title='Predicted vs actual',xlabel='Actual price (lakh INR; symlog)',ylabel='Predicted price (lakh INR; symlog)');ax.grid(alpha=.12);ax.legend(loc='upper left',frameon=False)
    values=[report['mae_inr']/1e5,test_baseline['mae_inr']/1e5];labels=['Selected model','Median baseline'];bars=bar.barh(labels,values,color=['#18796f','#91a7b1'],height=.42);bar.invert_yaxis();bar.set_xlim(0,max(values)*1.27);bar.set_xlabel('MAE (lakh INR; lower is better)');bar.set_title('Held-out error comparison');bar.bar_label(bars,labels=[f'{v:.1f}' for v in values],padding=6,fontsize=13,fontweight='bold');bar.grid(axis='x',alpha=.12)
    fig.suptitle(f'Housing estimate experiment | {source.upper()} data\n{winner}  ·  Test R² = {report["r2"]:.3f}  ·  {len(test):,} held-out rows',fontsize=17,fontweight='bold',color='#12323d')
    fig.savefig(ROOT/'docs/test_predictions.png',dpi=145);plt.close(fig)
    print(json.dumps(metadata,indent=2))
    return metadata

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--csv',type=Path,required=True);ap.add_argument('--source',choices=['synthetic','real'],required=True);a=ap.parse_args();run(a.csv,a.source)
