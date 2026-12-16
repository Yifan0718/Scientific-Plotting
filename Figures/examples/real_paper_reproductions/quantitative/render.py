"""Offline quantitative reproduction. TeX typesets every label; data remain editable."""
from pathlib import Path
import sys,json,shutil,subprocess,tempfile,hashlib,datetime,argparse,os
PARSER=argparse.ArgumentParser(description=__doc__)
PARSER.add_argument('cases',nargs='*')
PARSER.add_argument('--tex-env',type=Path)
PARSER.add_argument('--engine',help='TeX executable; defaults to PAPER_TEX_ENGINE or pdflatex')
PARSER.add_argument('--font-profile',choices=['paper-serif','coordinated-sans','computer-modern','latin-modern','manuscript'],default='paper-serif')
PARSER.add_argument('--paper-fonts',type=Path,help='Manuscript font preamble; required for the manuscript profile')
OPTIONS=PARSER.parse_args()
if OPTIONS.tex_env:os.environ.update(json.loads(OPTIONS.tex_env.read_text(encoding='utf-8')))
HERE=Path(__file__).resolve().parent
font_root=HERE/'_shared'
if not (font_root/'paper_plot_support.py').exists():raise RuntimeError('Missing bundled shared paper font/PGF support files')
sys.path.insert(0,str(font_root))
import paper_plot_support as ps
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.ticker import NullFormatter
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
import fitz
ps.select_profile(OPTIONS.font_profile,OPTIONS.paper_fonts,OPTIONS.engine)
ps.configure()
plt.rcParams.update({'xtick.labelsize':8,'ytick.labelsize':8,'legend.fontsize':8,'axes.titlesize':9,'axes.labelsize':8.4,'lines.linewidth':1.25,'lines.markersize':3.8,'grid.color':'#d5dde2','grid.linewidth':.45,'legend.frameon':False,'axes.spines.top':False,'axes.spines.right':False})
C=['#2769a0','#d17922','#2f8a70','#9a4a83','#788b36','#8c6a51'];INK='#22313c'
def new(w,h):return plt.figure(figsize=(w/25.4,h/25.4))
def axstyle(ax):
 ax.set_axisbelow(True);ax.grid(True,axis='y');ax.tick_params(length=2.5,width=.55,pad=3);return ax
def line(ax,s,color=None,marker='o',label=None,**kw):return ax.plot(s['x'],s['y'],color=color,marker=marker,label=label or s['name'],**kw)[0]
def legend(fig,handles,labels=None,ncol=3,y=.02,**kw):return fig.legend(handles,labels if labels is not None else [h.get_label() for h in handles],ncol=ncol,loc='lower center',bbox_to_anchor=(.5,y),handlelength=2,columnspacing=1.25,**kw)
def title(ax,text):ax.set_title(text,loc='left',pad=6,fontweight='bold')
def grouped(ax,categories,series,colors=None,annotate=False):
 colors=colors or C;x=np.arange(len(categories));ww=.78/len(series);hs=[]
 for j,s in enumerate(series):
  bars=ax.bar(x+(j-(len(series)-1)/2)*ww,s['y'],ww*.94,color=colors[j],label=s['name'],zorder=3);hs.append(bars)
  if annotate:
   for b,v in zip(bars,s['y']):ax.annotate(f'{v:g}',(b.get_x()+b.get_width()/2,v),xytext=(0,3),textcoords='offset points',ha='center',va='bottom',fontsize=8)
 ax.set_xticks(x,categories);axstyle(ax);return hs

def make(q,d):
 if q=='Q01':
  f=new(140,72);axs=f.subplots(1,2);hs=[]
  for k,(ax,panel)in enumerate(zip(axs,['OPT-6.7B','FlanT5-XL'])):
   for j,s in enumerate([s for s in d['series'] if s['panel']==panel]):hs.append(line(ax,s,C[j],marker=['o','s'][j]))
   ax.set_xticks([16000,32000,48000,64000,80000],['16k','32k','48k','64k','80k']);ax.set_xlabel('Training iterations');ax.set_ylabel(r'Zero-shot VQAv2 accuracy (\%)');ax.set_ylim((0,60)if k==0 else(20,70));title(ax,f'({chr(97+k)}) ViT-G + {panel}');axstyle(ax)
  f.subplots_adjust(left=.10,right=.99,top=.88,bottom=.17,wspace=.34)
  for ax in axs:ax.legend(handles=hs[:2],loc='lower left',handlelength=1.5,labelspacing=.25,borderaxespad=.25)
 elif q=='Q02':
  f=new(140,84);ax=f.add_axes([.13,.18,.735,.78]);m=np.array(d['values']);im=ax.imshow(m,cmap='inferno',vmin=0,vmax=60,aspect='auto')
  ax.set_xticks(range(8),d['columns'],rotation=35,ha='right');ax.set_yticks(range(7),d['rows']);ax.set_xlabel('Second transformation');ax.set_ylabel('First transformation');ax.tick_params(length=0);ax.set_xticks(np.arange(-.5,8,1),minor=True);ax.set_yticks(np.arange(-.5,7,1),minor=True);ax.grid(which='minor',color='white',linewidth=.2,alpha=.45);ax.tick_params(which='minor',length=0);ax.axvline(6.5,color='white',lw=1.4)
  for i in range(7):
   for j in range(8):ax.text(j,i,f'{m[i,j]:.1f}',ha='center',va='center',color=INK if m[i,j]>44 else 'white',fontsize=8.4)
  cax=f.add_axes([.89,.18,.025,.78]);cb=f.colorbar(im,cax=cax);cb.set_label(r'Top-1 accuracy (\%)');cb.set_ticks([0,10,20,30,40,50,60]);cb.outline.set_visible(False)
 elif q=='Q03':
  f=new(140,113);ax=f.add_axes([.12,.12,.86,.77]);groups=['SimCLR 100 epochs','SimCLR 1000 epochs','Supervised'];hs=[]
  for j,g in enumerate(groups):
   a=[v for v in d['points']if v['regime']==g];col=[C[0],C[3],C[2]][j];hs.append(ax.scatter([v['x']for v in a],[v['y']for v in a],s=[18,43,30][j],marker=['o','*','X'][j],color=col,label=g,zorder=4))
   if j:ax.plot([v['x']for v in a],[v['y']for v in a],ls=':',color=col,lw=1)
   for v in a:
    label=v['model']+('*'if j==1 else '');dy=-8
    if j==2:label='Sup. '+label;dy=-11
    if j==1:dy=-4 if v['model']=='R50'else -11
    if j==0 and v['model']=='R18':dy=4
    ax.annotate(label,(v['x'],v['y']),xytext=(4,dy),textcoords='offset points',ha='left',va='center',fontsize=8,color=col)
  ax.set_xlim(0,495);ax.set_ylim(49,81);ax.set_xticks([0,100,200,300,400]);ax.set_xlabel('Model parameters (millions)');ax.set_ylabel(r'ImageNet top-1 accuracy (\%)');axstyle(ax);legend(f,hs,ncol=3,y=.91)
 elif q=='Q04':
  f=new(119,67);ax=f.add_axes([.11,.27,.87,.69]);cats=[32,64,128,256,512,1024,2048];x=np.arange(7)
  for j,s in enumerate(d['series']):ax.bar([cats.index(v)+(j-1)*.24 for v in s['x']],s['y'],.225,color=C[j],label=s['name'],zorder=3)
  ax.set_xticks(x,[str(v)for v in cats]);ax.set_ylim(30,70);ax.set_yticks([30,40,50,60,70]);ax.set_xlabel('Projection output dimensionality');ax.set_ylabel(r'Top-1 accuracy (\%)');axstyle(ax);legend(f,*ax.get_legend_handles_labels(),ncol=3,y=.005)
 elif q=='Q05':
  f=new(119,88);ax=f.add_axes([.10,.31,.88,.65]);grouped(ax,[str(x)for x in d['series'][0]['x']],d['series']);ax.set_ylim(50,70.5);ax.set_yticks(np.arange(50,70.1,2.5));ax.set_xlabel('Training epochs');ax.set_ylabel(r'Top-1 accuracy (\%)');legend(f,*ax.get_legend_handles_labels(),ncol=3,y=.005,title='Batch size',labelspacing=.3)
 elif q=='Q06':
  f=new(113,57);ax=f.add_axes([.11,.18,.87,.78]);hs=[]
  for j,s in enumerate(d['series']):
   col=[INK,C[0],C[1]][j];hs.append(line(ax,s,col,marker=['s','o','D'][j]))
   for x,y in zip(s['x'],s['y']):ax.annotate(f'{y:.1f}',(x,y),xytext=(0,6 if j==0 or j==1 and x==256 else -11 if j==2 else -10),textcoords='offset points',ha='center',color=col,fontsize=8)
  ax.set_xscale('log',base=2);ax.set_xlim(170,95000);ax.set_xticks([256,512,1024,4096,16384,65536],['256','512','1,024','4,096','16,384','65,536']);ax.set_ylim(49,62.5);ax.set_xlabel(r'Dictionary size $K$ (log-scale)');ax.set_ylabel(r'ImageNet top-1 accuracy (\%)');axstyle(ax);ax.legend(handles=hs,loc='lower right',borderaxespad=.3,handlelength=1.8,labelspacing=.35)
 elif q=='Q07':
  f=new(119,88);ax=f.add_axes([.115,.20,.86,.65]);cols=dict(zip(['Direct','CoT','ReAct','ReWOO'],[C[1],C[0],C[2],C[3]]))
  for v in d['points']:
   ax.scatter(v['x'],v['y'],s=58 if v['method']=='ReWOO' else 34,marker='o'if v['benchmark']=='Public'else '^',color=cols[v['method']],edgecolor='white',lw=.5,zorder=4)
   offsets={('Direct','Public'):(5,-2),('Direct','Curated'):(5,-2),('CoT','Public'):(5,-9),('CoT','Curated'):(5,5),('ReAct','Public'):(-5,-10),('ReAct','Curated'):(5,-3),('ReWOO','Public'):(5,4),('ReWOO','Curated'):(5,1)}
   dx,dy=offsets[v['method'],v['benchmark']];ax.annotate(v['method'],(v['x'],v['y']),xytext=(dx,dy),textcoords='offset points',ha='right'if dx<0 else'left',color=cols[v['method']],fontsize=8,fontweight='bold' if v['method']=='ReWOO' else 'normal')
  for b in ['Public','Curated']:
   v1=next(v for v in d['points']if v['benchmark']==b and v['method']=='ReAct');v2=next(v for v in d['points']if v['benchmark']==b and v['method']=='ReWOO');ax.annotate('',xy=(v2['x'],v2['y']),xytext=(v1['x'],v1['y']),arrowprops={'arrowstyle':'->','color':cols['ReWOO'],'lw':1.3,'shrinkA':7,'shrinkB':7})
   gain=100*(v2['y']-v1['y']);saving=100*(1-v2['x']/v1['x'])
   position=(2510,.635) if b=='Public' else (2440,.706)
   ax.text(*position,f'+{gain:.1f} pp\n'+f'{saving:.0f}'+r'\% fewer tokens',ha='center',va='center',fontsize=8,color=cols['ReWOO'])
  ax.set_xlim(-200,3900);ax.set_ylim(.49,.735);ax.set_xticks([0,1000,2000,3000]);ax.set_xlabel('Token consumption (lower is better)');ax.set_ylabel('Accuracy (higher is better)');axstyle(ax);legend(f,[Patch(color=co,label=n)for n,co in cols.items()],ncol=4,y=.88);legend(f,[Line2D([],[],ls='',marker=m,color=INK,label=n)for m,n in [('o','Public benchmarks'),('^','Curated benchmark')]],ncol=2,y=.015)
 elif q=='Q08':
  f=new(127,75);ax=f.add_axes([.10,.24,.88,.64]);hs=[line(ax,s,C[j],marker=['o','s'][j],lw=1.7 if j==0 else 1.2)for j,s in enumerate(d['series'])];display_categories=['No extra tools',*d['categories'][1:]];ax.set_xticks(range(7),display_categories,rotation=25,ha='right');ax.set_ylim(36.5,46);ax.set_yticks([37,39,41,43,45]);ax.set_ylabel(r'Accuracy (\%)');axstyle(ax);legend(f,hs,ncol=2,y=.9)
 elif q=='Q09':
  f=new(126,75);ax=f.add_axes([.10,7.92/75,.88,48.84/75]);grouped(ax,d['categories'],d['series'],colors=['#9ba8b2','#c5b9a8',C[2]]);ax.set_ylim(0,.9);ax.set_yticks([0,.2,.4,.6,.8]);ax.set_ylabel('Accuracy');axstyle(ax);legend(f,*ax.get_legend_handles_labels(),ncol=3,y=58.08/75)
  f.text(.5,.97,r'7B planners vs. $25\times$ larger GPT-3.5',ha='center',va='top',fontsize=9,fontweight='bold',color=INK)
  for index in (0,1):
   base=d['series'][1]['y'][index];value=d['series'][2]['y'][index]
   ax.text(index+.13,max(s['y'][index] for s in d['series'])+.035,f'+{100*(value-base):.1f} pp\nvs Alpaca',ha='center',va='bottom',fontsize=8,color=C[2])
 elif q=='Q10':
  f=new(110,75);ax=f.add_axes([.14,.16,.84,.69]);ss=[dict(s,y=[int(round(v))for v in s['y']])for s in d['series']];grouped(ax,d['categories'],ss,annotate=True);ax.set_ylim(0,7500);ax.set_yticks([0,2000,4000,6000]);ax.set_ylabel('Token usage');legend(f,*ax.get_legend_handles_labels(),ncol=3,y=.88)
 elif q=='Q11':
  f=new(174,59);ax1=f.add_axes([.015,.21,.44,.67]);ax1.axis('off');title(ax1,'(a) Score by refinement iteration');rows=[[n]+[f'{v:.1f}'for v in r]for n,r in zip(d['abbreviations'],d['scores'])];tb=ax1.table(cellText=rows,colLabels=['Task',r'$y_0$',r'$y_1$',r'$y_2$',r'$y_3$'],loc='center',cellLoc='center',colWidths=[.27,.18,.18,.18,.18]);tb.auto_set_font_size(False);tb.set_fontsize(10);tb.scale(1,1.0)
  for (r,c),cell in tb.get_celld().items():cell.set_edgecolor(INK);cell.set_linewidth(.6);cell.set_facecolor('white');cell.visible_edges='TB'if r==0 else'B'if r==3 else''
  for r in range(1,4):tb[(r,4)].get_text().set_weight('bold')
  ax2=f.add_axes([.55,.21,.44,.67]);ss=[{'name':d['abbreviations'][i],'y':d['increments'][i]}for i in[0,2,1]];grouped(ax2,[r'$y_0\!\rightarrow\!y_1$',r'$y_1\!\rightarrow\!y_2$',r'$y_2\!\rightarrow\!y_3$'],ss,annotate=True);ax2.set_ylim(0,16);ax2.set_yticks([0,5,10,15]);ax2.set_ylabel('Score increase');title(ax2,'(b) Increment at each step');legend(f,*ax2.get_legend_handles_labels(),ncol=3,y=.015)
 elif q=='Q12':
  f=new(126,96);ax=f.add_axes([.105,.18,.88,.76]);hs=[line(ax,s,C[j],marker='o')for j,s in enumerate(d['series'])]
  for v in d['sampling_range_points']:
   j=0 if v['name']=='k-NN'else 1;ax.plot(v['x'],v['y'],marker='D',ms=5.2,mfc='white',mec=C[j],mew=1,ls='',zorder=5);dx,dy=(4,5)
   if abs(v['x']-.2)<1e-4:dx=-27;dy=7
   elif abs(v['x']-.25)<1e-4:dx=-15;dy=-12 if j==0 else 9
   elif v['sampling_half_range']==.1:dx=5;dy=2
   ax.annotate(r'$\pm '+str(v['sampling_half_range'])+'$',(v['x'],v['y']),xytext=(dx,dy),textcoords='offset points',fontsize=8,color=C[j])
  ax.set_xlim(-.01,.51);ax.set_ylim(65,74.1);ax.set_yticks(range(65,75));ax.set_xticks(np.arange(0,.51,.1));ax.set_xlabel('Prediction ratio');ax.set_ylabel(r'ImageNet top-1 accuracy (\%)');axstyle(ax);legend(f,hs+[Line2D([],[],ls='',marker='D',mfc='white',mec=INK,label='Sampled ratio')],ncol=3,y=.015)
 elif q=='Q13':
  f=new(176,66);axs=f.subplots(1,3);hs=[]
  for k,(ax,panel,lim)in enumerate(zip(axs,['Meaningful variable ratio','Comments per line','Function units'],[.8,.3,4.5])):
   ss=[s for s in d['series']if s['panel']==panel];hs=[line(ax,s,C[j],marker=['s','o'][j])for j,s in enumerate(ss)];ax.set_xlim(-.2,5.2);ax.set_xticks(range(6));ax.set_ylim(0,lim);ax.set_xlabel('Refinement iteration');ax.set_ylabel('Ratio'if k<2 else 'Count');title(ax,f'({chr(97+k)}) '+panel.replace('Meaningful variable','Meaningful variable\n'));axstyle(ax)
  f.subplots_adjust(left=.075,right=.99,bottom=.26,top=.86,wspace=.36);legend(f,hs,ncol=2,y=.015)
 elif q=='Q14':
  f=new(100,67);ax=f.add_axes([.14,.18,.83,.76]);s=d['series'][0];line(ax,s,C[0])
  for x,y in zip(s['x'],s['y']):ax.annotate(f'{y:.2f}'+r'\%',(x,y),xytext=(0,13 if x in (0,1) else 6),textcoords='offset points',ha='center',fontsize=8)
  ax.set_xlim(-.35,4.35);ax.set_ylim(70,80);ax.set_xticks(range(5));ax.set_yticks([70,72,74,76,78,80]);ax.set_xlabel('Refinement iteration');ax.set_ylabel(r'GSM8k accuracy (\%)');axstyle(ax)
 elif q=='Q15':
  f=new(100,73);ax=f.add_axes([.12,.19,.86,.66]);grouped(ax,['Concept','Common\nsense','Overall'],d['series'],annotate=True);ax.set_ylim(0,40);ax.set_ylabel(r'Winning ratio (\%)');legend(f,*ax.get_legend_handles_labels(),ncol=2,y=.88)
 elif q=='Q16':
  f=new(151,63);axs=f.subplots(1,2);hs=[]
  for k,(ax,panel)in enumerate(zip(axs,['ImageNet-1k','ADE20K'])):
   ss=[s for s in d['series']if s['panel']==panel]
   for j,s in enumerate(ss):hs.append(line(ax,s,C[j],marker=['o','s','^'][j],label=s['name'].replace('→',r'$\rightarrow$')))
   ax.set_xticks([224,336,512,640,768]);ax.set_ylim((78,84)if k==0 else (38,47));ax.set_yticks(list(range(78,85))if k==0 else[39,41,43,45,47]);ax.set_ylabel(r'Accuracy (\%)'if k==0 else 'mIoU');ax.set_xlabel('Evaluation resolution');title(ax,f'({chr(97+k)}) '+panel);axstyle(ax)
  f.subplots_adjust(left=.09,right=.99,top=.90,bottom=.27,wspace=.30);legend(f,hs[:3],ncol=3,y=.005,title='Training resolution')
 elif q in ['Q17','Q18']:
  f=new(176,29);cols=[C[0],'#dce5eb']
  for j,tool in enumerate(d['tools']):
   ax=f.add_axes([.17+j*.164,.24,.151,.46])
   for i in range(2):
    called=d['called_percent'][i][j];nc=d['not_called_percent'][i][j];y=1-i;ax.barh(y,called,.46,color=cols[0]);ax.barh(y,nc,.46,left=called,color=cols[1]);ax.text(called+nc/2,y,str(nc),ha='center',va='center',fontsize=8,color=INK)
    if called>=15:ax.text(called/2,y,str(called),ha='center',va='center',color='white',fontsize=8)
    else:ax.annotate(str(called),(called/2,y+.23),xytext=(max(called/2,8),y+.34),textcoords='data',ha='center',va='bottom',fontsize=8,color=C[0],arrowprops={'arrowstyle':'-','lw':.5,'color':C[0]})
   ax.set_xlim(0,100);ax.set_ylim(-.4,1.6);ax.set_xticks([]);ax.set_yticks([1,0],['Chameleon (ChatGPT)','Chameleon (GPT-4)']if j==0 else ['','']);ax.set_title(tool,fontsize=8,pad=7);ax.spines[['top','right','left','bottom']].set_visible(False);ax.tick_params(axis='y',length=0);ax.tick_params(axis='x',length=2,pad=2)
  legend(f,[Patch(color=c,label=n)for c,n in zip(cols,[r'Called (\%)',r'Not called (\%)'])],ncol=2,y=.005)
 elif q=='Q19':
  f=new(149,78);ax=f.add_axes([.09,.17,.90,.68]);grouped(ax,['All','Tool\nplanning','Image','Knowledge','Solution'],d['series'],annotate=True);ax.set_ylim(0,55);ax.set_ylabel('Mistakes among 50 examples');legend(f,*ax.get_legend_handles_labels(),ncol=3,y=.88)
 elif q=='Q20':
  f=new(176,40);a=f.add_axes([.015,.25,.405,.58]);a.axis('off');title(a,'(a) IO and runtime');t=d['table'];rows=[[t['metrics'][i],str(t['Standard'][i]),str(t['FlashAttention'][i])]for i in range(3)];tb=a.table(cellText=rows,colLabels=['Attention','Standard','FlashAttention'],loc='center',cellLoc='center',colWidths=[.40,.24,.36]);tb.auto_set_font_size(False);tb.set_fontsize(9);tb.scale(1,1.0)
  for (r,c),cell in tb.get_celld().items():cell.set_edgecolor(INK);cell.set_linewidth(.45);cell.set_facecolor('white');cell.visible_edges=('B'if r==0 else'')+('R'if c==0 else'')
  b=f.add_axes([.50,.25,.19,.58]);b2=b.twinx();b2.spines['right'].set_visible(True);line(b,d['block_series'][0],C[2]);line(b2,d['block_series'][1],C[0],marker='s');b.set_ylim(0,7);b2.set_ylim(0,9);b.set_ylabel(r'$\bullet$ HBM accesses (GB)',color=C[2]);b2.set_ylabel(r'$\blacksquare$ Forward runtime (ms)',color=C[0]);b.tick_params(axis='y',colors=C[2]);b2.tick_params(axis='y',colors=C[0]);b.set_xticks([64,128,256,512],['64','128','256','512'],rotation=25);b.set_xlabel('Block size',labelpad=1);title(b,'(b) Block size');axstyle(b)
  c=f.add_axes([.815,.25,.18,.58]);line(c,d['sparsity_series'],C[0],marker=None);c.axhline(d['dense_runtime_ms'],color=C[3],ls='--');c.set_ylim(0,210);c.set_xlim(5,95);c.set_xticks([10,50,90]);c.set_xlabel(r'Nonzero blocks (\%)');c.set_ylabel('Fwd + Bwd (ms)');title(c,'(c) Sparsity');axstyle(c);c.text(.03,.85,'Dense FlashAttention',transform=c.transAxes,color=C[3],fontsize=8,va='top');c.text(.97,.06,'Block-sparse\nFlashAttention',transform=c.transAxes,color=C[0],fontsize=8,ha='right',va='bottom')
 elif q=='Q21':
  f=new(176,54);axs=f.subplots(1,2);styles={'PyTorch':(C[0],'-'),'Megatron':(C[1],'-'),'Linformer':(C[5],'-'),'OpenAI Sparse':('#5b9eab','--'),'Block-sparse FlashAttention':(C[2],'--'),'FlashAttention':(INK,':')};hs=[]
  for k,(ax,panel)in enumerate(zip(axs,['Runtime','Memory'])):
   for s in d['series']:
    if s['panel']!=panel:continue
    col,ls=styles[s['name']];hs.append(line(ax,s,col,marker={'PyTorch':'o','Megatron':'s','Linformer':'^'}.get(s['name']),ls=ls,lw=1.8 if 'FlashAttention'in s['name']else 1.2))
    if panel=='Memory' and s['name']=='OpenAI Sparse':hs[-1].set_linestyle((1.72,(3.7,1.6)))
    if panel=='Memory' and s['name'] in ('PyTorch','Megatron','Linformer'):
     hs[-1].set_markevery([i for i,x in enumerate(s['x'])if x>=8192]if s['name']=='Linformer'else [len(s['x'])-1])
   if k==0:
    ax.set_xscale('log',base=2);ax.set_yscale('log');ax.set_xlim(110,9500);ax.set_ylim(.3,210);ax.set_xticks([128,256,512,1024,2048,4096,8192],['128','256','512','1K','2K','4K','8K']);ax.set_yticks([1,10,100],['1','10','100']);ax.set_ylabel('Runtime (ms)')
    for point in d['crossover_annotations']:ax.plot(point['x'],point['y'],marker='o',mfc='none',mec='#bd514f',ms=7,ls='',mew=1)
    ax.annotate('Crossovers',xy=(d['crossover_annotations'][0]['x'],d['crossover_annotations'][0]['y']),xytext=(300,60),arrowprops={'arrowstyle':'-','lw':.6,'color':'#bd514f'},fontsize=8,color='#bd514f');ax.annotate('',xy=(d['crossover_annotations'][1]['x'],d['crossover_annotations'][1]['y']),xytext=(700,65),arrowprops={'arrowstyle':'-','lw':.6,'color':'#bd514f'})
   else:
    ax.set_xlim(0,68000);ax.set_ylim(-1,28);ax.set_xticks([256,8192,16384,32768,65536],['256','8K','16K','32K','64K']);ax.set_ylabel('Memory footprint (GB)')
    mem={s['name']:dict(zip(s['x'],s['y']))for s in d['series']if s['panel']=='Memory'}
    ratio=lambda series,x:round(mem[series][x]/mem['FlashAttention'][x])
    ax.text(6100,26.8,'PyTorch / FlashAttention\n'+str(ratio('PyTorch',4096))+'x at 4K',ha='left',va='top',fontsize=8.5,color=INK,fontweight='bold',bbox=dict(facecolor='white',edgecolor='none',pad=0.8))
    ax.annotate('',xy=(65536,mem['FlashAttention'][65536]),xytext=(65536,mem['Linformer'][65536]),arrowprops={'arrowstyle':'->','color':INK,'lw':1,'shrinkA':2,'shrinkB':0})
    ax.text(63500,18.4,str(ratio('Linformer',65536))+'x',ha='right',va='center',fontweight='bold')
   ax.set_xlabel('Sequence length',labelpad=2);title(ax,f'({chr(97+k)}) Attention '+panel.lower());axstyle(ax)
  f.subplots_adjust(left=.09,right=.99,top=.86,bottom=.33,wspace=.30);legend(f,hs[:6],ncol=3,y=.005,labelspacing=.2)
 elif q=='Q22':
  f=new(124,85);ax=f.add_axes([.12,.25,.86,.71]);hs=[]
  # Fig. 4 has three printed anchors. Section E.2 fixes the fourth at 400k.
  # Preserve every PDF vertex and the original calibration trace in data.json.
  ends=[s['x'][-1] for s in d['series']]
  assert max(ends)-min(ends)<.01 and min(ends)>300000
  for j,s in enumerate(d['series']):
   xs=[x if x<=300000 else 300000+(x-300000)*100000/(ends[j]-300000) for x in s['x']]
   assert len(xs)==len(s['y']) and abs(xs[-1]-400000)<.01
   hs.append(line(ax,dict(s,x=xs),C[j],marker=None,ls=['-','--','-','--'][j],lw=1.15))
   hs[-1].get_path().should_simplify=False
  ax.set_xlim(0,405000);ax.set_ylim(10,30);ax.set_yticks([10,15,20,25,30]);ax.set_xticks([0,100000,200000,300000,400000],['0','100k','200k','300k','400k']);ax.set_xlabel('Training steps');ax.set_ylabel('Validation perplexity');axstyle(ax);legend(f,hs,ncol=2,y=.015)
  for size,label in [('small','Small'),('medium','Medium')]:
   terminal=max(s['y'][-1] for s in d['series'] if 'GPT-2-'+size in s['name'])
   ax.text(395000,terminal+.70,label,ha='right',va='bottom',fontsize=8,color=INK,bbox={'facecolor':'white','edgecolor':'none','pad':.20})
 elif q=='Q23':
  f=new(175,58);axs=f.subplots(1,2);names=['Fine-tune','PrefixEmbed','PrefixLayer','LoRA'];markers=['o','+','*','v'];hs=[]
  for k,(ax,panel)in enumerate(zip(axs,['WikiSQL','MultiNLI matched'])):
   for s in d['source_fitted_guides']:
    if s['panel']==panel:ax.plot(s['x'],s['y'],ls='--',color=C[names.index(s['name'])],lw=1)
   for s in d['series']:
    if s['panel']==panel:
     j=names.index(s['name']);hs.append(ax.plot(s['x'],s['y'],ls='',marker=markers[j],ms=5.2 if j==2 else 4.5,color=C[j],label=s['name'])[0])
   ax.set_xlim(5.4,11.6);ax.set_xticks(range(6,12));ax.set_ylim((.53,.79)if k==0 else (.835,.93));ax.set_xlabel(r'$\log_{10}$ trainable parameters');ax.set_ylabel('Validation accuracy');title(ax,f'({chr(97+k)}) '+panel);axstyle(ax)
  f.subplots_adjust(left=.09,right=.99,bottom=.20,top=.89,wspace=.31);axs[0].legend(handles=hs[:4],loc='lower right',title='Method',borderaxespad=.25,handlelength=1.5,labelspacing=.2,borderpad=.35,frameon=True,facecolor='white',framealpha=.95,edgecolor='#bac5cb',fancybox=False)
 elif q=='Q24':
  f=new(116,78);ax=f.add_axes([.11,.25,.87,.64])
  for p in d['points']:ax.scatter(p['category']+p['x_jitter'],p['rougeL'],s=20,color=C[0]if p['bits']==4 else C[1],edgecolor='white',lw=.35,zorder=4)
  ax.set_xticks(range(5),['QLoRA-All','QLoRA-FFN','QLoRA-Attention','Alpaca (ours)','Stanford-Alpaca'],rotation=32,ha='right');ax.set_xlim(-.5,4.5);ax.set_ylim(59.4,65);ax.set_ylabel('ROUGE-L');axstyle(ax);legend(f,[Line2D([],[],ls='',marker='o',color=C[j],label=n)for j,n in enumerate(['4-bit','16-bit'])],ncol=2,y=.90)
 elif q=='Q25':
  f=new(110,79);ax=f.add_axes([.14,.26,.83,.70]);hs=[line(ax,s,C[j],marker=['o','s','^'][j])for j,s in enumerate(d['series'])];ax.set_xscale('log');ax.set_xlim(1e10,3.5e11);ax.set_ylim(.595,.68);ax.set_xticks([1e10,1e11],[r'$10^{10}$',r'$10^{11}$']);ax.xaxis.set_minor_formatter(NullFormatter());ax.set_xlabel('Total model bits');ax.set_ylabel('Mean zero-shot accuracy');ax.text(.02,.97,'4-bit LLaMA',ha='left',va='top',transform=ax.transAxes,fontsize=8);axstyle(ax);legend(f,hs,ncol=3,y=.015)
 elif q=='Q26':
  f=new(104,72);ax=f.add_axes([.14,.18,.84,.74])
  for p in d['points']:ax.scatter(d['ranks'].index(p['rank'])+p['x_jitter'],p['rougeL'],s=15,color=C[0],edgecolor='white',lw=.25,alpha=.9,zorder=4)
  ax.set_xticks(range(4),[str(r)for r in d['ranks']]);ax.set_ylim(63.9,65.1);ax.set_xlim(-.5,3.5);ax.set_xlabel(r'LoRA rank $r$');ax.set_ylabel('ROUGE-L');ax.text(.99,1.04,'4-bit LLaMA 7B',ha='right',va='bottom',transform=ax.transAxes,fontsize=8);axstyle(ax)
 elif q=='Q27':
  f=new(139,105);ax=f.add_axes([.10,.16,.89,.67]);cols=[C[0],'#ba5557','#d9ad35',C[2],'#d17922'];x=np.arange(4);bottom=np.zeros(4);hs=[]
  for j,n in enumerate(d['components']):
   vals=[v['fractions'][j]*100 for v in d['models']]
   # Redundant patterns keep adapter and optimizer identity in grayscale.
   hatch={1:'///',3:'\\\\'}.get(j)
   hs.append(ax.bar(x,vals,.62,bottom=bottom,color=cols[j],label=n,zorder=3,hatch=hatch,edgecolor='white' if hatch else cols[j],linewidth=.45 if hatch else 0))
   bottom+=vals
  for j,m in enumerate(d['models']):
   ff=np.array(m['fractions'])*100;lab=m['printed_MB_labels'];ax.text(j,ff[0]*.70,str(lab['Model']),ha='center',va='center',color='white',fontsize=8.4);ax.text(j,sum(ff[:3])+ff[3]/2,str(lab['Optimizer']),ha='center',va='center',color='white',fontsize=8,bbox=dict(boxstyle='square,pad=.08',facecolor=cols[3],edgecolor='none'));yy=ff[0]+ff[1]/2;ax.annotate(f"{lab['Adapters']:g}",(j+.30,yy),xytext=(j+.37,yy),ha='left',va='center',fontsize=8,color=cols[1],arrowprops={'arrowstyle':'-','color':cols[1],'lw':.55})
  ax.set_ylim(0,101);ax.set_xlim(-.55,3.85);ax.set_yticks([0,25,50,75,100],['0','25','50','75','100']);ax.set_xticks(x,[m['model']+'\n('+f"{m['total_GB_label']:.1f}"+' GB)'for m in d['models']]);ax.set_ylabel(r'Share of total memory (\%)');ax.set_xlabel('LLaMA model size');axstyle(ax);legend(f,hs,ncol=3,y=.86,title='Memory components; numeric labels are MB')
 elif q=='Q28':
  f=new(134,89);ax=f.add_axes([.10,.29,.88,.67]);hs=[]
  for j,s in enumerate(d['series']):hs.append(line(ax,s,[C[1],'#559da9',C[2],C[0],C[3],'#ac424b'][j],marker=['p','v','^','s','D','o'][j],lw=1.65 if j==5 else 1.05))
  ax.set_xlim(0,1050);ax.set_ylim(68,79);ax.set_xticks([0,200,400,600,800,1000]);ax.set_yticks([68,70,72,74,76,78]);ax.set_xlabel('Training epochs');ax.set_ylabel(r'ImageNet linear-probe top-1 (\%)');axstyle(ax);legend(f,hs,ncol=3,y=.015)
 else:raise ValueError(q)
 return f

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def _build(case,figure_factory=None,renderer_source=None):
 case=Path(case).resolve();q=case.name;d=json.loads((case/'data.json').read_text(encoding='utf-8'));f=(figure_factory or make)(q,d)
 with tempfile.TemporaryDirectory(prefix='realq_')as td:
  out=Path(td)/'figure';record=ps.compile_pgf(f,out)
  for p in out.iterdir():
   if p.is_file():shutil.copy2(p,case/p.name)
 shutil.copy2(case/'figure_300dpi.png',case/'figure.png')
 with fitz.open(case/'figure.pdf') as doc:
  (case/'figure.svg').write_text(doc[0].get_svg_image(text_as_path=True),encoding='utf-8')
  embedded_fonts=[]
  for font in doc[0].get_fonts(full=True):
   name,ext,kind,data=doc.extract_font(font[0]);embedded_fonts.append({'name':name,'extension':ext,'kind':kind,'embedded_bytes':len(data)})
  if any(not f['embedded_bytes'] or f['kind']=='Type3' for f in embedded_fonts):raise RuntimeError('Figure requires embedded scalable fonts.')
 record.update(status='figure_built_paper_pending',quality_status='candidate_pending_visual_comparison',built_at_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),inputs={n:sha(case/n)for n in['data.json','extraction.json','sources.json','body.tex','caption.tex']},renderer_sha256=sha(renderer_source or __file__),base_renderer_sha256=sha(__file__),shared_inputs={p.name:sha(p)for p in font_root.iterdir()if p.suffix in['.py','.tex']},input_font_authority=str(font_root.name),full_original_figure=True,source_kind='original_figure',reproduction_method='Replot source numbers with editable Matplotlib/PGF and native pdfLaTeX text; no original screenshot embedded.')
 record['embedded_fonts']=embedded_fonts;record['outputs']={n:sha(case/n)for n in['figure.pdf','figure.svg','figure.png','figure.pgf','figure.tex']};(case/'build_report.json').write_text(json.dumps(record,indent=2), encoding='utf-8');(case/'build.json').unlink(missing_ok=True)
 if (case/'caption.tex').exists()and(case/'body.tex').exists():
  heading=json.loads((case/'sources.json').read_text(encoding='utf-8'))['short_title'];tex=r'\documentclass[10pt]{article}'+'\n'+r'\usepackage[a4paper,margin=16mm]{geometry}'+'\n'+ps.PREAMBLE+'\n'+r'\usepackage{pgf,graphicx,caption,hyperref}'+'\n'+r'\hypersetup{colorlinks=true,urlcolor=blue}\pagestyle{empty}\setlength{\parindent}{0pt}\setlength{\parskip}{6pt}\begin{document}'+'\n'+r'{\large\bfseries '+q+' -- '+heading.replace('&',r'\&')+r'}\par'+'\n'+r'\input{body.tex}'+'\n'+r'\begin{center}\input{figure.pgf}\captionof{figure}{'+(case/'caption.tex').read_text(encoding='utf-8').strip()+r'}\label{fig:'+q+r'}\end{center}'+'\n'+r'\end{document}'+'\n';(case/'paper.tex').write_text(tex, encoding='utf-8');
  for pass_number in range(2):
   r=subprocess.run(ps.tex_command(ps.TEX_ENGINE,'paper.tex'),cwd=case,capture_output=True,text=True,encoding='utf-8',errors='replace')
   if r.returncode:raise RuntimeError(r.stdout[-2500:])
  (case/'paper_compile.stdout.txt').write_text(r.stdout, encoding='utf-8')
  if r.returncode:raise RuntimeError(r.stdout[-2500:])
  pl=(case/'paper.log').read_text(encoding='utf-8',errors='replace')
  defects=[t for t in ['Missing character:','Overfull \\hbox','Overfull \\vbox','LaTeX Font Warning:','There were undefined references','Reference `']if t in pl]
  if defects:raise RuntimeError('Paper compilation defects: '+', '.join(defects))
  doc=fitz.open(case/'paper.pdf');record['paper_compile']={'success':True,'overfull_boxes':'Overfull \\hbox'in pl or 'Overfull \\vbox'in pl,'missing_glyphs':'Missing character:'in pl,'native_placement':'input figure.pgf with no resize/scalebox','pages':len(doc)};doc[0].get_pixmap(matrix=fitz.Matrix(96/72,96/72),alpha=False).save(case/'paper_96dpi.png');record['outputs']['paper.pdf']=sha(case/'paper.pdf');record['outputs']['paper_96dpi.png']=sha(case/'paper_96dpi.png');(case/'build_report.json').write_text(json.dumps(record,indent=2), encoding='utf-8')
 print(q,'built',record['physical_size_mm'],flush=True)
def build(case,figure_factory=None,renderer_source=None):
 case=Path(case).resolve();report_path=case/'build_report.json';started=datetime.datetime.now(datetime.timezone.utc).isoformat()
 report_path.write_text(json.dumps({'status':'build_in_progress','started_at_utc':started,'quality_status':'candidate_pending_visual_comparison'},indent=2),encoding='utf-8')
 try:
  _build(case,figure_factory=figure_factory,renderer_source=renderer_source)
 except Exception as error:
  record=json.loads(report_path.read_text(encoding='utf-8'))
  failed_stage='paper' if record.get('status')=='figure_built_paper_pending' else 'figure'
  record.update(status='build_failed',exit_code=1,started_at_utc=started,completed_at_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),failed_stage=failed_stage,error={'type':type(error).__name__,'message':str(error)})
  if failed_stage=='paper':record['paper_compile']={'success':False,'error':str(error)}
  report_path.write_text(json.dumps(record,indent=2),encoding='utf-8')
  raise
 record=json.loads(report_path.read_text(encoding='utf-8'))
 record.update(status='build_success_candidate',exit_code=0,started_at_utc=started,completed_at_utc=datetime.datetime.now(datetime.timezone.utc).isoformat())
 report_path.write_text(json.dumps(record,indent=2),encoding='utf-8')

if __name__=='__main__':
 failures=[]
 for q in OPTIONS.cases or [f'Q{i:02}'for i in range(1,29)]:
  try:build(Path(q)if Path(q).is_dir()else HERE/q if (HERE/q).is_dir()else HERE/'cases'/q)
  except Exception as e:print(q,'BUILD ERROR',str(e)[-1800:],flush=True);failures.append(q)
 if failures:raise SystemExit('Build errors: '+', '.join(failures))
