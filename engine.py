# 📡 Trading signals: https://194-242-56-10.sslip.io/m/gh
"""Daily, single-series demand forecasting with chronological validation."""
import io
import numpy as np
import pandas as pd
from sklearn.ensemble import ExtraTreesRegressor

CONFIG = dict(name='DemandIQ', title='Demand forecast', action='Forecast',
              description='Compare a recursive forecast with last week’s demand across held-out periods.',
              accept='.csv', query='14', prompt='Forecast horizon in days · 1 to 28',
              modes=['Extra trees','Seasonal naïve','XGBoost','LSTM'])


def observations(files):
    if not files:
        t=np.arange(252)
        values=90+.22*t+16*np.sin(2*np.pi*t/7)+np.random.default_rng(14).normal(0,5,len(t))
        return pd.Timestamp('2026-09-09'),np.round(values)
    frame=pd.read_csv(io.BytesIO(files[0][1]), nrows=5001)
    if not {'date','units'}.issubset(frame) or not 140<=len(frame)<=5000:
        raise ValueError('Provide 140–5000 daily rows with date and units.')
    dates=pd.to_datetime(frame.date,format='%Y-%m-%d')
    y=frame.units.to_numpy(float)
    if dates.isna().any() or not dates.diff().iloc[1:].eq(pd.Timedelta(days=1)).all():
        raise ValueError('Sort dates and fill missing days first.')
    if not np.isfinite(y).all() or (y<0).any():
        raise ValueError('Use finite, nonnegative daily demand.')
    return dates.iloc[-1],y


def features(history):
    return [history[-1],history[-7],history[-14],history[-28],
            np.mean(history[-7:]),np.mean(history[-28:]),len(history)%7]


def predict(y, horizon, mode):
    if mode=='Seasonal naïve':
        return np.resize(y[-7:],horizon)
    if mode=='LSTM':
        from recurrent import forecast
        return forecast(y,horizon)
    if mode=='XGBoost':
        from xgboost import XGBRegressor
        model=XGBRegressor(n_estimators=70,max_depth=3,learning_rate=.1,n_jobs=1,random_state=17)
    else:
        model=ExtraTreesRegressor(n_estimators=50,min_samples_leaf=2,random_state=21,n_jobs=1)
    model.fit([features(y[:t]) for t in range(28,len(y))],y[28:])
    history=list(y)
    for _ in range(horizon):
        history.append(max(0,float(model.predict([features(history)])[0])))
    return np.array(history[-horizon:])


def backtest(y, horizon, mode):
    errors, baseline=[],[]
    for cut in range(len(y)-3*horizon,len(y),horizon):
        truth=y[cut:cut+horizon]
        errors.extend(abs(predict(y[:cut],horizon,mode)-truth))
        baseline.extend(abs(predict(y[:cut],horizon,'Seasonal naïve')-truth))
    return np.array(errors),np.array(baseline)


def analyze(files,query,mode):
    horizon=int(query)
    if not 1<=horizon<=28:
        raise ValueError('Choose 1 to 28 days.')
    end,y=observations(files)
    errors,base=backtest(y,horizon,mode)
    width=np.quantile(errors,.90)
    prediction=predict(y,horizon,mode)
    rows=[]
    for i,p in enumerate(prediction,1):
        day=(end+pd.Timedelta(days=i)).date().isoformat()
        rows.append([day,round(float(p),1),round(max(0.,float(p-width)),1),round(float(p+width),1)])
    comparison='lower' if errors.mean()<base.mean() else 'higher' if errors.mean()>base.mean() else 'equal'
    return dict(heading=f'{horizon}-day outlook',rows=rows,chart=[r[:2] for r in rows],
                columns=['Date','Expected','Low','High'],
                metrics={'Total units':f'{prediction.sum():,.0f}','Model MAE':round(float(errors.mean()),2),
                         'Seasonal MAE':round(float(base.mean()),2)},
                summary=f'{mode} recorded {comparison} mean absolute error relative to the seasonal benchmark across three test windows.',
                note='Bands use the pooled 90th percentile of absolute backtest errors. Coverage may change with seasonality or drift.')
