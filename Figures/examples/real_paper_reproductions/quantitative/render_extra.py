"""Complete original quantitative figures Q29–Q40; shared offline TeX backend."""
from pathlib import Path
import render as base
from matplotlib.patches import Patch
from matplotlib.lines import Line2D
import numpy as np

def make(q,d):
 if q=='Q29':
  f=base.new(176,64);axs=[]
  for k,p in enumerate(d['panels']):
   ax=f.add_axes([.065+k*.232,.20,.205,.63]);axs.append(ax);bins=p['bins'];left=np.array([b['left']for b in bins]);width=np.array([b['right']-b['left']for b in bins]);acc=[b['accuracy']for b in bins]
   ax.bar(left,acc,width,align='edge',color=base.C[0],edgecolor='white',linewidth=.35,zorder=3)
   for b in bins:ax.bar(b['left'],b['gap_high']-b['gap_low'],b['right']-b['left'],bottom=b['gap_low'],align='edge',facecolor='#f5d5cd',edgecolor='#b24d43',linewidth=.5,hatch='///',alpha=.7,zorder=4)
   ax.plot([0,1],[0,1],color='#66747c',linestyle='--',linewidth=.9,zorder=5);ax.set_xlim(0,1);ax.set_ylim(0,1);ax.set_xticks(np.arange(0,1.01,.2));ax.set_yticks(np.arange(0,1.01,.2));ax.tick_params(labelleft=k==0,pad=2,length=2);ax.set_title(['(a) Uncalibrated','(b) Temperature','(c) Histogram','(d) Isotonic'][k],fontsize=9,loc='left',pad=5,fontweight='bold');base.axstyle(ax)
   if k==0:ax.set_ylabel('Accuracy')
   ax.legend(handles=[Patch(facecolor=base.C[0],label='Accuracy'),Patch(facecolor='#f5d5cd',edgecolor='#b24d43',hatch='///',label='Gap')],loc='upper left',fontsize=8,handlelength=1.3,borderaxespad=.2,labelspacing=.15)
   ax.text(.96,.045,f"ECE {p['ece_percent']:.2f}"+r'\%',ha='right',va='bottom',transform=ax.transAxes,fontsize=8.4,bbox={'facecolor':'white','edgecolor':'none','alpha':.9,'pad':1.5})
  f.text(.53,.045,'Confidence',ha='center',va='bottom',fontsize=8.4);f.text(.53,.97,'CIFAR-100 / ResNet-110 (stochastic depth)',ha='center',va='top',fontsize=9)
  return f
 if q=='Q30':
  f=base.new(140,108);ax=f.add_axes([.095,.105,.88,.875]);base.axstyle(ax)
  for k,g in enumerate(d['guide_paths']):
   a=np.array(g['xy']);ax.plot(a[:,0],a[:,1],color=['#8a9299',base.C[0],base.C[1]][k],ls=[':', '--','-'][k],lw=[1.1,1.1,1.4][k],zorder=2)
  for p in d['points']:ax.plot(p['parameters_millions'],p['top1_percent'],marker='s'if p['family']=='EfficientNet'else'o',ms=3.1,color=base.C[1]if p['family']=='EfficientNet'else'#263744',ls='none',zorder=4)
  for a in d['direct_annotations']:
   x,y=a['xy'];txt=a['text']
   # Keep measured points and guides. Only the text gets optical offsets.
   if txt=='B0':x,y=0.92,76.49
   elif txt=='AmoebaNet-A':y+=.035
   elif txt=='AmoebaNet-C':x,y=x+.35,y-.12
   elif txt in ('EfficientNet-B7','ResNet-152'):x+=.8
   else:x,y=x+2.0,y-.045
   ax.text(x,y,txt,fontsize=8.3,ha='left',va='top',zorder=5)
  ax.set_xlim(0,180);ax.set_ylim(72.74,85);ax.set_xticks(np.arange(0,181,20));ax.set_yticks(np.arange(74,85,2));ax.set_xlabel('Number of parameters (millions)');ax.set_ylabel(r'ImageNet top-1 accuracy (\%)')
  ax.grid(False);tab=ax.table(cellText=[[n,f'{a:.1f}'+r'\%',f'{v:g}M']for n,a,v in d['comparison_table']],colLabels=['Model','Top-1','Params'],colWidths=[.56,.23,.21],bbox=[.44,.055,.55,.33],cellLoc='right',zorder=6);tab.auto_set_font_size(False);tab.set_fontsize(8)
  for (r,c),cell in tab.get_celld().items():
   cell.set_facecolor('white');cell.set_edgecolor('#9ba7af');cell.set_linewidth(.35);cell.visible_edges='B'if r in [0,2,4,7,9]else'';cell.PAD=.025
   if c==0:cell.get_text().set_ha('left')
   if r==0 or r>0 and d['comparison_table'][r-1][0].startswith('EfficientNet'):cell.get_text().set_fontweight('bold')
  ax.text(.45,.015,'GPipe is outside the plotted parameter range.',transform=ax.transAxes,ha='left',va='bottom',fontsize=7.7)
  return f
 if q=='Q31':
  f=base.new(176,54);a=f.add_axes([.06,.24,.25,.64]);b=f.add_axes([.40,.24,.265,.64]);c=f.add_axes([.735,.24,.25,.64])
  for k,s in enumerate(d['accuracy']):
   v=np.array(s['xy']);a.plot(v[:,0]/1000,v[:,1],color=['#263744',base.C[0]][k],ls=['--','-'][k],lw=1.15,label=s['label'])
  a.set_xlim(np.array(d['accuracy_xlim'])/1000);a.set_ylim(.7,1);a.set_xticks([10,20,30,40,50]);a.set_yticks([.7,.8,.9,1]);a.set_xlabel('Training steps (thousands)');a.set_ylabel('Test accuracy');a.set_title('(a) MNIST accuracy',loc='left',fontsize=9,fontweight='bold',pad=5);a.legend(loc='lower right',fontsize=8,handlelength=1.5,borderaxespad=.25,labelspacing=.2)
  for k,(ax,p)in enumerate(zip([b,c],d['activation_panels'])):
   for j,s in enumerate(p['series']):
    v=np.array(s['xy']);ax.plot(v[:,0],v[:,1],color='#263744',ls=['--','-',':'][j],lw=[.75,1,.9][j])
   ax.set_xlim(0,1);ax.set_ylim(-2.5,2.5);ax.set_xticks([]);ax.set_yticks([-2,0,2]);ax.set_title(['(b) Without BN','(c) With BN'][k],loc='left',fontsize=9,fontweight='bold',pad=5)
  b.set_ylabel('Sigmoid input');f.text(.69,.13,'Training progress',ha='center',va='center',fontsize=8.3)
  f.legend(handles=[Line2D([],[],color='#263744',ls=ls,lw=.9,label=txt)for ls,txt in [('--','15th'),('-','50th'),(':','85th percentile')]],loc='lower center',bbox_to_anchor=(.69,-.01),ncol=3,fontsize=8,handlelength=1.4,columnspacing=1,borderpad=0)
  for ax in [a,b,c]:base.axstyle(ax)
  return f
 if q=='Q32':
  f=base.new(176,85);colors=[base.C[0],base.C[0],base.C[1],base.C[1],base.C[2],base.C[2]];styles=['-', '--','-', '--','-', '--'];markers=['o','o','s','s','^','^']
  for k,p in enumerate(d['panels']):
   ax=f.add_axes([.065+k*.505,.17,.415,.75]);base.axstyle(ax)
   for j,s in enumerate(p['series']):
    a=np.array(s['xy']);ax.plot(a[:,0],a[:,1],color=colors[j],ls=styles[j],lw=1.05,label=s['label'],marker=markers[j],markersize=(3.8 if j<2 else 2.4),markerfacecolor='none',markeredgewidth=.75,markevery=([1,2] if k==0 else (4,8)))
   ax.set_xlim(p['xlim']);ax.set_yscale(p['yscale']);ax.set_ylim(p['ylim'])
   if k==1:
    from matplotlib.ticker import NullFormatter
    ax.set_yticks([10.**j for j in range(-4,3)]);ax.set_yticklabels([r'$10^{'+str(j)+'}$'for j in range(-4,3)]);ax.yaxis.set_minor_formatter(NullFormatter())
   ax.set_xticks(np.arange(0,3.1,.5)if k==0 else np.arange(0,46,5));ax.set_ylabel('Training cost');ax.set_xlabel('Epochs');ax.set_title(['(a) CIFAR-10: first three epochs','(b) CIFAR-10: full training'][k],loc='left',fontsize=9,fontweight='bold',pad=5);ax.legend(loc='upper right',fontsize=7.9,handlelength=1.9,borderaxespad=.3,labelspacing=.25,frameon=True,facecolor='white',edgecolor='#afbac1',framealpha=1)
  return f
 if q=='Q33':
  from matplotlib.ticker import NullFormatter,FixedLocator
  f=base.new(92,61);ax=f.add_axes([.13,.195,.845,.775]);base.axstyle(ax);ax.set_xscale('log');ax.set_yscale('log')
  for j,s in enumerate(d['series']):
   a=np.array(s['xy']);ax.plot(a[:,0],a[:,1],color=['#202c35','#202c35',base.C[0],base.C[1]][j],lw=[.95,.95,1.05,1.05][j],ls=['-','-','--',':'][j],zorder=3 if j<2 else 2)
  ax.set_xlim(d['xlim']);ax.set_ylim(d['ylim']);ax.set_xticks([10.**j for j in [-8,-6,-4,-2,0]]);ax.set_xticklabels([r'$10^{'+str(j)+'}$'for j in [-8,-6,-4,-2,0]]);ax.set_yticks([2,3,4,5,6,7]);ax.set_yticklabels(['2','3','4','5','6','7']);ax.xaxis.set_minor_formatter(NullFormatter());ax.xaxis.set_minor_locator(FixedLocator([]));ax.yaxis.set_minor_formatter(NullFormatter());ax.yaxis.set_minor_locator(FixedLocator([]));ax.grid(False);ax.set_xlabel('Compute (PF-days), non-embedding',labelpad=3);ax.set_ylabel('Test loss',labelpad=4)
  ax.legend(handles=[Line2D([],[],color=base.C[0],ls='--',lw=1.05,label=r'$L=\bigl(C_{\min}/(2.3\!\times\!10^8)\bigr)^{-0.050}$'),Line2D([],[],color=base.C[1],ls=':',lw=1.05,label=r'$L=\bigl(C/(2.0\!\times\!10^7)\bigr)^{-0.057}$')],loc='upper right',fontsize=8,handlelength=1.7,borderaxespad=.3,labelspacing=.3,frameon=True,facecolor='white',edgecolor='#bdc6cc',framealpha=1)
  return f
 if q=='Q34':
  from matplotlib.ticker import FixedLocator,NullFormatter
  f=base.new(92,52);ax=f.add_axes([.14,.22,.825,.74]);base.axstyle(ax);r=d['rows'];x=[v['batch_size']for v in r];ax.set_xscale('log',base=2);ax.fill_between(x,[v['band_lower_percent']for v in r],[v['band_upper_percent']for v in r],facecolor=base.C[0],alpha=.23,zorder=2);ax.plot(x,[v['mean_error_percent']for v in r],color=base.C[0],lw=1.3,marker='o',ms=2.7,zorder=3,clip_on=False)
  ax.set_xlim(64,65536);ax.set_ylim(d['ylim']);ax.set_xticks(x);ax.set_xticklabels(['64','128','256','512','1k','2k','4k','8k','16k','32k','64k'],fontsize=7.7);ax.xaxis.set_minor_locator(FixedLocator([]));ax.xaxis.set_minor_formatter(NullFormatter());ax.set_yticks([20,25,30,35,40]);ax.set_xlabel('Minibatch size',labelpad=4);ax.set_ylabel(r'ImageNet top-1 error (\%)',labelpad=3);ax.grid(True,axis='both',color='#e4e8eb',linewidth=.4,zorder=0)
  return f
 if q=='Q35':
  from matplotlib.path import Path as MplPath
  from matplotlib.patches import PathPatch
  f=base.new(124,60);ax=f.add_axes([.11,.19,.87,.73]);base.axstyle(ax)
  for a in d['arrows']:
   verts=[];codes=[]
   for cmd in a['commands']:
    if not verts:verts.append(cmd[1]);codes.append(MplPath.MOVETO)
    if cmd[0]=='l':verts.append(cmd[2]);codes.append(MplPath.LINETO)
    else:verts.extend(cmd[2:]);codes.extend([MplPath.CURVE4]*3)
   verts.append(verts[0]);codes.append(MplPath.CLOSEPOLY);ax.add_patch(PathPatch(MplPath(verts,codes),facecolor=base.C[0],edgecolor='#263744',linewidth=.45,zorder=2))
  for k,p in enumerate(d['points']):ax.plot(p['latency_ms'],p['top1_percent'],'o',color=base.C[k%len(base.C)],ms=4.2,mec='#263744',mew=.3,zorder=4)
  for a in d['annotations']:
   x,y=a['xy'];ha='left'
   if a['text']=='+SE/4:75.5':x,y,ha=70.9,75.52,'right'
   elif a['text']=='+Netadapt:75.2':x,y,ha=60.2,75.15,'center'
   elif a['text']=='MnasNet:75.2':x=72.3
   elif a['text']=='+compact:75.2':x=49.85
   ax.text(x,y,a['text'],ha=ha,va='top',fontsize=8.2,zorder=5)
  ax.set_xlim(d['xlim']);ax.set_ylim(d['ylim']);ax.set_xticks(np.arange(50,81,5));ax.set_yticks(np.arange(75,76.41,.2));ax.set_xlabel('Pixel 1 latency (ms)',labelpad=3);ax.set_ylabel(r'ImageNet top-1 accuracy (\%)',labelpad=3);ax.grid(True,axis='both',ls=':',color='#cbd2d7',lw=.5);ax.set_title('Progression of MobileNetV3 development',fontsize=9,pad=4)
  return f
 if q=='Q36':
  f=base.new(176,60);a=f.add_axes([.07,.24,.415,.69]);b=f.add_axes([.565,.24,.415,.69]);l=d['left'];r=d['right']
  for seg in l['construction_lines']:
   v=np.array(seg);a.plot(v[:,0],v[:,1],color='#be6c61',ls='--',lw=.45,alpha=.65,zorder=1)
  for key,col,ls in [('cdf',base.C[0],'-'),('scaled_pdf','#c98b77','-')]:
   v=np.array(l[key]);a.plot(v[:,0],v[:,1],color=col,ls=ls,lw=1.05,zorder=2)
  for k,g in enumerate(l['centroids']):
   v=np.array(g['xy']);a.plot(v[:,0],v[:,1],ls='',marker=['o','^','s'][k],color=[base.C[0],base.C[1],base.C[3]][k],ms=2.6,mec='#263744',mew=.25,zorder=4)
  a.axhline(0,color='#95a2aa',lw=.5);a.set_xlim(l['xlim']);a.set_ylim(l['ylim']);a.set_xticks([-.1,-.05,0,.05,.1]);a.set_yticks(np.arange(0,1.01,.2));a.set_xlabel('Weight value');a.set_ylabel('Cumulative probability');a.set_title('(a) Centroid initialization',loc='left',fontsize=9,fontweight='bold',pad=5)
  v=np.array(r['density_polygon']);b.fill(v[:,0],v[:,1],color=base.C[0],alpha=.75,lw=.25,zorder=2)
  for k,g in enumerate(r['centroids']):
   v=np.array(g['xy']);b.plot(v[:,0],v[:,1],ls='',marker=['x','D'][k],color=[base.C[2],base.C[1]][k],ms=3,mew=.6,zorder=4)
  b.set_xlim(r['xlim']);b.set_ylim(r['ylim']);b.set_xticks([-.04,-.02,0,.02,.04,.06]);b.set_yticks([0,5000,10000,15000,20000]);b.set_yticklabels(['0','5,000','10,000','15,000','20,000']);b.set_xlabel('Weight value');b.set_ylabel('Density');b.set_title('(b) Trained codebook',loc='left',fontsize=9,fontweight='bold',pad=5)
  for ax in [a,b]:base.axstyle(ax);ax.grid(False);ax.tick_params(pad=2,length=2)
  handles=[Line2D([],[],color=base.C[0],lw=1.05,label='CDF'),Line2D([],[],color='#c98b77',lw=1.05,label='Scaled PDF')]+[Line2D([],[],ls='',marker=m,color=c,ms=3,label=t)for m,c,t in [('o',base.C[0],'Density init.'),('^',base.C[1],'Linear init.'),('s',base.C[3],'Random init.'),('x',base.C[2],'Linear codebook'),('D',base.C[1],'Trained codebook')]]
  f.legend(handles=handles,ncol=7,loc='lower center',bbox_to_anchor=(.51,.015),fontsize=7.8,handlelength=1.1,handletextpad=.35,columnspacing=.7,borderpad=0)
  return f
 if q=='Q37':
  f=base.new(98,67);ax=f.add_axes([.13,.19,.825,.78]);base.axstyle(ax)
  for cycle in d['cycles']:
   v=np.array(cycle['xy']);ax.plot(v[:,0],v[:,1],color=base.C[0],lw=1.35,zorder=3)
  for x in d['restart_epochs']:ax.plot([x,x],[0,1],color=base.C[0],lw=1.05,zorder=3)
  ax.set_xlim(0,1500);ax.set_ylim(0,1.02);ax.set_xticks(np.arange(0,1501,300));ax.set_yticks(np.arange(0,1.01,.2));ax.set_xlabel('Epochs',labelpad=4);ax.set_ylabel(r'Learning-rate multiplier $\eta$',labelpad=4);ax.grid(True,color='#dce3e8',lw=.45)
  ax.text(.98,.96,r'$T_0=100,\ T_{\mathrm{mult}}=2$',transform=ax.transAxes,ha='right',va='top',fontsize=8.4)
  return f
 if q=='Q38':
  from matplotlib.ticker import NullFormatter
  f=base.new(176,54);ax=f.add_axes([.075,.23,.915,.60]);base.axstyle(ax);x=np.arange(7);w=.13
  colors=['#b4bcc4','#3c5365','#e8bd8c','#a95616','#9bcfc0','#237660'];handles=[]
  labels=['CPU dense','CPU pruned','Titan X dense','Titan X pruned','TK1 dense','TK1 pruned']
  for j,s in enumerate(d['series']):
   v=np.array(s['speedup_vs_dense_cpu']);xx=x+(j-2.5)*w;h=ax.bar(xx,v-1,w*.93,bottom=1,color=colors[j],edgecolor='#34434d',linewidth=.3,hatch='///'if j%2==0 else None,label=labels[j],zorder=3);handles.append(h)
   if j==0:ax.plot(xx,v,'_',color='#34434d',ms=5,ls='',zorder=4)
   for k,(xp,vp)in enumerate(zip(xx,v)):
    label=f'{vp:.1f}'if vp<10 else f'{vp:.0f}';dy=3 if vp>=1 else-6
    if j==0:dy=-6;label='1'
    elif j==1 and .9<vp<1.1:dy=4
    ax.annotate(label,(xp,vp),xytext=(0,dy),textcoords='offset points',ha='center',va='bottom'if dy>0 else'top',fontsize=6.8,color='#22313c',clip_on=False)
  ax.set_yscale('log');ax.set_ylim(.12,470);ax.set_yticks([.1,1,10,100]);ax.set_yticklabels([r'$0.1\!\times$',r'$1\!\times$',r'$10\!\times$',r'$100\!\times$']);ax.yaxis.set_minor_formatter(NullFormatter());ax.set_xticks(x,['AlexNet\nFC6','AlexNet\nFC7','AlexNet\nFC8','VGG-16\nFC6','VGG-16\nFC7','VGG-16\nFC8','Geometric\nmean']);ax.tick_params(axis='x',length=0,pad=5);ax.set_xlim(-.55,6.55);ax.axhline(1,color='#63727c',lw=.8,zorder=2);ax.set_ylabel('Speedup over dense CPU',labelpad=4);ax.axvline(5.5,color='#9faeb8',lw=.5,ls=':',zorder=1)
  f.legend(handles=handles,labels=labels,ncol=6,loc='upper center',bbox_to_anchor=(.535,1),fontsize=7.8,handlelength=1.25,handletextpad=.4,columnspacing=.75)
  return f
 if q=='Q39':
  f=base.new(108,68);ax=f.add_axes([.10,.19,.88,.78]);base.axstyle(ax);styles=['-','--',':','-','-.'];colors=['#647581','#4e8d83','#b38a30',base.C[0],'#937487']
  for k,s in enumerate(d['series']):
   v=np.array(s['xy']);g=s['gamma'];ax.plot(v[:,0],v[:,1],color=colors[k],ls=styles[k],lw=1.9 if g==2 else 1.05,label=r'$\gamma='+f'{g:g}'+('$ (CE)'if g==0 else'$'),zorder=5 if g==2 else 3)
  ax.set_xlim(d['xlim']);ax.set_ylim(d['ylim']);ax.set_xticks(np.arange(0,1.01,.2));ax.set_yticks(range(6));ax.set_xlabel(r'Ground-truth class probability $p_t$',labelpad=4);ax.set_ylabel('Loss',labelpad=3);ax.grid(False)
  ax.legend(loc='upper right',fontsize=8.2,handlelength=2,borderaxespad=.25,labelspacing=.3)
  ax.text(.14,.88,r'$\mathrm{CE}(p_t)=-\log(p_t)$',transform=ax.transAxes,ha='left',va='center',fontsize=8.4)
  ax.text(.14,.75,r'$\mathrm{FL}(p_t)=-(1-p_t)^\gamma\log(p_t)$',transform=ax.transAxes,ha='left',va='center',fontsize=8.4)
  ax.annotate('',xy=(1,.93),xytext=(.6,.93),arrowprops={'arrowstyle':'|-|','color':'#697983','lw':.8,'shrinkA':0,'shrinkB':0});ax.text(.80,1.15,'Well-classified examples',ha='center',va='bottom',fontsize=8)
  ax.text(.46,1.95,r'$100\!\times$ lower loss at $p_t=0.9$'+'\n'+r'$(\gamma=2\ \mathrm{vs.}\ 0)$',fontsize=8.1,color=base.C[0],ha='left',va='center')
  return f
 if q=='Q40':
  f=base.new(176,70)
  offsets_left=[[(4,3),(4,5),(4,7),(4,-2)],[(4,3),(4,5),(-3,7),(0,-5)]]
  offsets_right=[[(4,3),(4,5),(3,7),(-2,8)],[(4,3),(-3,-4),(3,7),(-4,-5)]]
  for k,p in enumerate(d['panels']):
   ax=f.add_axes([.065+k*.495,.235,.415,.66]);base.axstyle(ax)
   for j,s in enumerate(p['series']):
    xs=[v['x']for v in s['points']];ys=[v['top1_error_percent']for v in s['points']];color='#70808c'if j==0 else base.C[0]
    ax.plot(xs,ys,color=color,lw=.95 if j==0 else 1.45,marker='^'if j==0 else'o',ms=3.5,mfc='white'if j==0 else color,mec=color,mew=.8,label=s['family'],zorder=3+j)
    offsets=[offsets_left,offsets_right][k][j]
    for i,(v,off)in enumerate(zip(s['points'],offsets)):
     label=v['model'].replace('ResNet-','').replace('DenseNet-','').replace(' (k=48)',r' ($k=48$)');ha='right'if k==1 and (i==3 or (j==1 and i==1)) else'left'
     ax.annotate(label,(v['x'],v['top1_error_percent']),xytext=off,textcoords='offset points',fontsize=7.7,color=color,ha=ha,va='bottom'if off[1]>0 else'top',zorder=5)
   ax.set_xlim(p['xlim']);ax.set_ylim(p['ylim']);ax.set_xticks(np.arange(0,81,20)if k==0 else np.arange(5,26,5));ax.set_yticks(np.arange(21.5,27.6,1));ax.set_xlabel(p['x_axis'],labelpad=4);ax.set_ylabel(r'Top-1 validation error (\%)',labelpad=3);ax.set_title(['(a) Parameter efficiency','(b) Computation efficiency'][k],loc='left',fontsize=9,fontweight='bold',pad=5);ax.grid(True,ls=':',lw=.4,color='#d8e0e5');ax.legend(loc='upper right',fontsize=8,handlelength=1.5,labelspacing=.3,borderaxespad=.3,frameon=True,facecolor='white',edgecolor='#b8c3cb',framealpha=1)
  f.text(.52,.045,r'DenseNet-201: $\mathbf{55\%}$ fewer parameters than ResNet-101 at comparable error.',ha='center',va='center',fontsize=8.6,color='#1d526f')
  return f
 raise ValueError(q)

def build(case):return base.build(case,figure_factory=make,renderer_source=__file__)
if __name__=='__main__':
 qs=base.OPTIONS.cases or [p.name for root in [base.HERE,base.HERE/'cases']if root.exists()for p in sorted(root.glob('Q[0-9][0-9]'))if p.is_dir()and int(p.name[1:])>=29];failures=[]
 for q in qs:
  try:build(Path(q)if Path(q).is_dir()else base.HERE/q if(base.HERE/q).is_dir()else base.HERE/'cases'/q)
  except Exception as e:print(q,'BUILD ERROR',str(e)[-2000:],flush=True);failures.append(q)
 if failures:raise SystemExit('Build errors: '+', '.join(failures))
