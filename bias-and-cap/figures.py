"""Draw figures from the exported CSV data. Requires Pillow and a Traditional Chinese font."""
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import csv,os,functools
D=Path(__file__).resolve().parent
def rows(file):
    with (D/file).open(encoding='utf-8-sig') as f: return list(csv.DictReader(f))
ink='#102f3b'; teal='#007368'; red='#b5421d'; grey='#516974'; blue='#3064a0';grid='#cddcde'
@functools.lru_cache(None)
def font(sz,bold):
    return ImageFont.truetype(os.environ.get('CGM_FONT','C:/Windows/Fonts/msjh'+('bd' if bold else '')+'.ttc'),sz)
def txt(x,y,t,sz=29,col=ink,align='mm',bold=False):
    p.text((x,y),str(t),font=font(sz,bold),anchor=align,fill=col)
def create(h):
    global pic,p
    pic=Image.new('RGB',(1680,h),'white')
    p=ImageDraw.Draw(pic)
def save(i):
    pic.save(D/f'fig{i}.png')
def axes(left,right,top,bottom,x0,x1,y0,y1,ys,xs,xlab):
    X=lambda a:left+(a-x0)*(right-left)/(x1-x0)
    Y=lambda a:bottom-(a-y0)*(bottom-top)/(y1-y0)
    for y in ys:
        p.line((left,Y(y),right,Y(y)),grid,3)
        txt(left-15,Y(y),y,28,grey,'rm')
    for x in xs: txt(X(x),bottom+32,x,28,grey)
    txt((left+right)/2,bottom+81,xlab,29,grey)
    return X,Y
def marker(x,y,c,rad=9,square=False):
    fn=p.rectangle if square else p.ellipse
    fn((x-rad,y-rad,x+rad,y+rad),c,'white',2)
def line(X,Y,data,c,square=False):
    points=[(X(x),Y(y)) for x,y in data]
    p.line(points,fill=c,width=7,joint='curve')
    for x,y in points: marker(x,y,c,10,square)
def legend(x,y,c,t,sq=False):
    p.line((x,y,x+52,y),c,6)
    marker(x+26,y,c,9,sq)
    txt(x+64,y,t,28,ink,'lm')
def trace(kind):
    create(610)
    bias=kind==4
    start,end=(47,54) if bias else (36,44)
    span=[r for r in rows('bias_trace.csv' if bias else 'cap_trace.csv') if start<=int(r['minute'])<=end]
    txt(15,32,'A　'+('固定偏差如何觸發誤報' if bias else '調低上限後的估計值')+'（mg/dL）',34,ink,'lm',True)
    legend(85,97,grey,'參考血糖')
    legend(322,97,teal,'無偏差' if bias else '上限 12')
    legend(560,97,red,'低估 4' if bias else '上限 18',True)
    X,Y=axes(85,835,155,512,start,end,60,90,range(60,91,5),range(start,end+1),'時間（分鐘）')
    for x in range(85,835,28):p.line((x,Y(70),x+16,Y(70)),ink,4)
    keys=['reference','estimated','estimated_minus4'] if bias else ['reference','est12','est18']
    for j,key in enumerate(keys):line(X,Y,[(int(r['minute']),float(r[key])) for r in span],[grey,teal,red][j],j==2)
    if not bias:
        # Where curves coincide, the two marker styles indicate the same value.
        for r in span:
            if r['est18']==r['est12']:marker(X(int(r['minute'])),Y(float(r['est12'])),teal,5)
    if bias:
        txt(925,32,'B　固定偏差與誤報率（%）',34,ink,'lm',True)
        data=rows('bias_original.csv')
        bars=[sum(x['first_alarm_min']!='' and int(x['offset_mg_dl'])==-k for x in data)/2 for k in [0,2,4,6,8]]
        labels=['0','-2','-4','-6','-8']
        ytop=100
        desc='每組 200 次，補償上限 18 mg/dL'
        unit='固定偏差（mg/dL）'
    else:
        txt(925,32,'B　調低上限後的警報時間差（%）',34,ink,'lm',True)
        diffs=[int(a['delay_0_12'])-int(a['delay_0_18']) for a in rows('paired_original.csv')]
        bars=[sum(min(4,v)==k for v in diffs)/100 for k in range(5)]
        labels=['0','1','2','3','4 以上'];ytop=60
        desc='跌破門檻，無固定偏差，10,000 組'
        unit='比原設定晚發報的時間（分鐘）'
    txt(925,97,desc,29,grey,'lm')
    X,Y=axes(1004,1660,155,512,-0.5,4.5,0,ytop,range(0,ytop+1,20),[],unit)
    for j,n in enumerate(bars):
        col=red if (bias and j==2) else teal
        p.rectangle((X(j)-41,Y(n),X(j)+41,512),col)
        txt(X(j),Y(n)-25,f'{n:g}' if bias else f'{n:.2f}',28,col,'mm',True)
        txt(X(j),545,labels[j],29,grey)
    save(kind)
trace(4)
trace(5)
create(520)
data=rows('summary.csv')
for panel in range(2):
    x0=panel*845
    txt(x0+15,28,('A　接近後回升：誤報率（%）','B　跌破門檻：中位延遲（分鐘）')[panel].replace('：','的'),32,ink,'lm',True)
    legend(x0+100,89,teal,'無固定偏差')
    legend(x0+420,89,red,'低估 4 mg/dL',True)
    X,Y=axes(x0+80,x0+785,134,420,6,24,0,7 if panel else 70,range(0,8) if panel else range(0,71,10),range(6,25,3),'補償上限（mg/dL）')
    for bias,c in [(0,teal),(-4,red)]:
        ds=[(int(r['cap_mg_dl']),float(r['median_min' if panel else 'false_pct'])) for r in data if int(r['bias_mg_dl'])==bias]
        line(X,Y,ds,c,bias<0)
save(6)

