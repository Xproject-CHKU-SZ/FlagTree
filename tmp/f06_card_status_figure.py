from PIL import Image, ImageDraw, ImageFont
W,H=1200,660
INK='#17202A'; MUTED='#5D6D7E'
AVAIL='#1E8449'; MARK='#C0392B'; POLICY='#7F8C8D'; BUSY='#B7950B'; OFFLINE='#2E86C1'
FONT='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
BOLD='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
def f(sz,b=False):
    return ImageFont.truetype(BOLD if b else FONT, sz, index=2)
img=Image.new('RGB',(W,H),'white')
d=ImageDraw.Draw(img)
def tx(x,y,s,sz=18,c=INK,b=False,anchor='la'):
    d.text((x,y),s,font=f(sz,b),fill=c,anchor=anchor)
tx(40,32,'问题卡标记与剩余容量',34,INK,True)
tx(40,78,'按 17:22 回执与当前策略推算；未重新探测主机。红=本队列标记，灰=原有策略保留，黄=曾报占用，蓝=主机离线。',15,MUTED)
hosts=['81.70.153.29','43.179.154.78','43.138.5.189','152.136.33.169']
states={
 '81.70.153.29':  ['avail','mark','mark','avail','busy','mark','mark','mark'],
 '43.179.154.78': ['policy','policy','policy','avail','policy','busy','policy','policy'],
 '43.138.5.189':  ['avail','mark','policy','mark','mark','mark','policy','policy'],
 '152.136.33.169':['policy','policy','policy','policy','policy','policy','offline','policy'],
}
colors={'avail':AVAIL,'mark':MARK,'policy':POLICY,'busy':BUSY,'offline':OFFLINE}
labels={'avail':'可用','mark':'标记','policy':'保留','busy':'曾占用','offline':'主机离线'}
x0,y0=250,135; cw,ch,gap=108,64,10
for c in range(8):
    tx(x0+c*(cw+gap)+cw/2,y0-22,f'卡 {c}',16,MUTED,anchor='mm')
for r,host in enumerate(hosts):
    yy=y0+r*(ch+gap)
    tx(x0-18,yy+ch/2,host,17,INK,anchor='rm')
    for c in range(8):
        st=states[host][c]
        xx=x0+c*(cw+gap)
        d.rounded_rectangle([xx,yy,xx+cw,yy+ch],10,fill=colors[st])
        tx(xx+cw/2,yy+ch/2-8,str(c),22,'white',True,anchor='mm')
        tx(xx+cw/2,yy+ch/2+15,labels[st],13,'white',anchor='mm')
ly=y0+4*(ch+gap)+42
for i,(st,label) in enumerate([('avail','可用（扣除策略保留与本队列标记）'),('mark','本队列标记，不再派发'),('policy','原有策略保留'),('busy','曾报卡被占用'),('offline','主机当前不可达')]):
    yy=ly+i*30
    d.rounded_rectangle([40,yy+4,58,yy+22],4,fill=colors[st])
    tx(70,yy+13,label,15,INK,anchor='lm')
tx(40,H-26,'剩余：81 三张（0/3/4）、43.179 两张（3/5）、43.138 一张（0）；152 主机离线。',14,MUTED)
out='work/2026-12-11/f06-749-a100-score/card-status-20261211-2230.png'
img.save(out)
print(out)
