import json, random
DIMS=['A1','A2','A3','A4','B1','B2','B3','B4','C1','C2','C3','C4']
master=json.load(open('coderA_scores.json'))
pf=json.load(open('policy_fulltext.json'))
meta={v['uni']:v for v in pf}
def reg(c):
    if c=='美国': return '美国'
    if c=='英国': return '英国'
    if c=='中国': return '中国大陆'
    if c=='中国香港': return '中国香港'
    if c=='新加坡': return '新加坡'
    if c=='澳大利亚': return '澳大利亚'
    if c=='加拿大': return '加拿大'
    if c in ('日本','韩国'): return '东亚(日韩)'
    if c in ('荷兰','德国','法国','瑞士','比利时','意大利','瑞典','丹麦','挪威','芬兰','西班牙','奥地利','爱尔兰'): return '欧洲其他'
    return '其他(中东/南美/新马等)'

groups={}
for u in master:
    groups.setdefault(reg(meta[u]['country']),[]).append(u)
total=len(master); target=30
alloc={}
for r,us in sorted(groups.items(), key=lambda x:-len(x[1])):
    alloc[r]=max(1,round(len(us)/total*target))
diff=target-sum(alloc.values())
ks=sorted(alloc, key=lambda x:-alloc[x])
i=0
while diff!=0:
    r=ks[i%len(ks)]
    if diff>0: alloc[r]+=1; diff-=1
    elif alloc[r]>1: alloc[r]-=1; diff+=1
    i+=1
print('allocation:', alloc, 'sum=',sum(alloc.values()))

sample=[]
for r,us in groups.items():
    n=alloc[r]
    us_sorted=sorted(us, key=lambda u: sum(master[u]['scores'][d] for d in DIMS))
    if n>=len(us_sorted):
        pick=us_sorted[:]
    else:
        idx=[int(round(j*(len(us_sorted)-1)/(n-1))) for j in range(n)] if n>1 else [0]
        pick=[us_sorted[j] for j in idx]
    sample.extend(pick)
if '巴黎文理研究大学' not in sample:
    sample.append('巴黎文理研究大学')
print('sample size:', len(sample))

out={'n':len(sample),
     'description':'分层信度样本(Coder-B独立复码)，由Coder-A(全102校AI辅助初码)按地区比例抽取，含低分边界校',
     'schools':[]}
for u in sample:
    out['schools'].append({'uni':u,'rank':meta[u]['rank'],'country':meta[u]['country'],
                           'region':reg(meta[u]['country']),
                           'file':"%03d_%s.txt"%(meta[u]['rank'],u),
                           'coderA':master[u]['scores'],
                           'coderB_template':{d:None for d in DIMS}})
json.dump(out, open('reliability_sample_coderB.json','w'), ensure_ascii=False, indent=1)
print('wrote reliability_sample_coderB.json')

with open('reliability_sample_coderB.md','w') as f:
    f.write('# Coder-B 独立复码样本（30校，分层抽样）\n\n')
    f.write('请逐校阅读 QS2027前100高校GenAI政策/ 下对应 .txt 全文，按编码手册对12维度评分（0/0.5/1/1.5/2）。\n')
    f.write('返回格式：每校给出 scores（A1..C4）与一句证据 notes。Coder-A 仅供参考，请勿受其影响。\n\n')
    for s in out['schools']:
        f.write("- **%s** (rank %s, %s, %s) 文件: `%s`\n  Coder-A参考: %s\n\n"%(s['uni'],s['rank'],s['country'],s['region'],s['file'],s['coderA']))
print('wrote reliability_sample_coderB.md')
