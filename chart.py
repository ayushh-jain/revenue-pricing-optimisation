"""Plot the revenue trade-off for a retailer and a brand."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd
from model import OUT

s = pd.read_csv(OUT/'scenarios.csv')
s = s[s.price_change_pct == -5].sort_values('brand_sales_index',ascending=False)
ink, teal, rust = '#152e40','#007569','#b54b29'
fig,ax = plt.subplots(figsize=(11,5.2))
fig.subplots_adjust(left=.205,bottom=.2,top=.695,right=.95)
fig.text(.055,.91,'GROCERY PRICING     /     FOUR-BRAND CHOICE MODEL',size=10,weight='bold',color=teal)
fig.text(.055,.815,'A discount can lift brand sales while the category loses',size=19,weight='bold',color=ink)
fig.text(.055,.747,'Modelled change in sales value for a 5% price cut on one brand at a time',size=12,color=ink)
ax.axvline(0,color=ink,lw=.9)
for i,row in enumerate(s.itertuples()):
    for field,c in [('brand_sales_index',teal), ('category_sales_index',rust)]:
        v = getattr(row,field)-100
        ax.barh(i,v,height=.48,color=c)
        ax.text(v+(.13 if v>0 else -.13),i,f'{v:+.2f}%',va='center',ha='left' if v>0 else 'right',color=c,weight='bold')
ax.set_yticks(range(4),s.changed_brand.map(dict(yoplait='Yoplait',weight='Weight Watchers',dannon='Dannon',hiland='Hiland')))
ax.set_xlim(-4.3,9.5)
ax.invert_yaxis()
ax.set_xticks([])
ax.spines[:].set_visible(False)
ax.tick_params(length=0,labelsize=12,colors=ink)
fig.text(.055,.115,'Category total',color=rust,weight='bold',size=11)
fig.text(.245,.115,'Discounted brand',color=teal,weight='bold',size=11)
fig.text(.055,.047,'Source   Jain et al. (1994)   /   2,412 purchases   /   One unit per occasion, fixed category volume. Scenarios are estimates.',size=10,color=ink)
fig.savefig(OUT/'pricing.png',dpi=160)
