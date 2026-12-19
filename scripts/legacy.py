"""Match archived decisions to the current collected edition. Run after the final XeLaTeX pass."""
from pathlib import Path
import fitz, re, csv
root=Path(__file__).resolve().parents[1]
dest=root/'figure'
base=root/'build'
data=list(csv.DictReader(open(dest/'底稿插图迁移表.csv',encoding='utf-8-sig')))
data.append(dict(索引='msc',等级='补充',图题简写='三维格点与局部取值',候选节='8.2',目标文件='chp/08.tex',底稿链接='https://github.com/xuenhappy/hsf_hd/blob/6fee4834649091437c012bc736e3dac28cfca793/figure/msc2.tex'))
decisions=dict(line.split(' ',1) for line in """01 两图并列，标出采样、编码与重建
02 并入 01，内部表征按意象解释
05 标出缓存、接收端与两种收支边界
06 第八篇篇首，以探针时差引入传播
07 分开原始记录与后续两次重建
08 分列能量账与信息账
09 画出正交投影，改变参照点比较距离
10 区分四式的依赖与具体边界条件
11 第七篇篇首，引入观察窗与分界问题
12 第四篇篇首，区分空间接近与可用连接
13 以两组同均值状态比较相反的界面流向
14 对照复用同一计数与改变任务阈值
15 改为扫描计划，不预设实验相界
16 同一通道往返，比较不同方向的代价
18 交换路径标记，比较首次左转比例
19 用鸟类规则选择实验替代脑区图
20 画出目标调换及局部接触干预
21 对照阻断、假阻断及共同环境
22 对照共同授时与撤去授时后的闪光
24 并入 26，保留双核传输问题，省去芯片效果图
25 沿采样和执行时间标明实际延迟
26 以定向三角形、状态数组与读写量展示双核接口
27 以时序图标明上报、重置和本地接管的时差
msc 将未调用的底稿格点图改绘为底点、纤维与截面示意""".splitlines())
d=fitz.open(base/'hsf_hd.pdf')
toc=d.get_toc()
shift=next(k for l,t,k in toc if t.startswith('第一卷'))-1
parts=[k for l,t,k in toc if l==2 and '篇　' in t]
labels={}
for path in (base/'chp').glob('*.aux'):
 for i,num,pg in re.findall(r'\\newlabel\{fig:legacy-([^}]+)\}\{\{([^}]+)\}\{(\d+)\}',path.read_text()):
  assert i not in labels
  labels[i]=(num,int(pg))
assert len(labels)==19 and len(data)==28 and len(parts)==11
with open(dest/'底稿插图落实表.csv','w',encoding='utf-8-sig',newline='') as f:
 writer=csv.writer(f)
 writer.writerow('底稿索引 评估等级 原图主题 实际位置 新图号 正文页码 合订PDF页序 处理结果 新版源码 定位标签 底稿链接'.split())
 for r in data:
  x=r['索引']
  ix={'02':'01','24':'26'}.get(x,x)
  pos=num=pg=page=path=lab=''
  if ix in labels:
   num,pg=labels[ix]
   path=r['目标文件']
   pos=r['候选节']
   lab='fig:legacy-'+ix
   page=pg+shift
   assert re.search(r'(?:^|\n)图\s*'+re.escape(num)+r'\s',d[page-1].get_text()),(num,page)
   text=(root/path).read_text()
   start=text.index('\\label{'+lab+'}')
   assert text[:start].count('\\section{')==int(pos.split('.')[1]),(pos,path)
   assert '\\ref{'+lab+'}' in text
  elif x in ('06','11','12'):
   k={'06':8,'11':7,'12':4}[x]
   page=parts[k-1]
   assert d[page-1].get_images() and '篇首意象' in d[page-1].get_text()
   pos='第%d篇篇首'%k
   pg=page-shift
   path='frontmatter/plates.tex'
  else:assert r['等级']=='D'
  writer.writerow([x,r['等级'],r['图题简写'],pos,num,pg,page,decisions.get(x,'仅保留底稿索引，未收入新版'),path,lab,r['底稿链接']])
print('27 项底稿与 1 项补充，核对 19 幅编号图、3 页篇首意象。')
