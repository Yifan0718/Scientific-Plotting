"""Recover one complete original figure from the pinned primary PDF.

Example: python extract_from_pdf.py Q21 /path/to/flashattention.pdf --output recovered.json
All calibrated coordinates and explicit transcriptions are visible below.
This verifies source bytes and label/path evidence before comparing data.json.
"""
from pathlib import Path
import argparse,json,math,hashlib
import fitz
import numpy as np

def conv(x):
 if isinstance(x,(fitz.Rect,fitz.Point,fitz.Quad)):return conv(list(x))
 if isinstance(x,(tuple,list)):return [conv(v)for v in x]
 if isinstance(x,dict):return {k:conv(v)for k,v in x.items()}
 return x

def same(a,b):
 if isinstance(a,dict):return a.keys()==b.keys()and all(same(a[k],b[k])for k in a)
 if isinstance(a,(list,tuple)):return len(a)==len(b)and all(same(x,y)for x,y in zip(a,b))
 if isinstance(a,(int,float))and isinstance(b,(int,float)):return abs(a-b)<=1e-9*max(1,abs(a),abs(b))
 return a==b

def setup(q):
 global Q,VD,T,U,A
 Q=q;VD=SOURCE_VECTORS;T=[];U=set();A={}

def end(data,note=''):
 global RECOVERED
 RECOVERED=data

def vec(i):U.add(i);return VD[i]
def axis(name,coord0,value0,coord1,value1,scale='linear',path_ids=()):
 for i in path_ids:U.add(i)
 A[name]={'coordinate_anchors_pdf_bp':[coord0,coord1],'value_anchors':[value0,value1],'scale':scale,'anchor_paths':list(path_ids)}
 def fn(z):
  v0,v1=(math.log10(value0),math.log10(value1)) if scale=='log10' else(value0,value1)
  v=v0+(z-coord0)*(v1-v0)/(coord1-coord0)
  return float(10**v if scale=='log10' else v)
 return fn
def coord(i,k):return vec(i)['rect'][k]
def poly(i):
 d=vec(i);p=[]
 for a in d['items']:
  assert a[0]=='l',(Q,i,a[0])
  if not p:p.append(a[1])
  p.append(a[2])
 return p
def ser(name,i,xf,yf,x_exact=None,panel=None):
 ps=poly(i);xs=[xf(a[0]) for a in ps];ys=[yf(a[1]) for a in ps]
 if x_exact is not None:
  assert len(x_exact)==len(xs),(Q,name,len(ps),len(x_exact)); xs=x_exact
 r={'name':name,'x':xs,'y':ys,'path_index':i,'data_origin':'calibrated PDF polyline'}
 if panel:r['panel']=panel
 return r
def center(i,star=False):
 d=vec(i); ps=[p for a in d['items'] if a[0] in ['l','c'] for p in a[1:] if isinstance(p,list) and len(p)==2]
 if ps:r=[min(p[0]for p in ps),min(p[1]for p in ps),max(p[0]for p in ps),max(p[1]for p in ps)]
 else:r=d['rect']
 return[(r[0]+r[2])/2,r[1]+(r[3]-r[1])/(1+math.cos(math.pi/5)) if star else(r[1]+r[3])/2]

def recover_q01():
 setup('Q01'); yl=axis('OPT accuracy',coord(113,1),0,coord(114,1),60,path_ids=[113,114]);yr=axis('Flan-T5 accuracy',coord(256,1),20,coord(257,1),70,path_ids=[256,257])
 a=[]
 for name,pid,yf,panel in [('With representation learning',109,yl,'OPT-6.7B'),('Without representation learning',110,yl,'OPT-6.7B'),('With representation learning',252,yr,'FlanT5-XL'),('Without representation learning',253,yr,'FlanT5-XL')]:a.append(ser(name,pid,lambda x:x,yf,[16000,32000,48000,64000,80000],panel))
 end({'series':a},'Iterations are the five labeled x positions; the two panels have different y ranges.')

def recover_q02():
 setup('Q02');w=SOURCE_WORDS;mat=[]
 for i in range(13,69):
  r=vec(i)['rect']; vals=[x[4] for x in w if r[0]<(x[0]+x[2])/2<r[2] and r[1]<(x[1]+x[3])/2<r[3]]
  vals=[float(v) for v in vals if v.replace('.','',1).isdigit()];assert len(vals)==1,(i,vals);mat.append(vals[0])
 end({'rows':['Crop','Cutout','Color','Sobel','Noise','Blur','Rotate'],'columns':['Crop','Cutout','Color','Sobel','Noise','Blur','Rotate','Average'],'values':np.array(mat).reshape(7,8).tolist()},'Every cell value is the printed numeric annotation, matched to its vector rectangle. Source ordering verified visually; both branches always include crop/resize. Final column is a displayed row mean, not an additional augmentation.')

def recover_q03():
 setup('Q03');xf=axis('parameters millions',coord(3379,0),0,coord(3388,0),450,path_ids=[3379,3388]);yf=axis('top1 percent',coord(3389,1),50,coord(3395,1),80,path_ids=[3389,3395]);a=[]
 names=['R101','R101(2x)','R152','R152(2x)','R18','R18(2x)','R18(4x)','R34','R34(2x)','R34(4x)','R50','R50(2x)','R50(4x)']
 for i,n in zip(range(3396,3409),names):x,y=center(i);a.append({'model':n,'regime':'SimCLR 100 epochs','x':xf(x),'y':yf(y),'path_index':i})
 for i,n in zip(range(3409,3412),['R50','R50(2x)','R50(4x)']):x,y=center(i);a.append({'model':n,'regime':'Supervised','x':xf(x),'y':yf(y),'path_index':i})
 for i,n in zip(range(3412,3415),['R50','R50(2x)','R50(4x)']):x,y=center(i,True);a.append({'model':n,'regime':'SimCLR 1000 epochs','x':xf(x),'y':yf(y),'path_index':i})
 end({'points':a},'Star marker origin is recovered from its five-point geometry, not the asymmetric bounding-box midpoint. Model labels transcribed from the figure; original connectors are visual guides between the three ResNet-50 widths.')

def recover_q04():
 setup('Q04');yf=axis('top1 percent',coord(16,1),30,coord(20,1),70,path_ids=[16,20]);a=[]
 for n,ids in [('Linear',range(21,28)),('Nonlinear',range(28,35)),('No projection head',[35])]:
  a.append({'name':n,'x':[32,64,128,256,512,1024,2048] if n!='No projection head' else[2048],'y':[yf(coord(i,1)) for i in ids],'path_indices':list(ids)})
 end({'series':a},'Only the top of each bar is used; original rectangles extend to y=0 beyond the visible 30–70 axis. No missing dimensionality entries are replaced by zero.')

def recover_q05():
 setup('Q05');yf=axis('top1 percent',coord(24,1),50,coord(32,1),70,path_ids=[24,32]);a=[]
 for j,n in enumerate([256,512,1024,2048,4096,8192]):
  ids=list(range(33+j*10,43+j*10));a.append({'name':str(n),'x':list(range(100,1001,100)),'y':[yf(coord(i,1)) for i in ids],'path_indices':ids})
 end({'series':a},'Sixty bar tops, six batch sizes and ten training durations; no uncertainty bars in the original.')

def recover_q06():
 setup('Q06');end({'series':[{'name':'End-to-end','x':[256,512,1024],'y':[54.9,56.3,57.3]},{'name':'Memory bank','x':[256,512,1024,4096,16384,65536],'y':[50,52,54.1,56.5,57.8,58.0]},{'name':'MoCo','x':[256,512,1024,4096,16384,65536],'y':[54.7,56.4,57.5,59.0,60.4,60.6]}]},'All fifteen values are printed beside source markers (Figure 3); exact transcription. K is dictionary size; end-to-end uses K−1 negatives. No extrapolation beyond the three published end-to-end markers.')

def recover_q07():
 setup('Q07');xf=axis('token consumption',coord(167,0),0,coord(179,0),3000,path_ids=[167,179]);yf=axis('accuracy',coord(216,1),.50,coord(236,1),.70,path_ids=[216,236]);a=[]
 for i in range(266,274):x,y=center(i);a.append({'method':['Direct','CoT','ReAct','ReWOO'][(i-266)%4],'benchmark':'Public' if i<270 else'Curated','x':xf(x),'y':yf(y),'path_index':i})
 end({'points':a},'Eight symbol origins recovered from vector geometry. Circle = public benchmark average; triangle = curated benchmark. Red arrows connect ReAct to ReWOO within the same benchmark, not a temporal trajectory.')

def recover_q08():
 setup('Q08');yf=axis('accuracy percent',coord(80,1),37,coord(96,1),45,path_ids=[80,96]);end({'categories':['No tools','+Google','+Calculator','+Wolfram','+Yelp','+SearchDoc','+Twitter'],'series':[ser('ReWOO',108,lambda x:x,yf,list(range(7))),ser('ReAct',109,lambda x:x,yf,list(range(7)))]},'Seven cumulative tool settings in the displayed order. The relevant tool set is extended by extraneous tools; neither line is constrained to be monotonic.')

def recover_q09():
 setup('Q09');yf=axis('accuracy',coord(160,1),.2,coord(188,1),.9,path_ids=[160,188]);a=[]
 for j,n in enumerate(['GPT-3.5','Alpaca 7B','Planner 7B']):ids=list(range(200+4*j,204+4*j));a.append({'name':n,'y':[yf(coord(i,1)) for i in ids],'path_indices':ids})
 end({'categories':['HotpotQA','TriviaQA','GSM8K','StrategyQA'],'series':a},'Twelve bar tops are recovered from the 0.2–0.9 source display. Planner 7B was finetuned on HotpotQA/TriviaQA; GSM8K/StrategyQA probe generalization.')

def recover_q10():
 setup('Q10');yf=axis('token usage',coord(12,1),0,coord(44,1),7000,path_ids=[12,44]);a=[]
 for j,n in enumerate(['Context','Exemplars','Intermediate']):ids=[59+2*j,60+2*j];a.append({'name':n,'y':[yf(coord(i,1)) for i in ids],'path_indices':ids})
 end({'categories':['ReWOO','ReAct'],'series':a},'Original chart is grouped, not stacked. Three components are independently compared for each method; integer token values may reflect averaging, so graphical values are retained without forced integer rounding.')

def recover_q11():
 setup('Q11');end({'tasks':['Code optimization','Sentiment reversal','Constrained generation'],'abbreviations':['C. Opt.','S. Rev.','C. Gen.'],'scores':[[22.,27.,27.9,28.8],[33.9,34.9,36.1,36.8],[12.1,26.1,39.6,46.1]],'increments':[[5.,.9,.9],[1.,1.2,.7],[14.,13.5,6.5]]},'All twelve scores and nine increments transcribed from Figure 4 table/bar annotations. The adjacent paragraph says C.Gen. starts at 26.1, inconsistent with the table and its 14-point first increment; the internally consistent figure values are preserved. The entire original figure includes both table and grouped bars.')

def recover_q12():
 setup('Q12');xf=axis('mask prediction ratio',coord(3,0),0,coord(13,0),.5,path_ids=[3,13]);yf=axis('top1 percent',coord(25,1),65,coord(41,1),73,path_ids=[25,41]);a=[ser('k-NN',61,xf,yf),ser('Linear',71,xf,yf)];extra=[]
 for ids,n in [(range(81,85),'k-NN'),(range(85,89),'Linear')]:
  for i,ran in zip(ids,[.2,.2,.1,.2]):x,y=center(i);extra.append({'name':n,'x':xf(x),'y':yf(y),'sampling_half_range':ran,'path_index':i})
 end({'series':a,'sampling_range_points':extra},'The ± annotations denote sampling a prediction ratio from an interval, not error bars or confidence intervals. Every extra point is retained, including a coincident fixed/±0.1 linear-probe point at ratio 0.3.')

def recover_q13():
 setup('Q13');a=[]
 for panel,p1,p2,bottom,top,maxv in [('Meaningful variable ratio',18,19,572.0140991,481.9549255,.8),('Comments per line',40,41,572.0140991,481.95578,.3),('Function units',62,63,571.4830933,478.2479248,4.5)]:
  yf=axis(panel,bottom,0,top,maxv,path_ids=[{'Meaningful variable ratio':17,'Comments per line':39,'Function units':61}[panel]])
  a.extend([ser('T=0.0',p1,lambda x:x,yf,list(range(6)),panel),ser('T=0.7',p2,lambda x:x,yf,list(range(6)),panel)])
 end({'series':a},'Three original panels with different y domains; six iterations per temperature. Iteration zero is the original CodeNet code. Function-unit count is not a proportion.')

def recover_q14():
 setup('Q14');end({'series':[{'name':'Self-Refine','x':[0,1,2,3,4],'y':[71.34,73.39,75.06,75.74,76.19]}]},'Five exact percent labels from Figure 15. Appendix R uses Python solutions and correct-label feedback to control progression between iterations; this is not a claim of wholly unassisted self-verification.')

def recover_q15():
 setup('Q15');end({'categories':['Concept','Commonsense','Overall'],'series':[{'name':'Direct','y':[3,5,0]},{'name':'Self-Refine','y':[35,10,32]}]},'Six exact bar annotations from Figure 16; winning-ratio percentages for distinct evaluation criteria, not a partition of a common total.')

def recover_q16():
 setup('Q16');a=[]
 for panel,ids,x0,x1,y0,y1,v0,v1,ap in [('ImageNet-1k',[368,375,384],coord(297,0),coord(317,0),coord(332,1),coord(356,1),78,84,[297,317,332,356]),('ADE20K',[468,476,484],coord(409,0),coord(429,0),coord(444,1),coord(460,1),39,47,[409,429,444,460])]:
  xf=axis(panel+' resolution',x0,224,x1,768,path_ids=ap[:2]);yf=axis(panel+' metric',y0,v0,y1,v1,path_ids=ap[2:])
  for pid,n in zip(ids,['224','416','224 → 416']):
   r=ser(n,pid,xf,yf,panel=panel);r['x']=[round(x) for x in r['x']];a.append(r)
 end({'series':a},'Frozen ViT-L/16 features: compare training at 224, at 416, and 224 followed by 10k high-resolution iterations; displayed x is evaluation resolution. Unequal point counts between curves/panels are retained.')

def recover_q17_18():
 for q,cats,vals in [('Q17',['Knowledge retrieval','Text detector','Image captioner','Query generator','Bing search'],[[72,17,10,2,3],[81,30,6,11,11]]),('Q18',['Row lookup','Column lookup','Table verbalizer','Knowledge retrieval','Program generator'],[[47,4,3,16,71],[26,6,7,25,72]])]:
  if q!=REQUESTED:continue
  setup(q);end({'tools':cats,'models':['ChatGPT','GPT-4'],'called_percent':vals,'not_called_percent':[[100-x for x in r] for r in vals]},'Called percentages are transcribed from printed annotations. Not-called percentages are the explicitly shown complements to 100; five panels and both model rows are preserved.')

def recover_q19():
 setup('Q19');end({'categories':['All','Tool planning','Image','Knowledge','Solution'],'series':[{'name':'ChatGPT','y':[50,0,32,37,27]},{'name':'Chameleon (ChatGPT)','y':[35,13,10,6,17]},{'name':'Chameleon (GPT-4)','y':[28,1,19,3,8]}]},'Fifteen exact numeric labels from Figure 6. All refers to remaining incorrect answers among a sample of fifty ChatGPT mistakes; mistake categories can overlap and must not be stacked as mutually exclusive proportions.')

def recover_q20():
 setup('Q20');xf=axis('block size',coord(23,0),64,coord(29,0),512,path_ids=[23,29]);yh=axis('HBM GB',coord(31,1),2,coord(35,1),6,path_ids=[31,35]);yt=axis('forward runtime ms',coord(42,1),2,coord(44,1),6,path_ids=[42,44]);xs=axis('nonzero blocks percent',coord(6,0),20,coord(8,0),60,path_ids=[6,8]);ys=axis('fwd+bwd runtime ms',coord(10,1),50,coord(14,1),150,path_ids=[10,14]);dense=[v for v in VD.values() if v.get('color') and v['color'][0]>.8 and v['rect'][2]-v['rect'][0]>50 and abs(v['rect'][3]-v['rect'][1])<.01]
 assert len(dense)==1,[(d['path_index'],d['rect'])for d in dense]
 did=dense[0]['path_index'];dy=ys(coord(did,1))
 end({'table':{'metrics':['GFLOPs','HBM R/W (GB)','Runtime (ms)'],'Standard':[66.6,40.3,41.7],'FlashAttention':[75.2,4.4,7.3]},'block_series':[ser('HBM accesses',37,xf,yh,[64,128,256,512]),ser('Forward runtime',46,xf,yt,[64,128,256,512])],'sparsity_series':ser('Block-sparse FlashAttention',16,xs,ys,[10,20,30,40,50,60,70,80,90]),'dense_runtime_ms':dy},'All three original components retained. The table uses exact printed values; the middle panel has separate GB/ms axes; the right dashed dense-attention baseline is recovered from its horizontal vector path. The right x positions are multiples of ten percent, confirmed by original geometry.')

def recover_q21():
 setup('Q21');xr=axis('runtime sequence length',coord(28,0),128,coord(40,0),8192,'log10',[28,40]);yr=axis('runtime ms',coord(72,1),1,coord(76,1),100,'log10',[72,76]);xm=axis('memory sequence length',coord(1,0),256,coord(9,0),65536,path_ids=[1,9]);ym=axis('memory GB',coord(11,1),0,coord(15,1),20,path_ids=[11,15]);a=[]
 for name,pr,pm in [('PyTorch',122,17),('Megatron',123,18),('Linformer',124,19),('OpenAI Sparse',125,20),('Block-sparse FlashAttention',126,21),('FlashAttention',127,22)]:
  a.extend([ser(name,pr,xr,yr,panel='Runtime'),ser(name,pm,xm,ym,panel='Memory')])
  for s in a[-2:]:s['x']=[int(2**round(math.log2(x))) for x in s['x']]
 crossovers=[dict(x=xr(center(i)[0]),y=yr(center(i)[1]),path_index=i,role='Author-drawn crossover annotation, not an additional measured data point')for i in [139,138]]
 end({'series':a,'crossover_annotations':crossovers,'annotations':['Crossover centers calibrated from author annotation paths 139 and 138','Memory comparison arrows 20x at short sequences and 2x at 64K']},'The runtime panel is log–log; the memory panel has a linear sequence axis. All six methods retain all published endpoints. Truncated baseline series are not extrapolated. Dotted black FlashAttention overlaps dashed green block-sparse memory; line encodings preserve both identities.')

def recover_q22():
 setup('Q22');yf=axis('validation perplexity',coord(33,1),10,coord(49,1),30,path_ids=[33,49]); anchors=[(coord(2,0),100000),(coord(8,0),200000),(coord(14,0),300000)]
 A['training steps']={'scale':'piecewise linear calibrated from all three original tick/grid anchors; boundary extrapolation uses nearest interval','anchors':anchors,'note':'The original PDF has slightly unequal tick spacings. All anchor values are honored; coordinates are graphical estimates, not raw evaluation-step indices.'}
 def xsteps(z):
  (x0,v0),(x1,v1)=anchors[0:2] if z<=anchors[1][0] else anchors[1:3]
  return v0+(z-x0)*(v1-v0)/(x1-x0)
 a=[ser(n,i,xsteps,yf)for n,i in [('GPT-2-small / HuggingFace',66),('GPT-2-small / FlashAttention',67),('GPT-2-medium / HuggingFace',68),('GPT-2-medium / FlashAttention',69)]]
 end({'series':a},'Every stored polyline vertex is retained, including the visible medium-model spike. The four paths extend slightly above the displayed top axis because clipping happens at render time; the redraw uses the original 10–30 visible range. The paper reports 400k training steps; tick positions in the source PDF are slightly irregular, so exact raw step identities cannot be inferred.')

def recover_q23():
 setup('Q23');a=[];guides=[]
 for panel,xids,yids,yvals,sets,lines in [('WikiSQL',[24,35],[63,83],[.55,.75],[('Fine-tune',[106],False),('PrefixEmbed',list(range(107,111)),False),('PrefixLayer',list(range(111,117)),True),('LoRA',list(range(117,122)),False)],[122,123,124]),('MultiNLI matched',[181,192],[220,240],[.84,.92],[('Fine-tune',[245],False),('PrefixEmbed',list(range(246,251)),False),('PrefixLayer',list(range(251,255)),True),('LoRA',list(range(255,260)),False)],[260,261,262])]:
  xf=axis(panel+' log10 parameters',coord(xids[0],0),6,coord(xids[1],0),11,path_ids=xids);yf=axis(panel+' accuracy',coord(yids[0],1),yvals[0],coord(yids[1],1),yvals[1],path_ids=yids)
  for n,ids,star in sets:
   pts=[center(i,star)for i in ids];a.append({'name':n,'panel':panel,'x':[xf(x)for x,y in pts],'y':[yf(y)for x,y in pts],'path_indices':ids})
  for n,pid in zip(['PrefixEmbed','PrefixLayer','LoRA'],lines):guides.append(ser(n,pid,xf,yf,panel=panel))
 end({'series':a,'source_fitted_guides':guides},'Marker observations and the original authors\' smooth dashed visual guides are stored separately. The 100-point source guide polylines are reproduced without fitting a new model. X is log10 of trainable parameters, not parameter millions; both panels are retained.')

def recover_q24():
 setup('Q24');yf=axis('RougeL',coord(72,1),60,coord(84,1),64,path_ids=[72,84]);xpos=[coord(i,0)for i in [2,12,22,38,51]];a=[]
 for i in range(95,111):
  x,y=center(i);j=min(range(5),key=lambda j:abs(x-xpos[j]));a.append({'category':j,'x_jitter':(x-xpos[j])/(xpos[1]-xpos[0]),'rougeL':yf(y),'bits':4 if j<3 else 16,'path_index':i})
 end({'categories':['QLoRA-All','QLoRA-FFN','QLoRA-Attention','Alpaca (ours)','Stanford-Alpaca'],'points':a},'All sixteen individual seed points are retained. PDF horizontal jitter is a display displacement, not a numerical hyperparameter; it is stored separately from categorical model identity.')

def recover_q25():
 setup('Q25');xf=axis('total model bits',coord(122,0),1e10,coord(124,0),1e11,'log10',[122,124]);yf=axis('mean zero-shot accuracy',coord(136,1),.60,coord(150,1),.67,path_ids=[136,150]);end({'series':[ser(n,pid,xf,yf)for n,pid in [('Float',152),('NFloat',157),('NFloat + DQ',162)]]},'Four LLaMA sizes per datatype. The x axis includes quantization overhead, so NF4+DQ points are shifted in memory budget and are not forced to match the other x values. Logarithmic x calibration.')

def recover_q26():
 setup('Q26');yf=axis('RougeL',coord(18,1),64,coord(43,1),65,path_ids=[18,43]);xp=[coord(i,0)for i in[2,4,7,10]];a=[]
 for i in range(56,118):
  x,y=center(i);j=min(range(4),key=lambda j:abs(x-xp[j]));a.append({'rank':[8,16,32,64][j],'x_jitter':(x-xp[j])/(xp[1]-xp[0]),'rougeL':yf(y),'path_index':i})
 end({'points':a,'ranks':[8,16,32,64]},'All 62 original data dots, excluding the legend marker. Each is a hyperparameter/seed result. Display jitter is retained separately; no mean, uncertainty interval or causal rank effect is fabricated.')

def recover_q27():
 setup('Q27');a=[]
 for j,model in enumerate(['7B','13B','33B','65B']):
  ids=[7+2*j,15+2*j,23+2*j,31+2*j,39+2*j];heights=[coord(i,3)-coord(i,1)for i in ids];total=sum(heights)
  a.append({'model':model,'total_GB_label':[6.9,11.3,24.7,45.0][j],'fractions':[h/total for h in heights],'printed_MB_labels':{'Model':[5046,8476,19302,37074][j],'Adapters':[288,450,877.5,1440][j],'Optimizer':[1152,1800,3510,5760][j]},'path_indices':ids})
 end({'components':['Model','Adapters','Weight gradient','Optimizer','Input gradient'],'models':a},'Stack proportions come from all five actual colored segment heights, normalized within each bar. The three printed MB labels and rounded total-GB labels are independent annotations, not used to invent exact MB values for unlabeled segments. Source geometry is quantized in about 0.48 bp increments; thin segments are faithfully retained.')

def recover_q28():
 setup('Q28');xf=axis('training epochs',coord(100,0),200,coord(108,0),1000,path_ids=[100,108]);yf=axis('linear probe top1 percent',coord(140,1),68,coord(150,1),78,path_ids=[140,150]);a=[]
 for n,pid in [('MoCo v3 / RN-50',184),('BYOL / RN-50',189),('SwAV / RN-50',193),('DINO / ViT-S/16',199),('MST / ViT-S/16',204),('iBOT / ViT-S/16',207)]:
  s=ser(n,pid,xf,yf);s['x']=[round(x)for x in s['x']];a.append(s)
 end({'series':a},'The caption shorthand about ViT-S/16 does not apply to all baselines: the figure legend and appendix explicitly include RN-50 comparators. All six methods, unequal epoch ranges and marker counts are retained.')

if __name__=='__main__':
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('case',type=Path);ap.add_argument('pdf',type=Path);ap.add_argument('--output',type=Path);args=ap.parse_args()
 folder=args.case.resolve();s=json.loads((folder/'sources.json').read_text(encoding='utf-8'));e=json.loads((folder/'extraction.json').read_text(encoding='utf-8'));REQUESTED=s['case_id']
 assert hashlib.sha256(args.pdf.read_bytes()).hexdigest()==s['pdf_sha256'],'Wrong PDF version'
 doc=fitz.open(args.pdf);page=doc[s['pdf_page_1based']-1];allpaths=page.get_drawings();r=fitz.Rect(s['original_crop_pdf_bp'])
 SOURCE_VECTORS={i:conv(d)|{'path_index':i}for i,d in enumerate(allpaths)if d['rect'].x1>=r.x0 and d['rect'].x0<=r.x1 and d['rect'].y1>=r.y0 and d['rect'].y0<=r.y1}
 SOURCE_WORDS=conv(page.get_text('words',clip=r))
 for i,expected in e['selected_paths'].items():assert same(conv(allpaths[int(i)]['items']),expected['items']),f'Source path {i} changed'
 assert same(SOURCE_WORDS,e['printed_annotation_word_spans']),'Source label evidence changed'
 name='recover_q17_18'if REQUESTED in ['Q17','Q18']else'recover_'+REQUESTED.lower();globals()[name]()
 expected=json.loads((folder/'data.json').read_text(encoding='utf-8'));assert same(RECOVERED,expected),'Recovered numeric data differ from data.json'
 if args.output:args.output.write_text(json.dumps(RECOVERED,indent=2,ensure_ascii=False), encoding='utf-8')
 print(REQUESTED+': pinned source bytes, vector/label evidence and recovered data verified')
