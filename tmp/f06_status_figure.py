from PIL import Image, ImageDraw, ImageFont
import json

W,H=1600,900
INK='#17202A'; MUTED='#5D6D7E'; GRID='#E6E9EB'
PASS='#1E8449'; FAIL='#C0392B'; EXEC='#D35400'; BLOCK='#B7950B'; PEND='#D5D8DC'
FONT='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
BOLD='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
def f(sz,b=False):
    return ImageFont.truetype(BOLD if b else FONT, sz, index=2)
img=Image.new('RGB',(W,H),'white')
d=ImageDraw.Draw(img)
def tx(x,y,s,sz=18,c=INK,b=False,anchor='la'):
    d.text((x,y),s,font=f(sz,b),fill=c,anchor=anchor)

tx(60,36,'P800 749 模型整模评测：结果快照',40,INK,True)
tx(60,92,'快照 2026-12-11 17:22 · 1493 个用例（749 模型；FP32 / FP16 / checkpoint）· 基线 A100 score_flag_gems_off · 门槛 5% 与 1%',18,MUTED)

# left panel
tx(60,150,'用例状态',24,INK,True)
tx(60,190,'99 / 1493',48,INK,True)
tx(300,214,'已解析（6.6%）',18,MUTED)
tx(470,196,'23 个已完成整模任务',18,MUTED)
tx(470,222,'22 通过 · 1 得分超差',18,MUTED)

x0,y0,w=60,285,680
tx(x0,y0-24,'全部用例',14,MUTED)
segs=[(22,PASS),(1,FAIL),(19,EXEC),(57,BLOCK),(1394,PEND)]
tot=sum(s[0] for s in segs); x=x0
for n,col in segs:
    ww=w*n/tot
    d.rectangle([x,y0,x+ww,y0+34],fill=col)
    x+=ww
d.rectangle([x0,y0,x0+w,y0+34],outline='#FFFFFF',width=1)
tx(x0+w,y0+44,'待测 1394',14,MUTED,anchor='ra')

tx(x0,360,'已解析 99（放大）',18,INK,True)
x0b,y0b,wb=60,395,680
segs2=[(22,PASS),(1,FAIL),(19,EXEC),(57,BLOCK)]
tot2=sum(s[0] for s in segs2); x=x0b
for n,col in segs2:
    ww=wb*n/tot2
    d.rectangle([x,y0b,x+ww,y0b+46],fill=col)
    x+=ww
# labels inside/outside
x=x0b
for n,col,label in [(22,PASS,'通过 22'),(1,FAIL,''),(19,EXEC,'执行失败 19'),(57,BLOCK,'阻塞 57')]:
    ww=wb*n/tot2
    if label and ww>70: tx(x+ww/2,y0b+23,label,15,'white',True,anchor='mm')
    x+=ww
# leader for 1
x1=x0b+wb*22/99; xf=x1+wb/99/2
d.line([xf,y0b+46,xf,y0b+70,xf+48,y0b+70],fill=FAIL,width=2)
tx(xf+54,y0b+70,'得分超差 1',14,FAIL,True,anchor='lm')

# legend
ly=500
items=[(PASS,'通过 22（FP32 16 / FP16 6）'),(FAIL,'得分超差 1（FP16）'),(EXEC,'执行失败 19（FP32 9 / FP16 10）'),(BLOCK,'阻塞 57（FP32 27 / FP16 30）'),(PEND,'待测 1394（含 checkpoint 10）')]
for i,(col,label) in enumerate(items):
    yy=ly+i*30
    d.rounded_rectangle([60,yy+3,76,yy+19],4,fill=col)
    tx(88,yy+11,label,16,INK,anchor='lm')

tx(60,670,'模型层面',18,MUTED,True)
tx(60,704,'全配置通过 2 / 749',22,INK,True)
tx(300,704,'至少一个用例通过 20 / 749',22,INK,True)
tx(60,740,'22 个计时通过用例：20 加速 / 2 退化，几何平均 1.75×',16,MUTED)

# right panel
tx(820,150,'已完成用例加速比（eager / F06）',24,INK,True)
tx(820,186,'按加速比排序；红点为得分超差用例',15,MUTED)
rows=json.load(open('work/2026-12-11/f06-749-a100-score/results.json'))['rows']
comp=[r for r in rows if r['state']=='completed']
comp.sort(key=lambda r:-r['speedup'])
def short(m):
    base=m.split('/')[-1]
    base={'paraphrase-multilingual-mpnet-base-v2':'paraphrase-mpnet-base-v2',
          'paraphrase-multilingual-MiniLM-L12-v2':'paraphrase-MiniLM-L12-v2',
          'multilingual-e5-large-instruct':'e5-large-instruct',
          'multilingual-e5-large':'e5-large',
          'multilingual-e5-small':'e5-small'}.get(base,base)
    if len(base)>28: base=base[:27]+'…'
    return base
x0r=1132; y0r=225; step=21.5; maxv=2.6; wscale=380/maxv
# 1.0 line
d.line([x0r+wscale,y0r-6,x0r+wscale,y0r+step*len(comp)-2],fill='#95A5A6',width=1)
tx(x0r+wscale,y0r-12,'1.0×',12,MUTED,anchor='mb')
for i,r in enumerate(comp):
    yy=y0r+i*step
    name=short(r['model'])+' · '+('fp16' if r['dtype']=='float16' else 'fp32')
    tx(1116,yy+8,name,11.5,INK,anchor='rm')
    val=r['speedup']
    col=PASS if (r['task']['passed_5pct'] and val>=1) else (BLOCK if (r['task']['passed_5pct'] and val<1) else FAIL)
    d.rectangle([x0r,yy,x0r+val*wscale,yy+13],fill=col)
    tx(x0r+val*wscale+5,yy+7,f'{val:.2f}×',11.5,MUTED,anchor='lm')
    if not r['task']['passed_5pct']:
        d.ellipse([x0r-14,yy+2,x0r-6,yy+10],fill=FAIL)

# footer
d.line([60,812,1540,812],fill=GRID,width=1)
tx(60,826,'数据：results.json / report.md（17:22 快照）。17:22 后无新结果：协调器锁空闲，三台可达主机无 f06-score749 进程，152.136.33.169 不可达。',13,MUTED)
tx(60,850,'约束：每主机最多 3 张空闲卡；仅 zhaoweiming docker 内改动；不干扰其他任务。',13,MUTED)
out='work/2026-12-11/f06-749-a100-score/status-20261211-2220.png'
img.save(out)
print(out)
