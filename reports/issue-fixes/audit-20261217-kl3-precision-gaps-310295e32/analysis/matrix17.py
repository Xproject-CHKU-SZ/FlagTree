from queue17 import *
floats=['FP32','FP16','BF16']
fp8='FP8E4B15 FP8E4NV FP8E4B8 FP8E5 FP8E5B16'.split()
ints='INT8 INT16 INT32 INT64 UINT8'
extra=dict(M188=ints,U38='INT32',D05='INT32 INT64 BOOL UINT8',F24=ints+' BOOL',M09='INT8 INT16 INT32 INT64',M128='BOOL INT8 INT32 INT64',M175='BOOL UINT8',M197='INT64',M202=' '.join(fp8),U12='INT32',U16='INT32',U26c='INT32',loops='INT32 INT64 BOOL UINT8',M158='INT64')
short={
 'M124':'末维向量化检查已修，独立行距树和完整组合均待 P800',
 'D03':'缓存键和短块搬运分开。D05 组合待查设备保护区',
 'U26b':'旧候选遗漏无掩码 FP32，新树已编译，待设备验证',
 'F24':'空核由 M175 修复，F24 自身 15 项失败，组合只验证混合套件',
 'M202':'算术在解释器，FP64 默认直传失败，保留存储的对照通过',
 'M158':'仅 Issue。布局修复可解释独立复现，模型归属待核',
 'U09':'仅新增回归，官方相同 FP32 输入也通过',
 'U16':'接口需求，按接口类型及拒绝分支记录',
 'M188':'对象复制与 ABI 已核，整数只在 M190 组合回归',
 'M197':'独立短行回执保留，完整组合窗口已离线核对，设备待验',
 'F22':'常量广播 IR 与库加载冒烟分列',
 'M168':'重试逻辑属编译期，设备仅验证加载及读写',
 'M189':'构建依赖由冷编译核对，设备仅验证加载及读写',
 'M128':'原掩码套件已验，M158 的独立双归约尚无设备结果',
 'loops':'循环、降维和池化分别核对，池化宽输入含预热项',
 'M175':'空核独立 18/18，F24 组合 45/45。两者分列',
 'D05':'原短块与扫描套件已验，D03 新边界回归待验',
 'N01':'只定位到 FP32 向量指数指令，计时与数值分列',
 'U38':'嵌套 INT32 有回执，独立 INT32 描述符零填充待验',
 'M09':'长入口浮点写回有回执，整数写回待验',
 'U12':'目标解析已测，INT32 待验。模型分派不证明池化数值正确',
 'U20':'低精度仿射与无仿射的前值、写回和保护区待验',
 'U13':'三种描述符分列，Bias + GELU 只观察到 BF16',
 'U27a':'分阶段、列宽分列，输出为 FP32 累加',
 'U26c':'短复制和边界分列。NaN 填充只适用浮点',
 'U26h':'FP32 补测与两种低精度主套件的形状范围不同',
 'M174':'普通、raw 与重载分别核对。历史 716 设备故障不重放',
 'F21':'周期读取和位型复制分别核对，保留原测试边界',
 'M68':'行分派、输入类型与输出转换分别核对',
 'U08a':'低精度输入配合 FP32 分母计算，不能外推到低精度归约',
 'U26e':'普通、TLE、带行距和列归约按具体输入核对',
}
specific={
 'M31':'广播退化维度的单元素索引。需要单独关联布局和数值用例',
 'M141':'单元素索引扩维。布局编译不能替代写回',
 'M32':'布尔累加器跨循环切片，需独立还原无穷值检测和布尔输出',
 'M103':'Welford 常量宽度，独立数值与保护区未归因',
 'M119':'Welford 跨区域引用，需分支和边界对照',
 'M140':'多累加器与共享初始化，需均值、平方和、计数分别对照',
 'M135':'只关联 while_tensor_state 及 _bucket，INT64 输出另查',
 'M169':'只关联含 reshape 的池化，较大长度只预热，低精度待验',
 'M203':'只关联 FP64 到 BF16，默认设备存储直传仍失败',
}
why={
 'F17':'tl.math.exp2 直调仅接收 FP32 / FP64',
 'U07':'tl.exp 及 SiLU 内部 exp 拒绝直接低精度',
 'U19':'激活内的 exp 要求先扩为 FP32',
 'M139':'libdevice.erf 没有匹配的低精度重载',
 'U24':'libdevice.exp2 没有匹配的低精度重载',
 'U05':'libdevice.tanh 无 BF16 重载，FP16 直调可编译'
}
for k,t in why.items():short[k]=t+'。显式 FP32 运算另列，设备待验'
def role(g,i,t):
 if i=='M203'and t not in ('FP64','BF16'):return '不属该 Issue，写回固定为 FP64 → BF16'
 if g=='M202':return '解释器转换，设备仅存储'
 if t=='FP64':return '未确认原生 FP64 支持，默认存储可能转换'
 if g=='M188' and t in ints.split():return '跨树回归，非构建修复前置'
 if g in ('M188','F22','M168','M189'):return '非算术机制，区分构建或 IR 与加载冒烟'
 if g in ('U09','U16'):return '测试用例'if g=='U09'else '接口类型'
 if (g in ('D05','M175','loops')and t in ('BOOL','UINT8'))or (g in ('M197','M158','M128') and t=='INT64') or g=='F24' and t=='BOOL':return '辅助索引、标志或掩码，非独立算术'
 if g=='loops' and t=='INT64'and i=='M169':return '池化掩码'
 if g=='N01'and t!='FP32':return '不属于 FP32 指数向量指令'
 return '数据或转换路径'
def issue_filter(i,g,r):
 if i=='M203':
  return ('source=FP64 target=BF16'in r['原参数']or 'target0-float64'in r['用例'])
 if g!='loops'or i==g:return True
 if i=='M135':return 'while_tensor_state'in r['用例']
 if i=='M169':return r['用例'].startswith('test_masked_pool.py')
 return False
def score(rows):return str(sum(x['结果']=='passed'for x in rows))+'/'+str(len(rows)) if rows else '未定位'
def jtext(xs,sep='、'):return sep.join(dict.fromkeys(xs))or '无'
def idlist(b,key):return jtext([x[key] for x in b],' ')
def split_dtypes():
 x=tab('evidence/cases',Y);promoted=tab('evidence/promoted',Y);summary={r['组']:r for r in tab('evidence/precision-29',Y)}
 assert len(summary)==29 and Counter(r['编译']for r in x)==Counter({'成功':240,'基线同样拒绝':21})
 data=[]
 for seq,rr in enumerate(x):
  g=rr['组'];p=T/summary[g]['回执'];a=rd(p)
  assert a['base']==rev and a['tree']==pr[g]['自身源码树'] and digest(p.parent/'results.json')==a['result']
  b=next(t for t in rd(p.parent/'results.json')if str(t['id'])==rr['编号'])
  assert b['passed']==(rr['编译']=='成功') and (not b['passed']or b['binary']==rr['目标代码SHA256'])
  data.append(dict(编译ID='B%03d'%(seq+1),**rr,树=a['tree'],编译库=a['lib'],回执=str(p),回执摘要=digest(p),基线同拒回执=str(T/'contrast'/('official-'+g)/'base/receipt.json')if not b['passed']else '未据此断言基线'))
 assert len(promoted)==21 and {(r['组'],r['原编号'])for r in promoted}=={(r['组'],r['编号'])for r in data if r['编译']!='成功'}
 export(ev/'compile-261.csv',data)
 export(ev/'promoted-21.csv',[dict(**r,树=pr[r['组']]['自身源码树'],回执=str(T/'contrast/widen'/r['组']/'receipt.json'))for r in promoted])
 return data,promoted,summary
def host(g,i,t):
 if g=='M158':return '独立池化解释器 36/36，X128 降低后回放 18/18。无原模型同输入对照'if t in floats+['INT64']else '未验'
 if g=='M202':return 'M202.matrix 解释器算术按源、目标及舍入方式核对，见转换表'if i!='M203'or t in ('BF16','FP64')else '不适用'
 if t not in floats:return '未定位独立主机数值'
 if g=='M124':return '行距解释器各 4 组。完整组合窗口各 2 组，另核整行及末次舍入。见 proof.json、observed-host'
 if g=='U26b':return '旧候选每种精度 36 次汇编回放。新树掩码二进制相同，无掩码新增 2 次 LLVM 回放'
 if g=='D03':return 'D03guard 解释器 8，完整组合汇编回放 4 个宽度，无设备调度'
 if g=='U20':return '主机解释器 6/6，FP32 终值'if t=='FP32'else '额外解释器每种精度 2 组，含写回前值'
 if g=='loops'and i in ('loops','M169')and t in floats[1:]:return '低精度池化主机解释器每种 4 组'
 if g in ('F17','U07','U19') and t in floats[1:]:return '显式升精度主机解释器，见 interpreter-promoted/'+g
 return '未定位独立主机数值，主机编译断言另列'
def guardwb(g,t,rows,valid):
 if g=='M158':return '合成输入主机保护区，原模型待验','两个输出主机回放，非模型实卡'
 if g=='M202':return ('格式表有设备存储保护区对照','按写回路径单列，非原生算术') if rows else ('未单列','未单列')
 if g=='D03':return '旧树宽 32 多写 32，组合仅主机回放' if t in floats else '未验','四次调用＋两侧各 1024，组合待验'
 if g=='U26b' and t in floats:return '新树仅主机回放，输入及 ±128 哨兵','新树待实卡检查 −7 回填和无掩码 FP32 输出'
 if g=='M124'and t in floats:return '主机守卫通过，设备行距与整行待验','需实际前值、逐位写回和两侧保护'
 if not valid:return '无独立数值证明','无独立数值证明'
 guard='需归因到边界断言'
 if g in ('U26h','F21','M68','M197','U26e','U26c','M128','D05','U19','U09','U27a','loops','M09','U12'):
  guard='部分节点有哨兵、位型或边界检查，需逐形状核齐'
 if g=='U38':guard='越界填充值另查，两侧保护未完整确认'
 if g in ('M175','F24'):guard='空核的有效性不等同缓冲区保护，分别核查'
 if g in ('M188','F22','M168','M189'):guard='仅库读写保护，非算术路径'
 wb='对应运行用例有输出对照，写回范围未全证'
 if any(r['结果']=='failed'for r in valid):wb='含失败，写回未全证'
 if g in ('M188','F22','M168','M189'):wb='仅加载后读写'
 if g in ('U27a','U08a','U12','U26e','U26h','M175')and t in floats[1:]:wb='含 FP32 输出或累加，低精度终值需按实际签名判断'
 return guard,wb
def rows_for(doc,ledger,items,queue,comp,pm,sc):
 i=doc['编号'];g=doc['组']
 def refs(r):return r['组']==g and issue_filter(i,g,r)
 own=[r for r in items if refs(r)and r['同项首见']=='无']
 def select(row):
  if row['组']!=g:return False
  if g=='loops' and i!='loops':return i=='M169'
  return True
 q=[r for r in queue if select(r)]
 plan=pr.get(g,{})
 ah=plan.get('自身源码树','无修复 PR')
 extra_test=','.join(r['作业']+' '+r['实测']for r in runs if r['组']==g and r['阶段']=='交付补丁'and r['测试类型']!='实卡')or '无'
 issue='、'.join(x['编号']+x['官方编号']for x in docs if x['组']==g and x['类型'].endswith('Issue') and(i==g or i==x['编号']))
 prref='、'.join(x['编号']+x['官方编号']for x in docs if x['组']==g and x['类型'].endswith('PR'))or '无'
 if doc['类型'].endswith('PR'):issue='、'.join(x['编号']+x['官方编号']for x in docs if x['组']==g and x['类型'].endswith('Issue'))
 elif g=='M202' and i=='M202':issue='M202'
 result=[]
 for t in floats+extra.get(g,'').split()+['FP64']:
  mode=role(g,i,t)
  b=[r for r in own if t in r['精度'].split()]
  a=[r for r in b if r['角色']=='官方基线']
  u=[r for r in b if r['角色']=='交付补丁']
  controls=[r for r in b if r['角色']=='回归对照']
  real=[r for r in u if r['类别']in ('运行项','低精度编码扩为 FP32')]
  abi=[r for r in u if r['类别']=='加载冒烟']
  storage=[r for r in u if r['类别']=='解释器及设备存储']
  ck=[r for r in comp if r['组']==g and norm(r['精度'])==t and (g!='loops'or i==g or r['核']=={'M135':'_bucket','M169':'_pool'}.get(i))]
  promoted=[r for r in pm if r['组']==g and norm(r['精度'])==t]
  waiting=[r for r in q if t in r['精度'].split()or (g=='M158'and t=='INT64')]
  cw=sum(x['编译']=='成功'for x in ck)
  native=score(real)
  if g=='M202'and storage:native='存储 '+score(storage)
  elif abi:native='冒烟 '+score(abi)
  elif not real and u:native='机制 '+score(u)
  elif not u and controls:native='仅对照 '+score(controls)
  elif not u:native='无逐项证据'
  base='未确认，不推定为不支持'
  if a:base=('有对应入口，基线节点 'if any(x['结果']=='passed'for x in a)else'基线尝试全部失败，支持范围待判 ')+score(a)
  if ck and not a:base='候选可编译，官方同入口待确认'
  build=f'直接 {cw}/{len(ck)}' if ck else ('见已发射节点，无独立编译签名'if real and any(x['结果']=='passed'for x in real)else '未定位独立编译签名')
  state='历史部分证据' if u else '缺直接实卡证据'
  way='有该精度的部分运行或编译证据'if u or ck else '未确认该精度路径'
  gap=specific.get(i,short[g])
  if real and all(r['类别']=='低精度编码扩为 FP32'for r in real):native='扩 FP32 '+score(real)
  if promoted:
   assert not cw
   base='该直接签名不支持。'+why[g]+'。基线与交付树同拒'
   way='直接调用未覆盖，低精度输入转 FP32 为独立路径'
   build+=f'，转 FP32 {len(promoted)}/{len(promoted)}'
   state='直调不支持，升精度待验'
  if g=='N01'and t in floats[1:]:base='问题对应指令限定 FP32，其他算子支持未外推';state='非该指令类型'
  if g=='M202':
   base='解释器列举的九格式之一。FP64 直传需单独保留存储'
   way='解释器写回与舍入。默认、保留双精度和字节上传分列'
   build='解释器无原生算术编译，见格式表';state='存储条件或范围待核'
   if mode.startswith('不属'):base=mode;state='非该转换分支';way=mode;build='不适用'
  if g in ('M124','U26b','D03')and t in floats:
   k={'M124':'rowExact','U26b':'U26bfix','D03':'D03D05'}[g]
   def diag(z):return [x for x in sc if x['组']==g and x['树标签']==z and norm(x['精度'])==t]
   def cc(z):
    y=diag(z);return str(sum(x['编译']=='成功' for x in y))+'/'+str(len(y))
   base='官方诊断编译 '+cc('base')+'，基线运行 '+score(a)
   build=g+' '+cc(g)+'，'+k+' '+cc(k)
   if g=='U26b':
    build+='，U26both 掩码 6/6，无掩码 2/2'
    if t=='FP32':base+='，新增无掩码基线和旧候选各 0/2'
   if g=='M124':build+='，完整组合行距 8/8、窗口 2/2，新增行检查见本地回执'
   way={'M124':'向量打包要求末维可整除，行距寻址独立','D03':'回调复用由 D03 处理，短块跳过无效核由 D05 处理','U26b':'同型直接复制在写回前恢复布局，覆盖有无掩码'}[g]
   state='旧树失败，新树待验'if any(x['结果']=='failed'for x in u)else '新树待验'
  if g=='M158'and t in floats+['INT64']:
   way='仅独立候选，M128 掩码布局。模型未绑定'
   base='官方模型路径先受目标解析阻断，合成核另验'
   build='合成池化核每浮点类型 12/12，INT64 为共享掩码'
   native={'FP32':'U12 模型有偏差','FP16':'U12 模型未命中该候选','BF16':'无模型回执','INT64':'只作掩码'}.get(t)
   state='无修复 PR'
  if g=='F24'and t in floats:state='空核失败，对照已验';way='SDNN 行修复与非 SDNN 空核分离，M175 只用于混合回归'
  if g=='U09'and t=='FP32':state='仅测试，基线同过'
  if g=='U16'and t!='FP64':state='接口需求'
  if abi:state='仅机制和加载检查'
  if g=='M188'and controls:state='整数仅跨树对照'
  if mode.startswith('辅助'):state='辅助类型，未独立计数'
  if t=='FP64'and g!='M202':
   base='未证明该入口支持 FP64。M202 默认存储降型风险不等于算子不支持'
   gap='需单独确认入口声明、存储保持及目标指令。不得据 FP32 结果外推'
  if g=='U26b'and t=='FP32':native='0/6，编译即失败'
  if i in specific and g=='loops'and not u and not ck:way='仅有分组证据，未定位该 Issue 独立节点'
  guard,wb=guardwb(g,t,u,real+abi)
  if g in ('M124','U26b','D03')and t in floats:native='原树 '+native+'，候选未上卡'
  todo=idlist(waiting,'序号')
  cand=jtext([x['树标签']+' '+x['树']for x in waiting])
  patch=jtext([x['补丁摘要'] for x in waiting])
  if g=='M158'and t!='FP64':cand+='。模型另需 U12 对照 23cd074b4797'
  if g=='M202' and mode.startswith('不属'):gap=mode
  result.append(dict(稿件=doc['稿件'],类别=doc['类型'],编号=i,组=g,对应Issue=issue,对应PR=prref,精度=t,路径性质=mode,基线支持与依据=base,修复路径=way,编译=build,主机数值=host(g,i,t),原树设备节点=native,实卡数值或存储='无数值，编译即失败'if g=='U26b'and t=='FP32'else '4/4 标量，4 项向量编译失败'if g=='M124'and t=='FP16'else '含保护区断言，见 D03.md'if g=='D03'and t in floats else '扩 FP32 '+score(real)if real and all(x['类别']=='低精度编码扩为 FP32'for x in real)else score(real) if real else ('设备存储 '+score(storage) if storage else '未定位原生数值'),保护区=guard,写回=wb,状态=state,待核=gap,官方提交=rev,原补丁=plan.get('本修复顺序','无'),原树=ah,修复依赖=plan.get('修复的依赖关系','无修复 PR'),候选或复验树=cand,复验补丁及摘要=patch,基线实卡ID=idlist(a,'实卡ID'),原树实卡ID=idlist(u,'实卡ID'),运行节点ID=idlist(u,'用例ID'),回归对照ID=idlist(controls,'实卡ID'),编译ID=idlist(ck,'编译ID'),主机与离线组级结果=extra_test,待验ID=todo,证据位置='evidence/M158-checks.csv，M158.md' if g=='M158'else 'evidence/runs-137.csv，device-nodes.csv，compile-261.csv，local-receipts.csv，waiting.csv'))
 return result
def m202(b):
 rows=[]
 for r in b:
  if r['组']!='M202' or r['角色'] not in ('官方基线','交付补丁'):continue
  m=dict(re.findall(r'(\w+)=([\w]+)',r['原参数']))
  a,b1=(m.get(k)for k in ('source','target'))
  if not a:a,b1=r['精度'].split()
  rows.append(dict(角色=r['角色'],作业=r['作业'],源=a,目标=b1,模式=m.get('mode','写回或直传'),路径='按字节上传'if 'exact'in r['作业']else '默认存储'if 'default'in r['作业']else '保留FP64',结果=r['结果'],用例ID=r['用例ID'],实卡ID=r['实卡ID'],回执=r['回执']))
 x=[v for v in rows if v['角色']=='交付补丁'and v['作业']=='M202.matrix']
 kinds=floats+fp8+['FP64']
 assert len(x)==177 and all(v['结果']=='passed'for v in x)
 assert {(v['源'],v['目标'],v['模式'])for v in x if v['模式']!='写回或直传'}=={(i,t,m)for i in kinds for t in kinds for m in ('rtne','rtz')}
 export(ev/'M202-conversions.csv',rows)
def mdtable(headers,lines):
 def tr(row):return '|'+'|'.join(str(v).replace('|','／').replace('\n',' ')for v in row)+'|\n'
 return tr(headers)+tr(['---']*len(headers))+''.join(tr(x)for x in lines)
def generate():
 checked=check_orig()
 a,b=bind()
 q=proof()
 c,d,summary=split_dtypes()
 m202(b)
 s=tab('evidence/diagnostics',Y)
 cells=[];wide=[];overview=[];gaps=[];groups=[]
 for doc in docs:
  g=doc['组'];i=doc['编号']
  z=rows_for(doc,a,b,q,c,d,s)
  cells+=z
  col={x['精度']:x for x in z}
  assert len(col)==len(z)
  nums={t:col[t]['原树设备节点'].replace('原树 ','').replace('，候选未上卡','').replace('无逐项证据','未证')for t in col}
  dtypes=floats+['INT8','INT16','INT32','INT64','UINT8','BOOL']+fp8+['FP64']
  label='Issue'if doc['类型'].endswith('Issue')else 'PR'
  state=specific.get(i,short[g])
  cand=list(dict.fromkeys(r['树标签']+' '+r['树'][:12]for r in q if r['组']==g and (g!='loops'or i in ('loops','M169'))))
  waiting=sorted(set(u for x in z for u in x['待验ID'].split()if u!='无'))
  orig=pr.get(g,{}).get('自身源码树','无')
  extra_cols='、'.join(t+' '+v for t,v in nums.items()if t not in floats and (t!='FP64'or g=='M202'))or '无单列'
  if g=='M202':extra_cols='FP64 → BF16 见转换表' if i=='M203'else '五种 FP8 及 FP64，详见转换表'
  if i=='M203':
   for dt in nums:
    if dt not in ('FP64','BF16'):nums[dt]='非该分支'
  # A separate status is kept for every draft; hardware evidence only exists in the referenced suites.
  wide.append(dict(稿件=doc['稿件'],类型=doc['类型'],编号=i,官方编号=doc['官方编号'] or '未分配',组=g,题名=doc['题名'],**{k:nums.get(k,'未单列')for k in dtypes},历史范围=doc['分类'],本轮状态=state,待验入口数=len(waiting),待验ID=' '.join(waiting)or'无',原树=orig,候选或回归='、'.join(cand)or'无单列'))
  overview.append([label+' '+i+(' '+doc['官方编号']if doc['官方编号']else ''),*[nums[t]for t in floats],extra_cols,len(waiting),state])
  gaps.append(dict(条目=label+' '+i,组=g,原分类=doc['分类'],结论=state,精度边界=prec[g]['边界']if g in prec else '原模型只见 FP32 错误路径，未绑定短序列完整输入',待验树='、'.join(cand)or'见逐格矩阵',待验ID=' '.join(waiting)or'未列入收集队列，见具体精度缺口',证据='evidence/M158-checks.csv'if g=='M158'else 'checks/'+g+'.md'))
  if label=='PR' or g=='M158':
   group=[x for x in a if x['组']==g]
   self0=[x for x in group if x['角色']=='交付补丁']
   other=[x for x in group if x['角色']=='回归对照']
   counts=Counter(v['来源']for v in q if v['组']==g)
   fixed=pr.get(g,{})
   body='# '+g+' · '+doc['题名']+'\n\n'+state+'。本次没有实卡发射。\n\n'
   body+=f"对应 Issue {z[0]['对应Issue']}。对应 PR {z[0]['对应PR']}。"+'\n\n'
   if g!='M158':
    body+=f"原修复次序 `{fixed['本修复顺序']}`，原树 `{orig}`。独立修复的外部前置为{fixed['修复的依赖关系']}。原稿范围为{prec[g]['边界']}。\n\n"
    body+='原稿与补丁见 [原清单](../pr-patches.csv)。交付树、候选树及回归对照分别列账。\n\n'
   if g in ('M124','M197','F24','D03','D05','U26b','M158','M128','M202','M175'):body+='[定位与复验说明](../diagnosis.md)\n\n'
   body+=mdtable(['精度','入口／支持','编译','主机数值','交付树设备节点','保护及写回'],[[x['精度'],x['基线支持与依据'],x['编译'],x['主机数值'],x['原树设备节点'],x['保护区']+'。'+x['写回']] for x in z])
   if group:body+='\n## 历史设备回执\n\n'+mdtable(['ID','角色','节点','树','结果','库摘要前 12 位'],[[x['实卡ID'],x['角色'],x['作业'],x['树'][:12],x['结果'],x['库摘要'][:12]]for x in group])+'\n[完整回执与实际加载库](../evidence/runs-137.csv) · [参数与重叠用例](../evidence/device-nodes.csv)\n'
   else:body+='\n[模型回放四份历史回执](../evidence/M158-checks.csv)\n'
   if waiting:body+='\n## 尚未运行\n\n'+mdtable(['来源','树','节点数'],[[tag,tree,n]for (tag,tree),n in Counter((v['来源'],v['树标签']+' '+v['树'][:12])for v in q if v['组']==g).items()])+'\n[逐项输入及库摘要](../evidence/waiting.csv)\n'
   body+='\n[精度矩阵](../matrix.csv) · [缺口总表](../gaps.csv)\n'
   write(out/'checks'/(g+'.md'),body)
   if label=='PR':
    groups.append(dict(组=g,对应Issue=z[0]['对应Issue'],对应PR=z[0]['对应PR'],原分类=doc['分类'],原树=orig,原补丁=fixed['本修复顺序'],外部修复前置=fixed['修复的依赖关系'],原树历史套件=jtext([x['实卡ID']+' '+x['作业']+' '+x['结果']for x in self0]),其他树回归=jtext([x['实卡ID']+' '+x['作业']+' '+x['结果']for x in other]),原115=counts['原115'],新增=counts['新增场景'],新树复验=counts['原19项新树复验'],本次上卡=0,判定=state,清单='checks/'+g+'.md'))
 assert len(wide)==81 and len(groups)==36 and len(gaps)==81
 assert len({(x['稿件'],x['精度'])for x in cells})==len(cells)and all(all(str(v)for v in x.values())for x in cells)
 export(out/'matrix.csv',cells);export(out/'coverage.csv',wide);export(out/'gaps.csv',gaps);export(ev/'pr-verification.csv',groups)
 write(out/'matrix.md','# 逐稿精度覆盖\n\n表内为原交付树中可归属该精度的历史节点，显示通过数 / 节点数。分母仅限已执行的用例。多输入、转换和多个 Issue 共用同一回执，横向与纵向均不可求和。仅预热、计时、构建、冒烟与解释器存储在[逐项明细](matrix.csv)区分。FP64 除 M202 组外单列为未证。待验数按该稿所对应的队列 ID 去重，同组 Issue 和 PR 共享计数。\n\n'+mdtable(['稿件','FP32','FP16','BF16','其他类型或存储','待验','范围及缺口'],overview)+'\n[全量矩阵](matrix.csv) · [待验清单](evidence/waiting.csv) · [M202 格式对](evidence/M202-conversions.csv)\n')
 export(ev/'unresolved-cells.csv',[{k:r[k]for k in ('稿件','编号','精度','路径性质','状态','原树设备节点','编译','待核','待验ID')}for r in cells if not r['路径性质'].startswith('不属')])
 save(ev/'summary.json',dict(base=rev,old_archives=checked,issues=45,prs=36,cells=len(cells),prior_main=249,main_device=133,additional_controls=4,model_replays=4,direct=261,direct_pass=240,base_also_rejected=21,explicit_promotion=21,old_queue=115,added=66,repeat_new_tree=19,executed=0,old_classifications=dict(Counter(x['原分类']for x in groups)),release=False))
 print('matrix',len(cells),'documents',len(wide),'groups',len(groups))
if __name__=='__main__':generate()
