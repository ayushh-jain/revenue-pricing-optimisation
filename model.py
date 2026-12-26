"""Multinomial logit for four mutually exclusive brands within a purchase."""
import numpy as np
import pandas as pd
from scipy.optimize import minimize
from scipy.special import softmax, log_softmax
from scipy.stats import t
from prepare import BRANDS, ROOT

OUT = ROOT/'results'
NAMES = ['Price', 'Newspaper feature', 'Hiland', 'Weight Watchers', 'Yoplait']


def load():
    d = pd.read_csv(ROOT/'choices.csv').sort_values(['obsID','alt'])
    assert not d.isna().any().any() and d.id.nunique() == 100
    assert len(d) == 9648 and d.obsID.nunique() == 2412
    assert d.groupby('obsID').id.nunique().eq(1).all()
    assert d.groupby('obsID').size().eq(4).all()
    assert np.all(d.brand.to_numpy().reshape(-1,4) == BRANDS)
    assert d.choice.isin([0,1]).all() and d.feat.isin([0,1]).all()
    assert np.isfinite(d.price).all() and d.price.gt(0).all()
    y = d.choice.to_numpy().reshape(-1,4)
    assert (y.sum(axis=1)==1).all()
    X = np.column_stack([d.price,d.feat,*(d.brand.eq(k) for k in BRANDS[1:])])
    return X.astype(float).reshape(-1,4,5), y, d.id.to_numpy()[::4]


def loss(b, X, y):
    lp = log_softmax(X@b, axis=1)
    g = np.einsum('ij,ijk->k', np.exp(lp)-y, X)
    return -np.sum(y*lp)/len(y), g/len(y)


def fit(X,y):
    result = minimize(loss, np.zeros(X.shape[-1]), args=(X,y), jac=True,
                      method='BFGS', options={'gtol':1e-8,'maxiter':500})
    if not np.isfinite(result.fun) or np.max(abs(result.jac)) > 1e-7:
        raise RuntimeError(result.message)
    return result.x


def coefficients(X,y,ids,b):
    # Sandwich covariance with one score sum per household.
    p = softmax(X@b,axis=1)
    centred = X - (X*p[:,:,None]).sum(axis=1,keepdims=True)
    h = np.einsum('ij,ijk,ijl->kl',p,centred,centred)
    inv = np.linalg.inv(h)
    scores = np.einsum('ij,ijk->ik',y-p,X)
    groups = np.array([scores[ids==i].sum(axis=0) for i in np.unique(ids)])
    g = len(groups)
    cov = (g/(g-1))*inv@(groups.T@groups)@inv
    se = np.sqrt(np.diag(cov))
    width = t.ppf(.975,g-1)*se
    return pd.DataFrame(dict(term=NAMES,estimate=b,household_se=se,
                             lower95=b-width,upper95=b+width))


def validate(X,y,ids):
    handles = np.random.default_rng(42).permutation(np.unique(ids))
    p, base = np.zeros_like(y,dtype=float), np.zeros_like(y,dtype=float)
    fold = np.zeros(len(y),dtype=int)
    for i,held in enumerate(np.array_split(handles,5),1):
        test = np.isin(ids,held)
        assert not set(ids[test]).intersection(ids[~test])
        p[test] = softmax(X[test]@fit(X[~test],y[~test]),axis=1)
        base[test] = y[~test].mean(axis=0)
        fold[test] = i
    assert (fold>0).all() and np.allclose(p.sum(axis=1),1)
    rows = []
    for label, prob in [('Training shares', base), ('MNL', p)]:
        for k in range(6):
            mask = fold==k if k else fold>0
            outcome, pred = y[mask], prob[mask]
            rows.append([label,k or 'pooled',len(outcome),-np.sum(outcome*np.log(pred))/len(outcome),
                         (outcome.argmax(1)==pred.argmax(1)).mean()])
    return p,pd.DataFrame(rows,columns=['model','fold','purchases','log_loss','accuracy'])


def scenarios(X,b):
    # One price changes at a time. Each occasion still yields one purchase.
    p = softmax(X@b,axis=1)
    price = X[:,:,0]
    rows = []
    for j,name in enumerate(BRANDS):
        own = np.average(b[0]*price[:,j]*(1-p[:,j]), weights=p[:,j])
        for pct in [-10,-5,0,5,10]:
            new = X.copy()
            new[:,j,0] *= 1+pct/100
            q = softmax(new@b,axis=1)
            brand_index = 100*(q[:,j]*new[:,j,0]).sum()/(p[:,j]*price[:,j]).sum()
            category_index = 100*(q*new[:,:,0]).sum()/(p*price).sum()
            outside = np.mean((new[:,j,0]<price[:,j].min())|(new[:,j,0]>price[:,j].max()))
            rows.append([name,pct,own,p[:,j].mean(),q[:,j].mean(),brand_index,
                         category_index,outside,*q.mean(0)])
    return pd.DataFrame(rows,columns=['changed_brand','price_change_pct','elasticity',
        'base_share','new_share','brand_sales_index','category_sales_index',
        'fraction_outside_brand_range',*BRANDS])


def main():
    OUT.mkdir(exist_ok=True)
    X,y,ids = load()
    pred,validation = validate(X,y,ids)
    b = fit(X,y)
    print('Log likelihood',-len(y)*loss(b,X,y)[0])
    tables = dict(coefficients=coefficients(X,y,ids,b),validation=validation,
                  shares=pd.DataFrame(dict(brand=BRANDS, purchases=y.sum(0),
                                           observed=y.mean(0), held_out=pred.mean(0))),
                  scenarios=scenarios(X,b))
    for name,table in tables.items():
        table.to_csv(OUT/(name+'.csv'),index=False,float_format='%.9f')
        print(table.to_string(index=False) if name!='scenarios' else table.iloc[:, :8].round(4))


if __name__ == '__main__':
    main()
