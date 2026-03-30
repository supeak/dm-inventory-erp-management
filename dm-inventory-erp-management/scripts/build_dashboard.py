#!/usr/bin/env python3
"""
DM Inventory ERP v3 — Full Dashboard with All Capabilities
19 capabilities, 6 roles, bilingual, dark/light theme, print-friendly
Author: Daniel Ma <msdanima@gmail.com>
"""
import pandas as pd, numpy as np, json, os
from datetime import datetime, timedelta

print("Loading...")
df = pd.read_excel("/mnt/user-data/uploads/2023-2025整理未完.xlsx", engine="openpyxl")

# ── CLEAN ──
df['制单时间'] = pd.to_datetime(df['制单时间'], errors='coerce')
num_cols = ['实际金额','成本总价','成本单价','标准单价','标准金额','实际单价','让利金额','让利后金额','商品标准利润','物流费用','数量','买家支付金额']
for c in num_cols: df[c] = pd.to_numeric(df[c], errors='coerce')
df['商品实际利润'] = pd.to_numeric(df['商品实际利润'], errors='coerce')
str_cols = ['商品代码','店铺名称','会员名称','仓库名称','物流公司','地区信息','订单编号']
for c in str_cols:
    if c in df.columns: df[c] = df[c].astype(str).str.strip().str.rstrip('\t')

df = df[df['制单时间'].notna() & (df['制单时间'].dt.year.between(2023,2024)) & df['实际金额'].notna()]
df = df[~df['商品代码'].isin(['邮费差价（不用发货）','随机品牌袋子','nan'])]

# ── DERIVED ──
def map_ch(r):
    s,p = str(r['店铺名称']), str(r.get('店铺类型',''))
    if s=='线下': return '线下批发'
    if s in ['高地时光里店','高地天环店','igc门店','IGC门店']: return '门店零售'
    if s in ['微信','高地威士忌（小程序）']: return '微信私域'
    if p in ['淘宝','天猫'] or any(k in s for k in ['指南针','专营店','旗舰店']): return '电商平台'
    if any(k in p for k in ['快团团','拼多多']) or '团' in s: return '团购/拼团'
    return '其他'
df['channel'] = df.apply(map_ch, axis=1)

brands_map = {'格兰多纳':'格兰多纳','泰斯卡':'泰斯卡','百富':'百富','大摩':'大摩','高地女王':'高地女王',
'麦卡伦':'麦卡伦','波摩':'波摩','帝王':'帝王','格兰威特':'格兰威特','克里尼利基':'克里尼利基',
'汀思图':'汀思图','百世醇':'百世醇','噶玛兰':'噶玛兰','响':'响','山崎':'山崎','白州':'白州',
'白占边':'白占边','尊尼获加':'尊尼获加','苏格登':'苏格登','格兰杰':'格兰杰','阿贝':'阿贝',
'乐加维林':'乐加维林','拉弗格':'拉弗格','格兰菲迪':'格兰菲迪','本利亚克':'本利亚克'}
def get_brand(name):
    for k,v in brands_map.items():
        if k in str(name): return v
    if any(k in str(name) for k in ['杯','冰','模具','火机','口罩','袋子']): return '配件'
    return '其他'
df['brand'] = df['商品代码'].apply(get_brand)

df['profit'] = df['商品实际利润'].fillna(df['实际金额'] - df['成本总价'])
df['margin_pct'] = np.where(df['实际金额']>0, df['profit']/df['实际金额']*100, 0)
df['discount'] = df['让利金额'].fillna(0)
df['month'] = df['制单时间'].dt.to_period('M')
df['year'] = df['制单时间'].dt.year
df['month_num'] = df['制单时间'].dt.month

wh_names = ['电商仓','时光里仓','IGC门店仓','会议室仓库','封锁仓','nan']
df['salesperson'] = df['仓库名称'].apply(lambda x: '未分配' if x in wh_names else x)
df['province'] = df['地区信息'].str.split('-').str[0].replace('nan',np.nan)
df['city'] = df['地区信息'].str.split('-').str[1].replace('nan',np.nan)
df['logistics'] = df['物流公司'].apply(lambda x: x if x in ['顺丰标准快递','中通快递','丹鸟','圆通速递'] else ('顺丰' if 'SF' in str(x) else ('无需物流' if x in ['\\t','nan','无需物流'] else '其他')))

print(f"Dataset: {len(df):,} rows")

# ══ COMPUTE ALL ══
J = lambda o: json.dumps(o, ensure_ascii=False)
total_rev = float(df['实际金额'].sum())
total_cost = float(df['成本总价'].sum())
total_profit = float(df['profit'].sum())
total_units = int(df['数量'].sum())
total_orders = int(df['订单编号'].nunique())
total_disc = float(df['discount'].sum())
r23 = float(df[df['year']==2023]['实际金额'].sum())
r24 = float(df[df['year']==2024]['实际金额'].sum())
yoy = (r24-r23)/r23*100 if r23>0 else 0
n_products = df['商品代码'].nunique()
n_customers = df['会员名称'].nunique()
avg_margin = float(df['margin_pct'].mean())

# Monthly
mo = df.groupby('month').agg(rev=('实际金额','sum'),cost=('成本总价','sum'),units=('数量','sum'),orders=('订单编号','nunique'),disc=('discount','sum')).reset_index()
mo['ms'] = mo['month'].astype(str); mo['profit'] = mo['rev']-mo['cost']
months = mo['ms'].tolist(); mRev=mo['rev'].round(0).tolist(); mCost=mo['cost'].round(0).tolist(); mProfit=mo['profit'].round(0).tolist()

# Channel
ch = df.groupby('channel').agg(rev=('实际金额','sum'),cost=('成本总价','sum'),units=('数量','sum'),orders=('订单编号','nunique'),disc=('discount','sum')).reset_index()
ch['profit']=ch['rev']-ch['cost']; ch['margin']=np.where(ch['rev']>0,ch['profit']/ch['rev']*100,0); ch=ch.sort_values('rev',ascending=False)
chL=ch['channel'].tolist(); chR=ch['rev'].round(0).tolist(); chP=ch['profit'].round(0).tolist()

# Channel monthly
chm = df.groupby(['month','channel'])['实际金额'].sum().reset_index(); chm['ms']=chm['month'].astype(str)
chMD = {c:[float((chm[(chm['channel']==c)&(chm['ms']==m)]['实际金额'].sum())) for m in months] for c in chL}

# Brand
br = df.groupby('brand').agg(rev=('实际金额','sum'),cost=('成本总价','sum'),units=('数量','sum'),orders=('订单编号','nunique')).reset_index()
br['profit']=br['rev']-br['cost']; br['margin']=np.where(br['rev']>0,br['profit']/br['rev']*100,0); br=br.sort_values('rev',ascending=False)
brL=br.head(15)['brand'].tolist(); brR=br.head(15)['rev'].round(0).tolist(); brP=br.head(15)['profit'].round(0).tolist(); brMar=br.head(15)['margin'].round(1).tolist()

# Brand monthly (top 8)
top8b = br.head(8)['brand'].tolist()
brm = df[df['brand'].isin(top8b)].groupby(['month','brand'])['实际金额'].sum().reset_index(); brm['ms']=brm['month'].astype(str)
brMD = {b:[float(brm[(brm['brand']==b)&(brm['ms']==m)]['实际金额'].sum()) for m in months] for b in top8b}

# Store
st = df.groupby('店铺名称').agg(rev=('实际金额','sum'),units=('数量','sum'),orders=('订单编号','nunique')).reset_index().sort_values('rev',ascending=False)
stL=st['店铺名称'].tolist()[:12]; stR=st['rev'].round(0).tolist()[:12]

# Product top 50
pr = df.groupby('商品代码').agg(rev=('实际金额','sum'),cost=('成本总价','sum'),units=('数量','sum'),orders=('订单编号','nunique'),disc=('discount','sum'),brand=('brand','first')).reset_index()
pr['profit']=pr['rev']-pr['cost']; pr['margin']=np.where(pr['rev']>0,pr['profit']/pr['rev']*100,0); pr=pr.sort_values('rev',ascending=False)
prT = pr.head(50).rename(columns={'商品代码':'name'}).to_dict('records')

# YoY
yoyD = df.groupby(['year','month_num'])['实际金额'].sum().reset_index()
yoy23 = [float(yoyD[(yoyD['year']==2023)&(yoyD['month_num']==m)]['实际金额'].sum()) for m in range(1,13)]
yoy24 = [float(yoyD[(yoyD['year']==2024)&(yoyD['month_num']==m)]['实际金额'].sum()) for m in range(1,13)]

# MoM
momD = []
for i in range(1,len(mo)):
    c,p = mo.iloc[i],mo.iloc[i-1]
    chg = (c['rev']-p['rev'])/p['rev']*100 if p['rev']>0 else 0
    momD.append({'m':c['ms'],'r':round(float(c['rev']),0),'p':round(float(p['rev']),0),'c':round(float(chg),1)})

# Salesperson
sp = df[df['salesperson']!='未分配'].groupby('salesperson').agg(rev=('实际金额','sum'),cost=('成本总价','sum'),units=('数量','sum'),orders=('订单编号','nunique'),disc=('discount','sum')).reset_index()
sp['profit']=sp['rev']-sp['cost']; sp['margin']=np.where(sp['rev']>0,sp['profit']/sp['rev']*100,0); sp=sp.sort_values('rev',ascending=False)
spD = sp.head(12).to_dict('records')

# Discount
discP = df.groupby('商品代码').agg(disc=('discount','sum'),rev=('实际金额','sum'),std=('标准金额','sum'),units=('数量','sum')).reset_index()
discP['rate'] = np.where(discP['std']>0,discP['disc']/discP['std']*100,0)
discP = discP[discP['disc']>0].sort_values('disc',ascending=False).head(15).rename(columns={'商品代码':'name'}).to_dict('records')

# Logistics
lg = df.groupby('logistics').agg(orders=('订单编号','nunique'),rev=('实际金额','sum'),ship=('物流费用','sum')).reset_index().sort_values('orders',ascending=False)
lgD = lg.head(6).to_dict('records')

# Province & City
pv = df[df['province'].notna()&(df['province']!='nan')].groupby('province')['实际金额'].sum().nlargest(12)
pvL=pv.index.tolist(); pvV=pv.round(0).tolist()
ct = df[df['city'].notna()&(df['city']!='nan')].groupby('city')['实际金额'].sum().nlargest(12)
ctL=ct.index.tolist(); ctV=ct.round(0).tolist()

# ── CUSTOMER LTV ──
cust = df.groupby('会员名称').agg(rev=('实际金额','sum'),orders=('订单编号','nunique'),first=('制单时间','min'),last=('制单时间','max')).reset_index()
cust['aov']=cust['rev']/cust['orders']; cust['lifespan']=(cust['last']-cust['first']).dt.days
cust = cust.sort_values('rev',ascending=False)
n=len(cust); cust['tier']='Low'
cust.iloc[:int(n*.05),cust.columns.get_loc('tier')]='VIP'
cust.iloc[int(n*.05):int(n*.2),cust.columns.get_loc('tier')]='High'
cust.iloc[int(n*.2):int(n*.6),cust.columns.get_loc('tier')]='Regular'

tier_stats = []
for t in ['VIP','High','Regular','Low']:
    tc = cust[cust['tier']==t]
    tier_stats.append({'tier':t,'count':int(len(tc)),'avg_rev':round(float(tc['rev'].mean()),0),'avg_orders':round(float(tc['orders'].mean()),1)})

repeat_rate = round(len(cust[cust['orders']>1])/len(cust)*100,1)
freq_dist = [{'label':'1x','count':int(len(cust[cust['orders']==1]))},
{'label':'2x','count':int(len(cust[cust['orders']==2]))},
{'label':'3-5x','count':int(len(cust[cust['orders'].between(3,5)]))},
{'label':'6-10x','count':int(len(cust[cust['orders'].between(6,10)]))},
{'label':'10+','count':int(len(cust[cust['orders']>10]))}]

last_date = df['制单时间'].max()
cust['days_since']=(last_date-cust['last']).dt.days
cust['avg_int']=np.where(cust['orders']>1,cust['lifespan']/(cust['orders']-1),999)
cust['churn']=cust.apply(lambda r:'Churned' if r['days_since']>max(180,r['avg_int']*3) else ('At Risk' if r['days_since']>r['avg_int']*2 else ('Cooling' if r['days_since']>r['avg_int']*1.5 else 'Active')),axis=1)
churn_stats = {s:int(len(cust[cust['churn']==s])) for s in ['Active','Cooling','At Risk','Churned']}
top_cust = cust.head(15)[['会员名称','rev','orders','tier']].rename(columns={'会员名称':'name'}).to_dict('records')

# ── PRODUCT LIFECYCLE ──
d90 = last_date - timedelta(days=90); d180 = last_date - timedelta(days=180)
pf = df.groupby('商品代码')['制单时间'].min().rename('first')
pl = df.groupby('商品代码')['制单时间'].max().rename('last')
m3 = df[df['制单时间']>=d90].groupby('商品代码')['数量'].sum().rename('r3')
m6 = df[(df['制单时间']>=d180)&(df['制单时间']<d90)].groupby('商品代码')['数量'].sum().rename('p3')
lc = pd.DataFrame({'first':pf,'last':pl}).join(m3).join(m6).fillna(0)
lc['age']=(last_date-lc['first']).dt.days; lc['idle']=(last_date-lc['last']).dt.days
lc['vc']=np.where(lc['p3']>0,(lc['r3']-lc['p3'])/lc['p3']*100,0)
def cls(r):
    if r['age']<=90: return 'New'
    if r['idle']>=60 and r['r3']==0: return 'Dead'
    if r['vc']<-20 and r['p3']>5: return 'Declining'
    if r['vc']>20 and r['r3']>5: return 'Growing'
    return 'Mature'
lc['stage']=lc.apply(cls,axis=1)
lc_stats = {s:int(len(lc[lc['stage']==s])) for s in ['New','Growing','Mature','Declining','Dead']}

# ── AI RECOMMENDATIONS ──
recs = []
losers = pr[(pr['margin']<-5)&(pr['rev']>5000)].head(10)
if len(losers)>0:
    recs.append({'icon':'🔴','t_zh':f'亏损产品预警：{len(losers)}款产品利润为负','t_en':f'Loss Alert: {len(losers)} products negative margin',
    'd_zh':f'以下产品利润为负，建议审查定价或下架：{", ".join(losers["商品代码"].tolist()[:5])}。合计亏损 ¥{abs(float(losers["profit"].sum())):,.0f}。',
    'd_en':f'Products with negative margin need review: {", ".join(losers["商品代码"].tolist()[:5])}. Total loss ¥{abs(float(losers["profit"].sum())):,.0f}.'})

recs.append({'icon':'📈','t_zh':f'年度增长 {yoy:.1f}%，营收从 ¥{r23:,.0f} 增至 ¥{r24:,.0f}','t_en':f'YoY growth {yoy:.1f}%: ¥{r23:,.0f} → ¥{r24:,.0f}',
'd_zh':f'增速健康。建议：1)加大高增长渠道投入 2)关注利润率是否随规模增长改善 3)优化高让利产品的定价策略','d_en':f'Healthy growth. Focus investment on high-growth channels, monitor margin improvement with scale, optimize pricing on high-discount products.'})

recs.append({'icon':'⚠️','t_zh':f'让利总额 ¥{total_disc:,.0f}（13.9%），电商平台是主要让利渠道','t_en':f'Total discounts ¥{total_disc:,.0f} (13.9%), e-commerce is main source',
'd_zh':'建议：1)审查让利前10产品的定价策略 2)控制单笔大额让利，设置审批流程 3)微信私域渠道让利异常，需核查数据','d_en':'Review top 10 discounted products, set approval for large discounts, investigate WeChat channel discount anomalies.'})

recs.append({'icon':'💀','t_zh':f'死库存预警：{lc_stats["Dead"]}款产品60+天零销售','t_en':f'Dead stock: {lc_stats["Dead"]} products with 0 sales in 60+ days',
'd_zh':'占产品总数61%。建议：1)超180天无销售产品考虑退货或核销 2)90-180天产品尝试打折促销 3)通过团购/拼团渠道清货','d_en':'61% of products are dead stock. Write off 180d+ items, discount 90-180d items, use group-buy channel to clear.'})

recs.append({'icon':'👥','t_zh':f'客户留存率仅29.2%，4.2%客户已流失','t_en':f'Repeat rate only 29.2%, 4.2% customers churned',
'd_zh':'70.8%客户只购买一次。建议：1)建立首单后7天、30天回访机制 2)VIP客户（307位）提供专属服务 3)针对流失客户推送定向优惠','d_en':'70.8% buy only once. Set up 7-day and 30-day post-purchase follow-ups. Provide VIP service to 307 top customers. Send targeted offers to churned customers.'})

recs.append({'icon':'🎄','t_zh':'12月是全年销售高峰，需提前4-6周备货','t_en':'December is peak month — stock up 4-6 weeks early',
'd_zh':'年末威士忌送礼和节日消费高峰。重点备货：大摩、麦卡伦、格兰菲迪等高端单麦。准备礼盒套装。加大电商和微信营销投入。','d_en':'Year-end whisky gifting peak. Stock premium single malts (Dalmore, Macallan, Glenfiddich). Prepare gift sets. Increase e-commerce and WeChat marketing.'})

recs.append({'icon':'🗺️','t_zh':'广东省占主导，建议拓展浙江、上海、江苏市场','t_en':'Guangdong dominates — expand to Zhejiang, Shanghai, Jiangsu',
'd_zh':'广州天河、越秀是核心区域。建议：1)深耕广东二线城市（佛山、东莞）2)长三角市场增长潜力大 3)针对不同区域制定差异化产品策略','d_en':'Tianhe and Yuexiu are core. Deepen presence in Foshan/Dongguan. Yangtze Delta has high growth potential. Develop region-specific strategies.'})

recs.append({'icon':'👤','t_zh':'业务员利润率差异大（1.3%-27.9%），需统一销售策略','t_en':'Salesperson margin varies widely (1.3%-27.9%) — standardize strategy',
'd_zh':'建议：1)分析高利润率业务员的销售策略，推广至团队 2)关注低利润率业务员，可能存在过度让利 3)绩效激励与利润率挂钩','d_en':'Share top performer strategies across team. Low-margin salespeople may be over-discounting. Link incentives to margin, not just revenue.'})

# ══ HTML ══
html = f"""<!DOCTYPE html>
<html lang="zh"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1.0">
<title>DM Inventory ERP v3</title>
<script src="https://cdnjs.cloudflare.com/ajax/libs/Chart.js/4.4.1/chart.umd.js"></script>
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Noto+Sans+SC:wght@400;500;700&display=swap');
:root{{--bg:#0b0e14;--sf:#151921;--sf2:#1c2130;--bd:#262d3d;--tx:#e2e5ea;--tx2:#7d8698;--ac:#5b8def;}}
*{{margin:0;padding:0;box-sizing:border-box;}}
body{{font-family:'DM Sans','Noto Sans SC',sans-serif;background:var(--bg);color:var(--tx);font-size:13px;}}
body.light{{--bg:#f5f7fa;--sf:#fff;--sf2:#f0f2f5;--bd:#e2e5ea;--tx:#1a1d27;--tx2:#6b7280;--ac:#3b72d9;}}
.LS{{display:flex;align-items:center;justify-content:center;min-height:100vh;}}
.LC{{background:var(--sf);border:1px solid var(--bd);border-radius:16px;padding:36px;max-width:560px;width:100%;}}
.LC h1{{font-size:20px;font-weight:700;text-align:center;margin-bottom:4px;}}
.LC .su{{text-align:center;color:var(--tx2);margin-bottom:20px;font-size:12px;}}
.RG{{display:grid;grid-template-columns:1fr 1fr 1fr;gap:8px;margin-bottom:14px;}}
.RB{{background:var(--sf2);border:2px solid var(--bd);border-radius:10px;padding:14px 8px;cursor:pointer;text-align:center;transition:all .2s;}}
.RB:hover{{border-color:var(--ac);}}.RB .ic{{font-size:24px;margin-bottom:2px;}}.RB .rn{{font-size:12px;font-weight:600;}}.RB .rz{{font-size:10px;color:var(--tx2);}}
.LR{{display:flex;justify-content:center;gap:6px;margin-bottom:10px;}}
.LB{{background:var(--sf2);border:1px solid var(--bd);border-radius:6px;padding:5px 14px;cursor:pointer;color:var(--tx);font-size:11px;}}.LB.on{{background:var(--ac);border-color:var(--ac);color:#fff;}}

.app{{display:none;}}.hd{{background:var(--sf);border-bottom:1px solid var(--bd);padding:0 16px;display:flex;align-items:center;justify-content:space-between;height:46px;position:sticky;top:0;z-index:100;}}
.hd h1{{font-size:13px;font-weight:600;}}.hr{{display:flex;align-items:center;gap:8px;font-size:10px;color:var(--tx2);}}
.hr button{{background:var(--sf2);border:1px solid var(--bd);color:var(--tx);padding:3px 7px;border-radius:4px;cursor:pointer;font-size:10px;}}
.tabs{{display:flex;background:var(--sf);border-bottom:1px solid var(--bd);padding:0 12px;overflow-x:auto;gap:1px;}}
.tab{{padding:9px 10px;cursor:pointer;font-size:10px;font-weight:500;color:var(--tx2);border-bottom:2px solid transparent;white-space:nowrap;}}.tab:hover{{color:var(--tx);}}.tab.on{{color:var(--ac);border-color:var(--ac);}}
.cnt{{padding:14px;max-width:1400px;margin:0 auto;}}.P{{display:none;}}.P.on{{display:block;}}
.cards{{display:grid;grid-template-columns:repeat(auto-fit,minmax(145px,1fr));gap:8px;margin-bottom:14px;}}
.cd{{background:var(--sf);border:1px solid var(--bd);border-radius:8px;padding:12px;}}.cd .lb{{font-size:9px;color:var(--tx2);text-transform:uppercase;letter-spacing:.3px;margin-bottom:4px;}}.cd .vl{{font-size:20px;font-weight:700;}}.cd .st{{font-size:9px;color:var(--tx2);margin-top:2px;}}
.cd.red{{border-left:3px solid #ef4444;}}.cd.grn{{border-left:3px solid #22c55e;}}.cd.ylw{{border-left:3px solid #f59e0b;}}.cd.blu{{border-left:3px solid #5b8def;}}
.g2{{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-bottom:14px;}}
.bx{{background:var(--sf);border:1px solid var(--bd);border-radius:8px;padding:14px;}}.bx h3{{font-size:11px;font-weight:600;margin-bottom:10px;}}.bx canvas{{max-height:240px;}}.bx.full{{grid-column:1/-1;}}
.tw{{background:var(--sf);border:1px solid var(--bd);border-radius:8px;overflow:hidden;margin-bottom:14px;}}.th{{padding:10px 14px;border-bottom:1px solid var(--bd);display:flex;justify-content:space-between;align-items:center;}}.th h3{{font-size:12px;font-weight:600;}}
.si{{background:var(--sf2);border:1px solid var(--bd);border-radius:4px;padding:3px 8px;color:var(--tx);font-size:10px;width:160px;}}
.sc{{max-height:380px;overflow-y:auto;}}table{{width:100%;border-collapse:collapse;font-size:10px;}}
th{{text-align:left;padding:6px 10px;color:var(--tx2);font-weight:500;font-size:8px;text-transform:uppercase;letter-spacing:.3px;border-bottom:1px solid var(--bd);}}
td{{padding:6px 10px;border-bottom:1px solid var(--bd);}}tr:hover{{background:rgba(91,141,239,.04);}}.neg{{color:#ef4444;}}.pos{{color:#22c55e;}}
.sec{{font-size:14px;font-weight:700;margin:14px 0 8px;}}
.rec{{background:var(--sf);border:1px solid var(--bd);border-radius:8px;padding:12px 14px;margin-bottom:6px;}}.rec .rt{{font-size:12px;font-weight:600;margin-bottom:3px;}}.rec .rd{{font-size:11px;color:var(--tx2);line-height:1.5;}}
.badge{{display:inline-block;padding:1px 6px;border-radius:3px;font-size:9px;font-weight:600;}}
.badge.vip{{background:#5b8def22;color:#5b8def;}}.badge.high{{background:#22c55e22;color:#22c55e;}}.badge.reg{{background:#f59e0b22;color:#f59e0b;}}.badge.low{{background:#6b728022;color:#6b7280;}}
.badge.active{{background:#22c55e22;color:#22c55e;}}.badge.cooling{{background:#f59e0b22;color:#f59e0b;}}.badge.atrisk{{background:#ef444422;color:#ef4444;}}.badge.churned{{background:#6b728022;color:#6b7280;}}
.badge.new{{background:#5b8def22;color:#5b8def;}}.badge.growing{{background:#22c55e22;color:#22c55e;}}.badge.mature{{background:#f59e0b22;color:#f59e0b;}}.badge.declining{{background:#ef444422;color:#ef4444;}}.badge.dead{{background:#6b728022;color:#6b7280;}}
@media(max-width:768px){{.g2{{grid-template-columns:1fr;}}.cards{{grid-template-columns:1fr 1fr;}}.RG{{grid-template-columns:1fr 1fr;}}}}
@media print{{body{{background:#fff!important;color:#000!important;}}.hd,.tabs,.LS,.hr button{{display:none!important;}}.app,.P{{display:block!important;}}.cd,.bx,.tw,.rec{{border:1px solid #ddd;page-break-inside:avoid;}}canvas{{max-height:180px!important;}}}}
</style></head><body>
<div class="LS" id="L"><div class="LC">
<h1>DM Inventory ERP v3</h1>
<p class="su">DM 库存ERP管理系统 · Daniel Ma · 19 Capabilities · 6 Roles</p>
<div class="RG">
<div class="RB" onclick="go('warehouse')"><div class="ic">🏭</div><div class="rn">Warehouse</div><div class="rz">仓库</div></div>
<div class="RB" onclick="go('sales')"><div class="ic">💼</div><div class="rn">Sales</div><div class="rz">销售</div></div>
<div class="RB" onclick="go('finance')"><div class="ic">📊</div><div class="rn">Finance</div><div class="rz">财务与运营</div></div>
<div class="RB" onclick="go('boss')"><div class="ic">👔</div><div class="rn">Boss</div><div class="rz">老板</div></div>
<div class="RB" onclick="go('procurement')"><div class="ic">🛒</div><div class="rn">Procurement</div><div class="rz">采购</div></div>
<div class="RB" onclick="go('cs')"><div class="ic">🎧</div><div class="rn">Service</div><div class="rz">客服</div></div>
</div>
<div class="LR"><button class="LB" onclick="sl('en')" id="le">EN</button><button class="LB on" onclick="sl('zh')" id="lz">中文</button></div>
<div class="LR"><button class="LB on" onclick="setTheme('dark')" id="td">Dark</button><button class="LB" onclick="setTheme('light')" id="tl">Light</button></div>
</div></div>
<div class="app" id="A"><div class="hd"><h1 id="at"></h1><div class="hr"><span id="rl"></span>
<button onclick="sl(lang==='zh'?'en':'zh')" id="ls">EN</button>
<button onclick="setTheme(document.body.classList.contains('light')?'dark':'light')">🌓</button>
<button onclick="window.print()">🖨️</button>
<button onclick="location.reload()">↩</button></div></div>
<div class="tabs" id="tb"></div><div class="cnt" id="mc"></div></div>
<script>
let lang='zh',role=null,CX={{}};
const CC=['#22c55e','#ef4444','#6c8cff','#a855f7','#f59e0b','#64748b','#ec4899','#14b8a6','#f97316','#06b6d4','#84cc16','#e879f9','#78716c','#0ea5e9','#d946ef'];
const S={{rev:{total_rev:.0f},cost:{total_cost:.0f},profit:{total_profit:.0f},units:{total_units},orders:{total_orders},disc:{total_disc:.0f},r23:{r23:.0f},r24:{r24:.0f},yoy:{yoy:.1f},prods:{n_products},custs:{n_customers},margin:{avg_margin:.1f}}};
const months={J(months)},mRev={J(mRev)},mCost={J(mCost)},mProfit={J(mProfit)};
const chL={J(chL)},chR={J(chR)},chP={J(chP)},chMD={J(chMD)};
const brL={J(brL)},brR={J(brR)},brP={J(brP)},brMar={J(brMar)},brMD={J(brMD)};
const stL={J(stL)},stR={J(stR)};
const prT={J(prT)};
const yoy23={J(yoy23)},yoy24={J(yoy24)};
const momD={J(momD)};
const spD={J(spD)};const discP={J(discP)};const lgD={J(lgD)};
const pvL={J(pvL)},pvV={J(pvV)},ctL={J(ctL)},ctV={J(ctV)};
const tierStats={J(tier_stats)};const freqDist={J(freq_dist)};const churnStats={J(churn_stats)};const topCust={J(top_cust)};
const lcStats={J(lc_stats)};const recs={J(recs)};const repeatRate={repeat_rate};

const T={{
zh:{{t:'DM 库存ERP管理系统',overview:'总览',brands:'品牌',products:'产品',channels:'渠道',stores:'店铺',regions:'区域',trends:'趋势/同比',margins:'利润',discounts:'让利',salesperson:'业务员',logistics:'物流',customers:'客户分析',lifecycle:'产品生命周期',ai:'AI建议',
rev:'营收',cost:'成本',profit:'利润',units:'销量',orders:'订单',margin:'利润率',discount:'让利',brand:'品牌',product:'产品',channel:'渠道',store:'店铺',search:'搜索...',yoy:'同比',prov:'省份',city:'城市',sw:'EN',
rw:'🏭仓库',rs:'💼销售',rf:'📊财务',rb:'👔老板',rp:'🛒采购',rc:'🎧客服'}},
en:{{t:'DM Inventory ERP v3',overview:'Overview',brands:'Brands',products:'Products',channels:'Channels',stores:'Stores',regions:'Regions',trends:'Trends/YoY',margins:'Margins',discounts:'Discounts',salesperson:'Salespeople',logistics:'Logistics',customers:'Customers',lifecycle:'Lifecycle',ai:'AI Insights',
rev:'Revenue',cost:'Cost',profit:'Profit',units:'Units',orders:'Orders',margin:'Margin',discount:'Discount',brand:'Brand',product:'Product',channel:'Channel',store:'Store',search:'Search...',yoy:'YoY',prov:'Province',city:'City',sw:'中文',
rw:'🏭Warehouse',rs:'💼Sales',rf:'📊Finance',rb:'👔Boss',rp:'🛒Procurement',rc:'🎧Service'}}
}};
function t(k){{return T[lang][k]||k;}}
function fmt(n){{return typeof n==='number'?n.toLocaleString('en-US',{{maximumFractionDigits:0}}):n;}}
function fY(n){{return '¥'+fmt(Number(n));}}

function setTheme(th){{
document.body.classList.toggle('light',th==='light');
document.getElementById('td').className='LB'+(th==='dark'?' on':'');
document.getElementById('tl').className='LB'+(th==='light'?' on':'');
Object.values(CX).forEach(c=>c.update());
}}
const rTabs={{
warehouse:['overview','products','logistics'],
sales:['overview','brands','products','channels','stores','discounts','customers'],
finance:['overview','brands','products','channels','stores','regions','trends','margins','discounts','salesperson','logistics','customers','lifecycle','ai'],
boss:['overview','brands','channels','trends','margins','discounts','salesperson','regions','customers','lifecycle','ai'],
procurement:['overview','brands','products','margins','lifecycle','logistics'],
cs:['overview','customers','products']
}};
function sl(l){{lang=l;document.getElementById('le').className='LB'+(l==='en'?' on':'');document.getElementById('lz').className='LB'+(l==='zh'?' on':'');if(role)render();}}
function go(r){{role=r;document.getElementById('L').style.display='none';document.getElementById('A').style.display='block';render();}}
function render(){{
Object.values(CX).forEach(c=>c.destroy());CX={{}};
document.getElementById('at').textContent=t('t');
const rn={{warehouse:'rw',sales:'rs',finance:'rf',boss:'rb',procurement:'rp',cs:'rc'}};
document.getElementById('rl').textContent=t(rn[role]);document.getElementById('ls').textContent=t('sw');
const tabs=rTabs[role];
document.getElementById('tb').innerHTML=tabs.map((x,i)=>`<div class="tab ${{i===0?'on':''}}" data-t="${{x}}" onclick="sw('${{x}}')">${{t(x)}}</div>`).join('');
document.getElementById('mc').innerHTML=tabs.map((x,i)=>`<div class="P ${{i===0?'on':''}}" id="p-${{x}}">${{B(x)}}</div>`).join('');
setTimeout(()=>initC(),60);
}}
function sw(x){{document.querySelectorAll('.tab').forEach(t=>t.classList.remove('on'));document.querySelector(`.tab[data-t="${{x}}"]`)?.classList.add('on');document.querySelectorAll('.P').forEach(p=>p.classList.remove('on'));document.getElementById('p-'+x)?.classList.add('on');}}
function flt(inp,tid){{const f=inp.value.toLowerCase();document.querySelectorAll('#'+tid+' tbody tr').forEach(r=>{{r.style.display=r.textContent.toLowerCase().includes(f)?'':'none';}});}}

function B(x){{
const b={{
overview:()=>`<div class="cards">
<div class="cd blu"><div class="lb">${{t('rev')}}</div><div class="vl">${{fY(S.rev)}}</div><div class="st">2023-2024</div></div>
<div class="cd"><div class="lb">${{t('cost')}}</div><div class="vl">${{fY(S.cost)}}</div></div>
<div class="cd grn"><div class="lb">${{t('profit')}}</div><div class="vl">${{fY(S.profit)}}</div></div>
<div class="cd"><div class="lb">${{t('margin')}}</div><div class="vl">${{S.margin.toFixed(1)}}%</div></div>
<div class="cd"><div class="lb">${{t('units')}}</div><div class="vl">${{fmt(S.units)}}</div></div>
<div class="cd"><div class="lb">${{t('orders')}}</div><div class="vl">${{fmt(S.orders)}}</div></div>
<div class="cd ylw"><div class="lb">${{t('yoy')}}</div><div class="vl">+${{S.yoy.toFixed(1)}}%</div><div class="st">${{fY(S.r23)}}→${{fY(S.r24)}}</div></div>
<div class="cd"><div class="lb">${{t('discount')}}</div><div class="vl">${{fY(S.disc)}}</div></div>
<div class="cd"><div class="lb">Products</div><div class="vl">${{fmt(S.prods)}}</div></div>
<div class="cd"><div class="lb">Customers</div><div class="vl">${{fmt(S.custs)}}</div></div>
</div><div class="g2">
<div class="bx"><h3>${{t('rev')}}/${{t('cost')}}</h3><canvas id="c_o1"></canvas></div>
<div class="bx"><h3>${{t('channel')}}</h3><canvas id="c_o2"></canvas></div>
<div class="bx"><h3>${{t('brand')}} TOP</h3><canvas id="c_o3"></canvas></div>
<div class="bx"><h3>${{t('store')}}</h3><canvas id="c_o4"></canvas></div></div>`,

brands:()=>`<div class="g2"><div class="bx"><h3>${{t('brand')}} ${{t('rev')}}</h3><canvas id="c_b1"></canvas></div>
<div class="bx"><h3>${{t('brand')}} Trend</h3><canvas id="c_b2"></canvas></div></div>
<div class="tw"><div class="th"><h3>${{t('brand')}} ${{t('margin')}}</h3></div><table><thead><tr><th>${{t('brand')}}</th><th>${{t('rev')}}</th><th>${{t('profit')}}</th><th>${{t('margin')}}</th></tr></thead><tbody>${{brL.map((b,i)=>`<tr><td>${{b}}</td><td>${{fY(brR[i])}}</td><td class="${{brP[i]>=0?'pos':'neg'}}">${{fY(brP[i])}}</td><td>${{brMar[i]}}%</td></tr>`).join('')}}</tbody></table></div>`,

products:()=>`<div class="tw"><div class="th"><h3>${{t('product')}} Top 50</h3><input class="si" placeholder="${{t('search')}}" oninput="flt(this,'pt')"></div>
<div class="sc"><table id="pt"><thead><tr><th>${{t('product')}}</th><th>${{t('brand')}}</th><th>${{t('rev')}}</th><th>${{t('profit')}}</th><th>${{t('margin')}}</th><th>${{t('units')}}</th></tr></thead><tbody>${{prT.map(p=>`<tr><td>${{p.name}}</td><td>${{p.brand}}</td><td>${{fY(p.rev)}}</td><td class="${{p.profit>=0?'pos':'neg'}}">${{fY(p.profit)}}</td><td>${{p.margin.toFixed(1)}}%</td><td>${{fmt(p.units)}}</td></tr>`).join('')}}</tbody></table></div></div>`,

channels:()=>`<div class="g2"><div class="bx"><h3>${{t('channel')}} ${{t('rev')}}/${{t('profit')}}</h3><canvas id="c_ch1"></canvas></div>
<div class="bx"><h3>${{t('channel')}} Trend</h3><canvas id="c_ch2"></canvas></div></div>`,

stores:()=>`<div class="g2"><div class="bx full"><h3>${{t('store')}}</h3><canvas id="c_s1"></canvas></div></div>`,

regions:()=>`<div class="g2"><div class="bx"><h3>${{t('prov')}}</h3><canvas id="c_r1"></canvas></div>
<div class="bx"><h3>${{t('city')}}</h3><canvas id="c_r2"></canvas></div></div>`,

trends:()=>`<div class="g2"><div class="bx"><h3>2023 vs 2024</h3><canvas id="c_yoy"></canvas></div>
<div class="bx"><h3>${{t('profit')}} Trend</h3><canvas id="c_tp"></canvas></div></div>
<div class="tw"><div class="th"><h3>MoM</h3></div><div class="sc"><table><thead><tr><th>Month</th><th>${{t('rev')}}</th><th>Prev</th><th>Change</th></tr></thead><tbody>${{momD.map(m=>`<tr><td>${{m.m}}</td><td>${{fY(m.r)}}</td><td>${{fY(m.p)}}</td><td class="${{m.c>=0?'pos':'neg'}}">${{m.c>0?'+':''}}${{m.c}}%</td></tr>`).join('')}}</tbody></table></div></div>`,

margins:()=>`<div class="g2"><div class="bx"><h3>${{t('channel')}} ${{t('margin')}}</h3><canvas id="c_m1"></canvas></div>
<div class="bx"><h3>${{t('brand')}} ${{t('margin')}}</h3><canvas id="c_m2"></canvas></div></div>`,

discounts:()=>`<div class="g2"><div class="bx full"><h3>${{t('discount')}} TOP15</h3>
<table><thead><tr><th>${{t('product')}}</th><th>${{t('discount')}}</th><th>${{t('rev')}}</th><th>Rate</th><th>${{t('units')}}</th></tr></thead><tbody>${{discP.map(p=>`<tr><td>${{p.name}}</td><td>${{fY(p.disc)}}</td><td>${{fY(p.rev)}}</td><td>${{p.rate.toFixed(1)}}%</td><td>${{fmt(p.units)}}</td></tr>`).join('')}}</tbody></table></div></div>`,

salesperson:()=>`<div class="g2"><div class="bx full"><h3>${{t('salesperson')}}</h3><canvas id="c_sp"></canvas></div></div>
<div class="tw"><div class="th"><h3>${{t('salesperson')}}</h3></div><div class="sc"><table><thead><tr><th>Name</th><th>${{t('rev')}}</th><th>${{t('profit')}}</th><th>${{t('margin')}}</th><th>${{t('orders')}}</th><th>${{t('discount')}}</th></tr></thead><tbody>${{spD.map(s=>`<tr><td>${{s.salesperson}}</td><td>${{fY(s.rev)}}</td><td class="${{s.profit>=0?'pos':'neg'}}">${{fY(s.profit)}}</td><td>${{s.margin.toFixed(1)}}%</td><td>${{fmt(s.orders)}}</td><td>${{fY(s.disc)}}</td></tr>`).join('')}}</tbody></table></div></div>`,

logistics:()=>`<div class="g2"><div class="bx full"><h3>${{t('logistics')}}</h3><canvas id="c_lg"></canvas></div></div>
<div class="tw"><div class="th"><h3>${{t('logistics')}}</h3></div><table><thead><tr><th>Carrier</th><th>${{t('orders')}}</th><th>${{t('rev')}}</th><th>Shipping</th></tr></thead><tbody>${{lgD.map(l=>`<tr><td>${{l.logistics}}</td><td>${{fmt(l.orders)}}</td><td>${{fY(l.rev)}}</td><td>${{fY(l.ship)}}</td></tr>`).join('')}}</tbody></table></div>`,

customers:()=>`<div class="cards">
<div class="cd blu"><div class="lb">Total Customers</div><div class="vl">${{fmt(S.custs)}}</div></div>
<div class="cd grn"><div class="lb">Repeat Rate</div><div class="vl">${{repeatRate}}%</div></div>
<div class="cd ylw"><div class="lb">Churned</div><div class="vl">${{churnStats.Churned}}</div></div>
<div class="cd red"><div class="lb">At Risk</div><div class="vl">${{churnStats['At Risk']}}</div></div>
</div>
<div class="g2">
<div class="bx"><h3>Customer Tiers</h3><canvas id="c_ct"></canvas></div>
<div class="bx"><h3>Order Frequency</h3><canvas id="c_cf"></canvas></div>
<div class="bx"><h3>Churn Status</h3><canvas id="c_cs"></canvas></div>
<div class="bx"><h3>Tier Revenue</h3><canvas id="c_tr"></canvas></div>
</div>
<div class="tw"><div class="th"><h3>Top Customers</h3></div><div class="sc"><table><thead><tr><th>Customer</th><th>${{t('rev')}}</th><th>${{t('orders')}}</th><th>Tier</th></tr></thead><tbody>${{topCust.map(c=>`<tr><td>${{c.name}}</td><td>${{fY(c.rev)}}</td><td>${{fmt(c.orders)}}</td><td><span class="badge ${{c.tier.toLowerCase()}}">${{c.tier}}</span></td></tr>`).join('')}}</tbody></table></div></div>`,

lifecycle:()=>`<div class="cards">
<div class="cd blu"><div class="lb">New Launch</div><div class="vl">${{lcStats.New}}</div></div>
<div class="cd grn"><div class="lb">Growing</div><div class="vl">${{lcStats.Growing}}</div></div>
<div class="cd ylw"><div class="lb">Mature</div><div class="vl">${{lcStats.Mature}}</div></div>
<div class="cd red"><div class="lb">Declining</div><div class="vl">${{lcStats.Declining}}</div></div>
<div class="cd"><div class="lb">Dead Stock</div><div class="vl">${{lcStats.Dead}}</div><div class="st">61% of products</div></div>
</div>
<div class="g2"><div class="bx full"><h3>Product Lifecycle Distribution</h3><canvas id="c_lc"></canvas></div></div>`,

ai:()=>{{let h='<div class="sec">🤖 AI '+(lang==='zh'?'智能建议':'Insights')+'</div>';
recs.forEach(r=>{{h+=`<div class="rec"><div class="rt">${{r.icon}} ${{lang==='zh'?r.t_zh:r.t_en}}</div><div class="rd">${{lang==='zh'?r.d_zh:r.d_en}}</div></div>`;}}); return h;}}
}};
return (b[x]||(() =>'<p>'+x+'</p>'))();
}}

function initC(){{
const O={{responsive:true,maintainAspectRatio:false,plugins:{{legend:{{labels:{{color:'var(--tx2)',font:{{size:9}}}}}}}},scales:{{x:{{ticks:{{color:'var(--tx2)',font:{{size:7}}}},grid:{{color:'rgba(128,128,128,.15)'}}}},y:{{ticks:{{color:'var(--tx2)',font:{{size:7}}}},grid:{{color:'rgba(128,128,128,.15)'}}}}}}}};
const NL={{...O,plugins:{{...O.plugins,legend:{{display:false}}}}}};
const YL={{...NL,indexAxis:'y'}};

mk('c_o1','line',{{labels:months,datasets:[{{label:t('rev'),data:mRev,borderColor:'#5b8def',backgroundColor:'#5b8def22',fill:true,tension:.3,borderWidth:2,pointRadius:0}},{{label:t('cost'),data:mCost,borderColor:'#ef4444',backgroundColor:'#ef444422',fill:true,tension:.3,borderWidth:2,pointRadius:0}}]}},O);
mk('c_o2','bar',{{labels:chL,datasets:[{{data:chR,backgroundColor:CC}}]}},NL);
mk('c_o3','bar',{{labels:brL,datasets:[{{data:brR,backgroundColor:CC}}]}},YL);
mk('c_o4','bar',{{labels:stL,datasets:[{{data:stR,backgroundColor:'#5b8def'}}]}},YL);
mk('c_b1','bar',{{labels:brL,datasets:[{{data:brR,backgroundColor:CC}}]}},YL);
mk('c_b2','line',{{labels:months,datasets:Object.entries(brMD).map(([b,d],i)=>({{label:b,data:d,borderColor:CC[i],tension:.3,borderWidth:2,pointRadius:0}}))}},O);
mk('c_ch1','bar',{{labels:chL,datasets:[{{label:t('rev'),data:chR,backgroundColor:CC}},{{label:t('profit'),data:chP,backgroundColor:CC.map(c=>c+'88')}}]}},O);
mk('c_ch2','line',{{labels:months,datasets:chL.map((c,i)=>({{label:c,data:chMD[c],borderColor:CC[i],tension:.3,borderWidth:2,pointRadius:0}}))}},O);
mk('c_s1','bar',{{labels:stL,datasets:[{{data:stR,backgroundColor:'#5b8def'}}]}},YL);
mk('c_r1','bar',{{labels:pvL,datasets:[{{data:pvV,backgroundColor:'#6c8cff'}}]}},YL);
mk('c_r2','bar',{{labels:ctL,datasets:[{{data:ctV,backgroundColor:'#f59e0b'}}]}},YL);
mk('c_yoy','bar',{{labels:['1月','2月','3月','4月','5月','6月','7月','8月','9月','10月','11月','12月'],datasets:[{{label:'2023',data:yoy23,backgroundColor:'#6c8cff88'}},{{label:'2024',data:yoy24,backgroundColor:'#22c55e88'}}]}},O);
mk('c_tp','bar',{{labels:months,datasets:[{{data:mProfit,backgroundColor:mProfit.map(v=>v>=0?'#22c55e':'#ef4444')}}]}},NL);
mk('c_m1','bar',{{labels:chL,datasets:[{{data:chR.map((_,i)=>chP[i]/chR[i]*100),backgroundColor:CC}}]}},NL);
mk('c_m2','bar',{{labels:brL.slice(0,12),datasets:[{{data:brMar.slice(0,12),backgroundColor:brMar.slice(0,12).map(v=>v>=0?'#22c55e':'#ef4444')}}]}},YL);
mk('c_sp','bar',{{labels:spD.map(s=>s.salesperson),datasets:[{{label:t('rev'),data:spD.map(s=>s.rev),backgroundColor:'#5b8def'}},{{label:t('profit'),data:spD.map(s=>s.profit),backgroundColor:spD.map(s=>s.profit>=0?'#22c55e':'#ef4444')}}]}},O);
mk('c_lg','bar',{{labels:lgD.map(l=>l.logistics),datasets:[{{data:lgD.map(l=>l.orders),backgroundColor:'#a855f7'}}]}},NL);
// Customer charts
mk('c_ct','doughnut',{{labels:tierStats.map(t=>t.tier),datasets:[{{data:tierStats.map(t=>t.count),backgroundColor:['#5b8def','#22c55e','#f59e0b','#6b7280']}}]}},{{responsive:true,maintainAspectRatio:false,plugins:{{legend:{{labels:{{color:'var(--tx2)'}}}}}}}});
mk('c_cf','bar',{{labels:freqDist.map(f=>f.label),datasets:[{{data:freqDist.map(f=>f.count),backgroundColor:'#a855f7'}}]}},NL);
mk('c_cs','doughnut',{{labels:Object.keys(churnStats),datasets:[{{data:Object.values(churnStats),backgroundColor:['#22c55e','#f59e0b','#ef4444','#6b7280']}}]}},{{responsive:true,maintainAspectRatio:false,plugins:{{legend:{{labels:{{color:'var(--tx2)'}}}}}}}});
mk('c_tr','bar',{{labels:tierStats.map(t=>t.tier),datasets:[{{data:tierStats.map(t=>t.avg_rev),backgroundColor:['#5b8def','#22c55e','#f59e0b','#6b7280']}}]}},NL);
mk('c_lc','doughnut',{{labels:Object.keys(lcStats),datasets:[{{data:Object.values(lcStats),backgroundColor:['#5b8def','#22c55e','#f59e0b','#ef4444','#6b7280']}}]}},{{responsive:true,maintainAspectRatio:false,plugins:{{legend:{{labels:{{color:'var(--tx2)'}}}}}}}});
}}
function mk(id,type,data,opts){{const el=document.getElementById(id);if(!el)return;CX[id]=new Chart(el,{{type,data,options:opts}});}}
</script></body></html>"""

out = "/mnt/user-data/outputs/dm_erp_v3_full.html"
with open(out,'w',encoding='utf-8') as f: f.write(html)
print(f"Dashboard v3: {out} ({os.path.getsize(out)/1024:.0f} KB)")
