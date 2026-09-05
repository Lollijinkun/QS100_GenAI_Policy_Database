import json
DIMS=['A1','A2','A3','A4','B1','B2','B3','B4','C1','C2','C3','C4']
A=['A1','A2','A3','A4']; B=['B1','B2','B3','B4']; C=['C1','C2','C3','C4']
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

ds={'framework':'ABC-3D (规则显性化A-认知协同B-能力内化C)','n':len(master),'source':'Coder-A AI辅助初码(全102校, 待Coder-B复码检验)','schools':{}}
for u in master:
    sc=master[u]['scores']
    a=round(sum(sc[d] for d in A)/4,3); b=round(sum(sc[d] for d in B)/4,3); c=round(sum(sc[d] for d in C)/4,3)
    ds['schools'][u]={'rank':meta[u]['rank'],'country':meta[u]['country'],'region':reg(meta[u]['country']),
                      'scores':sc,'A':a,'B':b,'C':c,'total':round(a+b+c,3),
                      'notes':master[u].get('notes',{})}
json.dump(ds, open('dataset_coderA.json','w'), ensure_ascii=False, indent=1)
print('wrote dataset_coderA.json with', len(ds['schools']), 'schools')
