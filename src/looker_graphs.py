"""Graphical summaries for the report. Native data components sit below each plot."""
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.transforms import Bbox
import pandas as pd
import numpy as np
from PIL import Image
dest=Path('looker_studio/panels')
navy='#0B142C'; fg='#F5F8FF'; subdued='#B2C4E1'; cyan='#69BBFF'; purple='#BEA3FF'; red='#FF8291'; mint='#58DDB1'
def load(s):return pd.read_csv('reports/'+s+'.csv')
def label(x,y,s,size=12,c=fg,b=False,align='left'):
    fig.text(x,y,s,fontsize=size,color=c,weight='bold' if b else 'normal',ha=align,va='center')
def start(i,title,detail,metrics,legend):
    global fig,ax
    fig=plt.figure(figsize=(14,7.5),facecolor='white')
    fig.add_artist(plt.Rectangle((0,.565),1,.435,color=navy,zorder=-5,transform=fig.transFigure))
    label(.033,.947,'Z I P P T O    /    NIGHT OWL      •      0'+str(i),10,purple,True)
    label(.033,.873,title,19,fg,True)
    for k,(name,value,color) in enumerate(metrics):
        x=.033+.185*(k%2); y=.779-.115*(k//2)
        label(x,y,name,10,subdued)
        label(x,y-.047,value,17,color,True)
    label(.455,.947,legend,11,fg,True)
    ax=fig.add_axes([.486,.643,.473,.245],facecolor=navy)
    ax.tick_params(colors=subdued,labelsize=10,length=0,pad=6)
    ax.spines[:].set_visible(False)
    ax.grid(axis='y',color='#233453',lw=.8);ax.set_axisbelow(True)
    label(.04,.523,detail,14,navy,True)
    label(.958,.523,'FIXED SUMMARY ABOVE     /     INTERACTIVE DETAIL BELOW',10,'#526688',True,'right')
def end(i):
    # Markdown needs the plot alone. Looker Studio places its tables on the lower canvas.
    if i < 7:
        bounds = Bbox.from_extents(0, 7.5 * .565, 14, 7.5)
        fig.savefig(dest/f'Summary0{i}.png', dpi=120, bbox_inches=bounds)
    fig.savefig(dest/f'Graph0{i}.png',dpi=150)
    plt.close(fig)
c=load('city_profitability').sort_values('cm')
s=c.sum(numeric_only=True)
w=load('weekly').query("band=='Night'")
start(1,'Night orders lost ₹24.36 each','Orders and contribution by city',[('Night deliveries',f'{s.orders:,.0f}',fg),('Contribution',f'−₹{abs(s.cm)/1e5:.2f} lakh',red),('On time',f'{s.on_time/s.orders:.1%}',mint),('Trial length','8 weeks',cyan)],'Weekly night contribution   /   ₹ thousands')
ax.bar(w.week_no,w.cm/1000,color=red,width=.59)
ax.set_ylim(-115,0);ax.set_xticks(range(1,9),['W'+str(i) for i in range(1,9)])
for x,v in zip(w.week_no,w.cm/1000):ax.text(x,v-4,f'{v:.1f}',color=fg,ha='center',va='top',fontsize=10)
end(1)
hr=load('hourly_profitability')
start(2,'Store costs erased the margin','Hourly economics  /  IST',[('Net revenue',f'₹{s.revenue/1e5:.2f} lakh',fg),('Before store costs',f'₹{s.variable_cm/1e5:.2f} lakh',mint),('Store costs',f'₹{s.fixed_cost/1e5:.2f} lakh',red),('Break-even orders',f'{np.ceil(s.fixed_cost*s.orders/s.variable_cm):,.0f}',cyan)],'Hourly contribution   /   ₹ thousands')
ax.bar(hr.hr-.18,hr.variable_cm/1000,width=.35,color=mint,label='Before store costs')
ax.bar(hr.hr+.18,hr.cm/1000,width=.35,color=red,label='After store costs')
ax.axhline(0,color=subdued,lw=.7)
ax.set_xticks(range(4),['00:00','01:00','02:00','03:00'])
ax.legend(frameon=False,labelcolor=fg,fontsize=9,loc='upper right')
end(2)
e=load('experiment_results').set_index('metric')
w=load('weekly_experiment_results').query("metric=='orders'")
start(3,'The fee waiver effect faded','Experiment results  /  all assigned users',[('Assigned users','42,000',fg),('Order frequency',f"{e.loc['orders','lift_pct']:+.1f}%",mint),('Conversion change',f"{100*e.loc['conversion','difference']:+.2f} pp",cyan),('Variable CM per user',f"−₹{abs(e.loc['incremental','difference']):.2f}",red)],'Night orders per 100 assigned users   /   weekly')
for offset,col,color,name in [(-.18,'treatment',purple,'Fee waiver'),(.18,'control',cyan,'Control')]:
    ax.bar(w.week+offset,w[col]*100,color=color,width=.34,label=name)
ax.set_xticks(range(1,9),['W'+str(i) for i in range(1,9)]);ax.set_ylim(0,15)
ax.legend(loc='upper right',ncol=2,frameon=False,labelcolor=fg,fontsize=10)
end(3)
co=load('cohorts').query('cohort>0')
start(4,'Repeat by adoption week','Customer cohorts  /  later cohorts had less time to repeat',[('Night adopters',f'{co.customers.sum():,}',fg),('Repeat rate',f'{np.average(co.repeat,weights=co.customers):.1%}',cyan),('Day order effect',f"{e.loc['change','difference']:+.3f}",purple),('Effect p-value',f"{e.loc['change','p']:.3f}",fg)],'Repeat purchase rate by first night order week   /   %')
ax.bar(co.cohort,100*co.repeat,color=purple,width=.59)
for x,v in zip(co.cohort,co.repeat*100):ax.text(x,v+3,f'{v:.0f}%',color=fg,ha='center',fontsize=10)
ax.set_ylim(0,115);ax.set_xticks(range(1,9),['W'+str(i) for i in range(1,9)])
end(4)
h=load('history').iloc[:,1:].sum(axis=1)
f=load('demand_forecast').query("city=='Overall'")
city=load('forecast_weekly').query("city!='Overall'").groupby('city').forecast.sum().sort_values(ascending=False)
start(5,f'{f.forecast.sum():,.0f} expected night orders','Daily demand  /  23 Nov – 20 Dec 2026 forecast',[(k,f'{v:,.0f}',cyan) for k,v in city.items()],'Daily night orders   /   shaded 95% forecast interval')
ax.plot(range(56),h,color=cyan,lw=2,label='Observed')
ax.fill_between(range(56,84),f.low,f.high,color=purple,alpha=.23)
ax.plot(range(56,84),f.forecast,color=purple,lw=2,label='Forecast')
ax.axvline(55.5,color=subdued,lw=1,ls='--')
ax.set_xticks(range(0,84,14),pd.date_range('2026-09-28',periods=6,freq='14D').strftime('%d %b'))
ax.legend(loc='upper right',frameon=False,labelcolor=fg,ncol=2,fontsize=9)
end(5)
q=load('data_quality_audit')
start(6,'From records to deliveries','Audit findings  /  affected records',[('Raw transactions',f'{q.original.max():,}',fg),('Delivered orders',f'{q.final.max():,}',mint),('Records removed',f'{q.original.max()-q.final.max():,}',red),('Retained',f'{q.final.max()/q.original.max():.1%}',cyan)],'Why 23,268 rows were excluded from the delivery count')
a=q.set_index('issue').loc[['Refunds','Cancellations','Duplicate IDs','Test records'],'affected']
ax.bar(range(4),a,color=[cyan,purple,red,mint],width=.61)
ax.set_xticks(range(4),['Refund rows','Cancelled','Duplicate IDs','Test orders']);ax.set_ylim(0,12000)
for j,v in enumerate(a):ax.text(j,v+400,f'{v:,}',color=fg,ha='center',fontsize=10)
end(6)
fig=plt.figure(figsize=(14,1.35),facecolor=navy)
label(.022,.73,'Store performance',17,fg,True)
label(.022,.34,'Official questions pending  •  Explore stores below',10,subdued)
label(.38,.72,'Night loss by city',11,fg,True)
label(.38,.34,'Full trial  /  ₹ thousands',10,subdued)
ax=fig.add_axes([.642,.08,.32,.84],facecolor=navy)
ax.barh(c.city,-c.cm/1000,color=red,height=.55)
ax.set_xlim(0,360);ax.set_xticks([]);ax.tick_params(colors=fg,labelsize=9,length=0)
ax.spines[:].set_visible(False)
for j,v in enumerate(-c.cm/1000):ax.text(v+6,j,f'{v:.1f}',va='center',color=fg,fontsize=9)
end(7)
proof=Image.new('RGB',(1400,740),'#eee')
for i in range(1,8):
    pic=Image.open(dest/f'Graph0{i}.png');pic.thumbnail((696,373))
    proof.paste(pic.crop((0,0,696,min(180,pic.height))),(((i-1)%2)*700,((i-1)//2)*184))
proof.save(dest/'graph_preview.png')

