"""Recover extra-case data from pinned primary PDF vectors; no network access."""
from pathlib import Path
import argparse,json,hashlib,fitz

def conv(x):
 if isinstance(x,(fitz.Point,fitz.Rect,fitz.Quad)):return conv(list(x))
 if isinstance(x,(tuple,list)):return [conv(v)for v in x]
 if isinstance(x,dict):return {k:conv(v)for k,v in x.items()}
 return x

def recover(case,pdf):
 s=json.loads((case/'sources.json').read_text(encoding='utf-8'));assert hashlib.sha256(pdf.read_bytes()).hexdigest()==s['pdf_sha256'],'Wrong fixed source PDF';doc=fitz.open(pdf);page=doc[s['pdf_page_1based']-1];ds=page.get_drawings();selected=set()
 if s['case_id']=='Q29':
  panels=[];frame=ds[2]['rect'];selected.add(2);y0,y1=frame.y1,frame.y0
  blue_starts=[39,139,235,325];gaps=[[51,54,59,62,67,72,75,78,81,90],[151,154,157,166,169,172,175,178,181,186],[247,250,253,256,261,264,267,270,273,276],[337,340,343,346,351,354,357,360,363,366]]
  ece=[w for w in page.get_text('words')if w[4].startswith('ECE=')];ece.sort(key=lambda w:w[0]);assert len(ece)==4
  for k,(start,gg,name)in enumerate(zip(blue_starts,gaps,['Uncalibrated','Temperature scaling','Histogram binning','Isotonic regression'])):
   x0=ds[start]['rect'].x0;x1=ds[start+9]['rect'].x1;bins=[]
   for j in range(10):
    i=start+j;b=ds[i]['rect'];g=ds[gg[j]]['rect'];selected.update([i,gg[j]]);accuracy=(y0-b.y0)/(y0-y1);low=(y0-g.y1)/(y0-y1);high=(y0-g.y0)/(y0-y1);conf=high if abs(accuracy-low)<1e-5 else low
    assert min(abs(accuracy-low),abs(accuracy-high))<1e-5
    bins.append({'bin':j,'left':(b.x0-x0)/(x1-x0),'right':(b.x1-x0)/(x1-x0),'accuracy':accuracy,'confidence':conf,'gap_low':low,'gap_high':high,'source_accuracy_path':i,'source_gap_path':gg[j]})
   panels.append({'method':name,'ece_percent':float(ece[k][4].split('=')[1]),'bins':bins,'source_x_bounds_bp':[x0,x1]})
  data={'case_id':'Q29','model':'ResNet-110 (stochastic depth)','dataset':'CIFAR-100','plot_bin_count':10,'ece_bin_count':15,'panels':panels}
  trace={'method':'Exact original PDF vector rectangle coordinates, linearly calibrated from the source axis background and per-panel x bounds. Printed ECE annotations are transcribed independently.','source_pdf_sha256':s['pdf_sha256'],'source_page_1based':s['pdf_page_1based'],'coordinate_precision':'Published PDF vector precision; not unrounded experiment logs or raster digitization.','axis_calibration':{'y_zero_bp':y0,'y_one_bp':y1,'axis_background_path':2,'x_bounds':'from first and last original accuracy-bar rectangle in each panel'},'printed_annotation_word_spans':conv(ece),'selected_paths':{str(i):conv(ds[i])for i in sorted(selected)},'statistical_semantics':'Gap rectangles connect bin accuracy with mean confidence; they are not confidence intervals. ECE labels use M=15 as specified in Table 1, while the reliability display has ten bins.'}
  return data,trace
 if s['case_id']=='Q30':
  x0=ds[27]['rect'].x0;xs=(ds[36]['rect'].x0-x0)/180;y74=ds[37]['rect'].y0;ys=(y74-ds[42]['rect'].y0)/10;selected.update([27,36,37,42])
  def xy(p):return [(p[0]-x0)/xs,74+(y74-p[1])/ys]
  labels=['ResNet-34','ResNet-50','ResNet-152','DenseNet-201','Inception-v2','Inception-ResNet-v2','NASNet-A',None,'NASNet-A','ResNeXt-101','Xception','AmoebaNet-A','AmoebaNet-C','SENet']+[f'EfficientNet-B{k}'for k in range(8)];points=[]
  for i,label in zip(range(5,27),labels):
   r=ds[i]['rect'];xx,yy=xy([(r.x0+r.x1)/2,(r.y0+r.y1)/2]);selected.add(i);points.append({'label':label,'parameters_millions':xx,'top1_percent':yy,'family':'EfficientNet'if i>=19 else'reference','source_path':i})
  guides=[]
  for i,style in [(43,'gray dotted reference guide'),(44,'blue dashed reference guide'),(45,'EfficientNet family')]:
   pts=[]
   for it in ds[i]['items']:
    assert it[0]=='l'
    if not pts:pts.append(xy(it[1]))
    pts.append(xy(it[2]))
   selected.add(i);guides.append({'label':style,'xy':pts,'source_path':i})
  words=page.get_text('words');label_words=[w for w in words if 175<w[1]<272 and w[0]>330 and (w[4].startswith(('ResNet','DenseNet','Inception','NASNet','ResNeXt','Xception','AmoebaNet','SENet','B0','B3','B4','B5','B6','Eff')))]
  # Capture all direct labels by original text block number, independently of table text.
  label_words=[w for w in words if w[5] in range(17,35)];annotations=[{'text':w[4].replace('ﬁ','fi'),'xy':xy(w[:2]),'source_word':conv(w)}for w in label_words]
  table=[['ResNet-152',77.8,60],['EfficientNet-B1',78.8,7.8],['ResNeXt-101',80.9,84],['EfficientNet-B3',81.1,12],['SENet',82.7,146],['NASNet-A',82.7,89],['EfficientNet-B4',82.6,19],['GPipe',84.3,556],['EfficientNet-B7',84.4,66]]
  table_words=[w for w in words if w[5]==35];assert all(str(v)+'%'in[w[4]for w in table_words]for _,v,_ in table)
  data={'case_id':'Q30','points':points,'guide_paths':guides,'direct_annotations':annotations,'comparison_table':table,'not_plotted':['GPipe'],'x_axis':'Number of parameters (millions)','y_axis':'ImageNet top-1 accuracy (%)','source_discrepancies':['The Figure 1 B0 marker is at 76.7%, whereas Table 2 reports 76.3%.','Figure 1 inset GPipe is 556M, whereas Table 2 prints 557M.']}
  trace={'method':'All 22 marker centers and three guide paths recovered from original vector commands, with axes calibrated from exact tick strokes. Nine-row inset transcribed from printed text independently of rounded graph coordinates.','source_pdf_sha256':s['pdf_sha256'],'source_page_1based':1,'coordinate_precision':'Published vector precision, not unrounded experimental logs.','axis_calibration':{'x_zero_bp':x0,'x_bp_per_million':xs,'y_74percent_bp':y74,'y_bp_per_percent':ys,'calibration_paths':[27,36,37,42]},'table_word_spans':conv(table_words),'selected_paths':{str(i):conv(ds[i])for i in sorted(selected)},'unlabeled_point':'The black point at approximately (10.9M,78.6%) has no direct source label. No model identity was invented.'}
  return data,trace
 if s['case_id']=='Q31':
  selected.update([4,5,6,10,11,14,32,40,42,44,60,68,70,72])
  def points(ids):
   arr=[]
   for i in ids:
    selected.add(i)
    for it in ds[i]['items']:
     assert it[0]=='l'
     if not arr:arr.append(list(it[1]))
     else:assert max(abs(arr[-1][j]-it[1][j])for j in [0,1])<1e-5
     arr.append(list(it[2]))
   return arr
  xa,xb=ds[6]['rect'].x0,ds[10]['rect'].x0;ya,yb=ds[11]['rect'].y0,ds[14]['rect'].y0
  def accxy(pt):return [10000+(pt[0]-xa)/(xb-xa)*40000,.7+(ya-pt[1])/(ya-yb)*.3]
  acc=[{'label':name,'xy':[accxy(v)for v in points([i])],'source_paths':[i]}for name,i in [('Without BN',15),('With BN',16)]]
  panels=[]
  for name,bg,ids,yt in [('Without BN',32,[[52,51,50],[55,54,53],[58,57,56]],[40,42,44]),('With BN',60,[[80,79,78],[83,82,81],[86,85,84]],[68,70,72])]:
   frame=ds[bg]['rect'];ym,yz,yp=[ds[i]['rect'].y0 for i in yt]
   def pxy(pt):return [(pt[0]-frame.x0)/frame.width,(yz-pt[1])/(yz-yp)*2 if pt[1]<=yz else(yz-pt[1])/(ym-yz)*2]
   panels.append({'label':name,'x_coordinate':'fraction of the displayed panel width; no numeric source x ticks','series':[{'percentile':pct,'xy':[pxy(v)for v in points(group)],'source_paths':group}for pct,group in zip([15,50,85],ids)],'source_frame_bp':conv(frame),'source_y_ticks_bp':{'minus2':ym,'zero':yz,'plus2':yp}})
  data={'case_id':'Q31','dataset':'MNIST','training_steps_stated':50000,'minibatch_size':60,'hidden_layers':3,'hidden_units_per_layer':100,'accuracy':acc,'accuracy_xlim':[accxy([ds[5]['rect'].x0,ya])[0],accxy([ds[4]['rect'].x1,ya])[0]],'activation_panels':panels}
  trace={'method':'Exact polyline vertices and joined original PDF path chunks. Accuracy uses source10k/50k step and0.7/1.0 accuracy tick strokes. Percentile panels preserve normalized horizontal display coordinates because the original supplies no numeric x ticks, and y is calibrated through all three printed ticks.','source_pdf_sha256':s['pdf_sha256'],'source_page_1based':6,'coordinate_precision':'Original PDF vector precision; neither reconstructed training logs nor estimated raster values.','accuracy_calibration':{'x_10k_bp':xa,'x_50k_bp':xb,'y_0_7_bp':ya,'y_1_bp':yb},'activation_calibration':'Piecewise linear through the -2,0,+2 source tick strokes, preserving small printed-coordinate rounding. Horizontal position is graphical progress only.','selected_paths':{str(i):conv(ds[i])for i in sorted(selected)},'statistical_semantics':'15th,50th,85th percentiles of input values to one typical sigmoid. Not error bars or intervals across independent runs.'}
  return data,trace
 if s['case_id']=='Q32':
  selected.update([760,767,803,836,866,992,999,1042,1074,1114]);names=['AdaGrad','AdaGrad + dropout','SGD Nesterov','SGD Nesterov + dropout','Adam','Adam + dropout'];panels=[]
  for k,start in enumerate([761,993]):
   frame=ds[760 if k==0 else 992]['rect'];x0=frame.x0;x1=frame.x1;y0=ds[836 if k==0 else 1074]['rect'].y0;y1=ds[866 if k==0 else 1114]['rect'].y0;arr=[]
   for name,i in zip(names,range(start,start+6)):
    selected.add(i);pts=[]
    for it in ds[i]['items']:
     assert it[0]=='l'
     if not pts:pts.append(list(it[1]))
     else:assert max(abs(pts[-1][j]-it[1][j])for j in [0,1])<1e-5
     pts.append(list(it[2]))
    xy=[[(v[0]-x0)/(x1-x0)*(3 if k==0 else 45),.5+(y0-v[1])/(y0-y1)*2.5 if k==0 else 10**(-4+(y0-v[1])/(y0-y1)*6)]for v in pts];arr.append({'label':name,'xy':xy,'source_path':i})
   panels.append({'title':'First three epochs'if k==0 else'Full training horizon','series':arr,'xlim':[0,3 if k==0 else 45],'yscale':'linear'if k==0 else'log','ylim':[.5,3]if k==0 else[1e-4,10**(-4+(y0-frame.y0)/(y0-y1)*6)],'source_frame_bp':conv(frame),'axis_calibration':{'x_zero_bp':x0,'x_max_bp':x1,'y_bottom_tick_bp':y0,'y_top_tick_bp':y1}})
  data={'case_id':'Q32','dataset':'CIFAR-10','architecture':'c64-c64-c128-1000','minibatch_size':128,'panels':panels}
  trace={'method':'Exact source polyline vertices; per-panel linear x calibration and linear/logarithmic y calibration from source axis strokes. Original viewport clips the path continuation outside the axis frame.','source_pdf_sha256':s['pdf_sha256'],'source_page_1based':7,'coordinate_precision':'Original PDF vector precision; no new experimental runs, smoothing, or raster sampling.','selected_paths':{str(i):conv(ds[i])for i in sorted(selected)},'legend_word_spans':conv([w for w in page.get_text('words')if w[5]in[20,31]]),'statistical_semantics':'Training objective trajectories for different optimizer/dropout conditions; not validation accuracy or uncertainty intervals.'}
  return data,trace
 if s['case_id']=='Q33':
  selected.update([259,262,282,316,326]);x0=ds[262]['rect'].x0;x1=ds[282]['rect'].x0;y2=ds[316]['rect'].y0;y7=ds[326]['rect'].y0
  import math
  def xy(p):return [10**(-8+(p[0]-x0)/(x1-x0)*8),math.exp(math.log(2)+(y2-p[1])/(y2-y7)*math.log(7/2))]
  arr=[]
  for i,name,kind in [(336,'Batch-adjusted frontier','observed adjusted'),(337,'Fixed-batch frontier','observed fixed-batch'),(260,'Batch-adjusted power-law fit','fit'),(261,'Fixed-batch power-law fit','fit')]:
   selected.add(i);pts=[]
   for it in ds[i]['items']:
    assert it[0]=='l'
    if not pts:pts.append(list(it[1]))
    else:assert max(abs(pts[-1][j]-it[1][j])for j in [0,1])<1e-5
    pts.append(list(it[2]))
   arr.append({'label':name,'kind':kind,'xy':[xy(p)for p in pts],'source_path':i})
  frame=ds[259]['rect'];data={'case_id':'Q33','series':arr,'xlim':[xy([frame.x0,y2])[0],xy([frame.x1,y2])[0]],'ylim':[xy([x0,frame.y1])[1],xy([x0,frame.y0])[1]],'xscale':'log','yscale':'log','fit_parameters':[{'variable':'C_min','normalization_pf_days':2.3e8,'exponent':-.050},{'variable':'C','normalization_pf_days':2.0e7,'exponent':-.057}],'loss_unit':'nats per token','compute_unit':'PF-days, non-embedding','source_discrepancy':'Figure 13 uses normalizations 2.3e8 and 2.0e7; Table 5 uses 3.1e8 and 1.6e7.'}
  trace={'method':'All four complete original PDF polyline paths, calibrated using x=1e-8 and x=1 tick strokes and y=2 and y=7 tick strokes. Both axes are logarithmic. The original viewport is retained.','source_pdf_sha256':s['pdf_sha256'],'source_page_1based':15,'coordinate_precision':'Published PDF vector precision, not unrounded run logs.','axis_calibration':{'x_1e_minus8_bp':x0,'x_1_bp':x1,'y_2_bp':y2,'y_7_bp':y7,'x_transform':'log10','y_transform':'natural log'},'selected_paths':{str(i):conv(ds[i])for i in sorted(selected)},'legend_word_spans':conv([w for w in page.get_text('words')if w[5]in[15,16]]),'statistical_semantics':'The adjusted frontier uses the paper critical-batch model; the fixed-batch frontier is empirical compute. Dashed paths are fitted laws, not confidence bounds. The small one-layer transition is preserved in the observed curves.'}
  return data,trace
 if s['case_id']=='Q34':
  selected.update([3,13,14,18,56]);selected.update(range(37,56));x0=ds[3]['rect'].x0;x1=ds[13]['rect'].x0;y20=ds[14]['rect'].y0;y40=ds[18]['rect'].y0
  def err(y):return 20+(y20-y)/(y20-y40)*20
  pts=[ds[56]['items'][0][1]]+[it[2]for it in ds[56]['items']];assert len(pts)==11;rows=[]
  for j,p in enumerate(pts):
   assert abs((p.x-x0)/(x1-x0)*10-j)<1e-5;ys=[]
   for i in range(37,56):
    for it in ds[i]['items']:
     assert it[0]=='l'
     for z in it[1:]:
      if isinstance(z,fitz.Point)and abs(z.x-p.x)<.001:ys.append(z.y)
   assert ys;rows.append({'batch_size':64*2**j,'mean_error_percent':err(p.y),'band_lower_percent':err(max(ys)),'band_upper_percent':err(min(ys))})
  printed_means=[23.49,23.60,23.48,23.53,23.49,23.56,23.74,24.79,27.55,33.96];printed_std=[.12,.12,.09,.08,.11,.12,.09,.27,.28,.80]
  for r,m,sd in zip(rows[1:],printed_means,printed_std):
   assert abs(r['mean_error_percent']-m)<.0002
   assert abs(r['band_lower_percent']-(m-2*sd))<.0002 and abs(r['band_upper_percent']-(m+2*sd))<.0002
  data={'case_id':'Q34','rows':rows,'xscale':'log2','ylim':[20,40],'band_definition':'plus/minus two standard deviations across five independent training runs','per_run_statistic':'median top-1 validation error over final five epochs','batch_64_band_note':'The published band degenerates at the64endpoint; no independent numeric standard deviation is printed for that point.','cross_check':{'source':'Figure3, PDFpage8, all ten comparison/baseline legend summaries','batch_sizes':[r['batch_size']for r in rows[1:]],'printed_means':printed_means,'printed_standard_deviations':printed_std}}
  trace={'method':'Mean values from all11original line vertices; band bounds from the union of19original filled triangles at each exact source x position. Linear y calibration20–40 and log2x calibration64–65536 use the source grid strokes.','source_pdf_sha256':s['pdf_sha256'],'source_page_1based':1,'coordinate_precision':'Published PDF vector precision. Values are cross-checked against printed Figure3 means and SDs for128–65536.','axis_calibration':{'x_64_bp':x0,'x_65536_bp':x1,'y_20_bp':y20,'y_40_bp':y40},'selected_paths':{str(i):conv(ds[i])for i in sorted(selected)},'statistical_semantics':'This is the source plus/minus2SD band, not a confidence interval or per-epoch variance. Zero graphical band width at64is retained without asserting zero underlying variance.'}
  return data,trace
 if s['case_id']=='Q35':
  selected.update([370,381,411,426,475]);x50=ds[381]['rect'].x0;x80=ds[411]['rect'].x0;y75=ds[426]['rect'].y0;y764=ds[475]['rect'].y0
  def xy(p):return [50+(p[0]-x50)/(x80-x50)*30,75+(y75-p[1])/(y75-y764)*1.4]
  points=[]
  for i,name,printed in zip(range(371,377),['MnasNet','+SE/4','+h-swish (non-optimized)','+h-swish (optimized)','+NetAdapt','+compact'],[75.2,75.5,76.1,76.1,75.2,75.2]):
   selected.add(i);r=ds[i]['rect'];v=xy([(r.x0+r.x1)/2,(r.y0+r.y1)/2]);points.append({'stage':name,'latency_ms':v[0],'top1_percent':v[1],'printed_top1_percent':printed,'source_path':i})
  arrows=[]
  for k,i in enumerate(range(580,585)):
   selected.add(i);commands=[]
   for it in ds[i]['items']:
    assert it[0]in['l','c'];commands.append([it[0]]+[xy(p)for p in it[1:]])
   arrows.append({'from_stage':k,'to_stage':k+1,'commands':commands,'source_path':i})
  words=[w for w in page.get_text('words')if w[5]in[33,34,35,36]];annotations=[{'text':w[4],'xy':xy(w[:2]),'source_word':conv(w)}for w in words];frame=ds[370]['rect'];data={'case_id':'Q35','points':points,'arrows':arrows,'annotations':annotations,'xlim':[xy([frame.x0,y75])[0],xy([frame.x1,y75])[0]],'ylim':[xy([x50,frame.y1])[1],xy([x50,frame.y0])[1]],'source_precision_note':'Original markers retain finer coordinates than their one-decimal labels: SE/4is about75.45but labeled75.5; compact is about75.15but labeled75.2.','device':'Pixel1 single large CPU core, TFLite','metric':'ImageNet top-1 accuracy (%)'}
  trace={'method':'Exact six marker centers and five original arrow paths, calibrated from latency50/80msand accuracy75.0/76.4grid strokes. Direct annotations are separately transcribed from original text spans.','source_pdf_sha256':s['pdf_sha256'],'source_page_1based':7,'coordinate_precision':'Published vector precision. Rounded printed labels do not replace marker coordinates.','axis_calibration':{'x50_bp':x50,'x80_bp':x80,'y75_bp':y75,'y76_4_bp':y764},'selected_paths':{str(i):conv(ds[i])for i in sorted(selected)},'annotation_word_spans':conv(words),'statistical_semantics':'Sequential network development with measured latency/accuracy coordinates. Arrows express stage order, not interpolated experiments or independent single-factor effects. No uncertainty is provided by the paper.'}
  return data,trace
 if s['case_id']=='Q36':
  left_x0=ds[69]['rect'].x0;left_x1=ds[69]['rect'].x1;left_y0=ds[69]['rect'].y0;left_y1=ds[70]['rect'].y0
  right_x0=ds[285]['rect'].x0;right_x1=ds[317]['rect'].x0;right_y0=ds[334]['rect'].y0;right_y1=ds[357]['rect'].y0
  def left(p):return [-.1+(p[0]-left_x0)/(left_x1-left_x0)*.2,(left_y0-p[1])/(left_y0-left_y1)]
  def right(p):return [-.04+(p[0]-right_x0)/(right_x1-right_x0)*.1,(right_y0-p[1])/(right_y0-right_y1)*20000]
  def poly(i,fn):
   selected.add(i);out=[]
   for it in ds[i]['items']:
    assert it[0]=='l'
    if not out:out.append(fn(it[1]))
    else:assert max(abs(fn(it[1])[j]-out[-1][j])for j in [0,1])<1e-5
    out.append(fn(it[2]))
   return out
  def centers(ids,fn):
   out=[]
   for i in ids:
    selected.add(i);r=ds[i]['rect'];out.append(fn([(r.x0+r.x1)/2,(r.y0+r.y1)/2]))
   return out
  data={'case_id':'Q36','left':{'cdf':poly(41,left),'scaled_pdf':poly(42,left),'construction_lines':[poly(i,left)for i in range(43,69)],'centroids':[{'method':name,'xy':centers(ids,left)}for name,ids in [('Density initialization',range(2,15)),('Linear initialization',range(15,28)),('Random initialization',range(28,41))]],'xlim':[-.1,.1],'ylim':[left([left_x0,ds[72]['rect'].y0])[1],1]},'right':{'density_polygon':poly(280,right),'centroids':[{'method':name,'xy':centers(ids,right)}for name,ids in [('Linear codebook',range(264,280)),('Trained codebook',range(248,264))]],'xlim':[right([ds[281]['rect'].x0,right_y0])[0],right([ds[281]['rect'].x1,right_y0])[0]],'ylim':[right([right_x0,ds[283]['rect'].y0])[1],20000]},'interpretation':{'left_pdf_vertical_scale':'Scaled overlay in the source; amplitude is not an independently calibrated probability-density axis.','negative_y_rows':'Categorical strips locating centroids, not negative probabilities/densities.','study':'AlexNet conv3 example in the original paper; left thirteen clusters, right sixteen codebook entries.'}}
  selected.update([69,70,72,281,283,285,317,334,357]);trace={'method':'Complete original CDF and scaled-PDF polylines, all26construction segments,39left centroid centers, full2818-vertex density polygon, and32right centroid centers. Axis transforms calibrated from exact source frame/tick strokes.','source_pdf_sha256':s['pdf_sha256'],'source_page_1based':4,'coordinate_precision':'Published PDF vector precision; no inferred raw weight samples.','axis_calibration':{'left_x_minus_point1_bp':left_x0,'left_x_point1_bp':left_x1,'left_y_zero_bp':left_y0,'left_y_one_bp':left_y1,'right_x_minus_point04_bp':right_x0,'right_x_point06_bp':right_x1,'right_y_zero_bp':right_y0,'right_y_20000_bp':right_y1},'selected_paths':{str(i):conv(ds[i])for i in sorted(selected)},'statistical_semantics':'Distribution shape and codebook coordinates are illustrative measured/model geometry in the paper, without uncertainty intervals. The left PDF overlay and right density use different vertical scales.'}
  return data,trace
 if s['case_id']=='Q37':
  import math,re
  txt=page.get_text();t0=int(re.search(r'T0=(\d+)',txt).group(1));mult=int(re.search(r'Tmult=(\d+)',txt).group(1));assert(t0,mult)==(100,2)
  cycles=[];start=0
  for j in range(4):
   length=t0*mult**j;cycles.append({'cycle':j,'start_epoch':start,'length_epochs':length,'xy':[[start+length*k/800,(1+math.cos(math.pi*k/800))/2]for k in range(801)]});start+=length
  data={'case_id':'Q37','T0_epochs':t0,'T_multiplier':mult,'eta_max':1,'eta_min':0,'cycles':cycles,'restart_epochs':[100,300,700],'final_epoch':1500,'formula':'eta=(1+cos(pi*T_cur/T_i))/2','quantity':'learning-rate multiplier eta; base learning rate alpha is separate'}
  trace={'method':'Exact analytic reconstruction from Appendix B.2 Equation15 and the parameters printed in complete SuppFigure1. Four cosine cycles and three within-window restarts are retained; final epoch1500 is the end of the last displayed cycle, not an additional reset.','source_pdf_sha256':s['pdf_sha256'],'source_page_1based':14,'formula_page_1based':13,'formula_page_text_sha256':hashlib.sha256(doc[12].get_text().encode()).hexdigest(),'coordinate_precision':'Analytic evaluation with Python double precision. Sampling controls only path tessellation, not experimental data.','selected_paths':{str(i):conv(ds[i])for i in range(52,58)},'parameter_word_spans':conv([w for w in page.get_text('words')if'T0='in w[4]or'Tmult='in w[4]]),'statistical_semantics':'Deterministic learning-rate schedule, not an empirical loss trajectory or repeated-run uncertainty.'}
  return data,trace
 if s['case_id']=='Q38':
  import math
  tp=doc[13];blocks=tp.get_text('blocks');raw={};traces={}
  for device,ymin,ymax in [('Titan X',200,245),('Core i7-5930K',245,289),('Tegra K1',289,333)]:
   b=next(b for b in blocks if 190<b[0]<200 and ymin<b[1]<ymax);lines=b[4].strip().splitlines();assert len(lines)==28;rows={}
   for j in range(4):
    name=lines[j*7];rows[name]=list(map(float,lines[j*7+1:j*7+7]));assert len(rows[name])==6
   raw[device]=rows;traces[device]={'text_block':conv(b),'numeric_word_spans':conv([w for w in tp.get_text('words')if w[0]>270 and b[1]-.1<=w[1]<=b[3]+.1])}
  reference=raw['Core i7-5930K']['dense (batch=1)'];groups=['AlexNet FC6','AlexNet FC7','AlexNet FC8','VGG-16 FC6','VGG-16 FC7','VGG-16 FC8','Geometric mean'];series=[]
  for device in ['Core i7-5930K','Titan X','Tegra K1']:
   for condition,rowname in [('Dense','dense (batch=1)'),('Pruned','sparse (batch=1)')]:
    vals=[a/b for a,b in zip(reference,raw[device][rowname])];vals.append(math.exp(sum(math.log(v)for v in vals)/6));series.append({'device':device,'condition':condition,'speedup_vs_dense_cpu':vals})
  data={'case_id':'Q38','groups':groups,'series':series,'time_us_by_device_and_condition':raw,'baseline':'Core i7-5930K dense, batch1, corresponding layer','batch_size':1,'per_input_average_count':4096,'mean_type':'geometric over six corresponding layers','same_device_geomean_pruning_speedups':{dev:math.exp(sum(math.log(a/b)for a,b in zip(raw[dev]['dense (batch=1)'],raw[dev]['sparse (batch=1)']))/6)for dev in raw},'reported_original_labels_by_series':[[1]*7,[2,5,1,9,10,1,3],[14,25,14,24,22,10,17],[56,94,21,210,135,16,61],[.6,1.1,.5,1,1,.3,.7],[3,5,1,8,9,1,3]],'printed_rounding_note':'Original Figure9 labels are rounded; the reconstructed bar coordinates use explicit Table8 timings. Batch64 rows remain in source data for audit but are not plotted.'}
  trace={'method':'Parse every Table8 timing row from the fixed PDF text. Divide each batch1 timing into the corresponding dense-CPU timing; use the geometric mean for the final group. No digitization of raster bar heights or inferred raw runs.','source_pdf_sha256':s['pdf_sha256'],'source_page_1based':9,'numeric_source_page_1based':14,'source_blocks':traces,'selected_paths':{},'coordinate_precision':'Exact published one-decimal-microsecond table values; resulting ratios retain double precision. Original figure annotations are coarsely rounded.','statistical_semantics':'All device bars reference dense CPU; within-device pruning gains use the dense/pruned ratio. Measurements cover individual unquantized FC kernels at batch1, not end-to-end network inference.'}
  return data,trace
 if s['case_id']=='Q39':
  import math
  gammas=[0,.5,1,2,5];p=[10**(-6+6*k/1200)for k in range(1201)];series=[{'gamma':g,'xy':[[x,-((1-x)**g)*math.log(x)]for x in p]}for g in gammas]
  data={'case_id':'Q39','series':series,'xlim':[0,1],'ylim':[0,5],'formula':'FL(p_t)=-(1-p_t)^gamma*ln(p_t)','class_weight_alpha_used':False,'emphasis_gamma':2,'easy_region':[.6,1],'mathematical_anchor':{'p_t':.9,'gamma':2,'CE':-math.log(.9),'FL':-(1-.9)**2*math.log(.9),'CE_over_FL':100},'zero_endpoint':'p_t=0 has infinite loss and is not represented as a finite sample; paths enter through the upper clipping boundary.'}
  scientific=[i for i,v in enumerate(ds)if len(v['items'])>15 and v['rect'].x0<290 and 195<v['rect'].y0<340]
  trace={'method':'Regenerate all five curves from the paper Equation4, preserving the complete Figure1 parameter sweep and p_t viewport. Samples use a dense logarithmic mesh approaching zero to resolve curvature without a finite p_t=0value.','source_pdf_sha256':s['pdf_sha256'],'source_page_1based':1,'formula_page_1based':3,'formula_page_text_sha256':hashlib.sha256(doc[2].get_text().encode()).hexdigest(),'selected_paths':{str(i):conv(ds[i])for i in scientific},'coordinate_precision':'Analytic double-precision function evaluation, not inferred experiment data.','statistical_semantics':'Mathematical loss values; the100×anchor is a loss ratio at a fixed probability, not an accuracy or latency gain.'}
  return data,trace
 if s['case_id']=='Q40':
  panels=[]
  for frame,paths,axis,xmin,xmax in [(16,[57,62],'Parameters (millions)',0,80),(82,[123,128],'FLOPs (billions)',5,25)]:
   r=ds[frame]['rect'];selected.add(frame);series=[]
   for path,family,names in zip(paths,['ResNet','DenseNet-BC'],[['ResNet-34','ResNet-50','ResNet-101','ResNet-152'],['DenseNet-121','DenseNet-169','DenseNet-201','DenseNet-161 (k=48)']]):
    selected.add(path);pts=[ds[path]['items'][0][1]]
    for it in ds[path]['items']:
     assert it[0]=='l' and max(abs(pts[-1][j]-it[1][j])for j in [0,1])<1e-5
     pts.append(it[2])
    assert len(pts)==4
    values=[{'model':name,'x':xmin+(v.x-r.x0)/r.width*(xmax-xmin),'top1_error_percent':21.5+(r.y1-v.y)/r.height*6}for name,v in zip(names,pts)]
    series.append({'family':family,'points':values,'source_path':path})
   panels.append({'x_axis':axis,'xlim':[xmin,xmax],'ylim':[21.5,27.5],'series':series,'source_axis_frame_bp':conv(r)})
  p=panels[0]['series'];ref=p[0]['points'][2];ours=p[1]['points'][2]
  data={'case_id':'Q40','dataset':'ImageNet validation','evaluation':'single-crop','panels':panels,'matched_comparison':{'reference':ref['model'],'highlighted':ours['model'],'parameter_reduction_fraction':1-ours['x']/ref['x'],'error_difference_percentage_points':ours['top1_error_percent']-ref['top1_error_percent']},'source_table3_top1_errors':[25.02,23.80,22.58,22.33],'source_discrepancy':'The complete Figure 3 vector positions differ from Table 3 for DenseNet-169 and DenseNet-161. Plot coordinates remain pinned to Figure 3; Table 3 values are not substituted. No claim of identical experimental checkpoints is made.'}
  trace={'method':'Recover all four source polylines, each with four model points, and calibrate against the full original linear axis grid. Preserve both panels of Figure 3. Source x units are 1e7 parameters on the left and 1e10 FLOPs on the right; the redraw expresses these as millions and billions.','source_pdf_sha256':s['pdf_sha256'],'source_page_1based':6,'coordinate_precision':'Published PDF vector precision, not the unavailable unrounded training logs.','axis_calibration':[{'frame_path':frame,'x_range':[lo,hi],'y_range':[21.5,27.5],'frame_bp':conv(ds[frame]['rect'])}for frame,lo,hi in [(16,0,80),(82,5,25)]],'selected_paths':{str(i):conv(ds[i])for i in sorted(selected)},'direct_label_word_spans':conv([w for w in page.get_text('words')if w[5]in list(range(15,23))+[34,35,36,37,39,40,41]]),'statistical_semantics':'Single-crop ImageNet validation error versus model parameters and the source FLOPs convention. No uncertainty intervals are supplied. Connecting segments show model-family progression, not measured continuous interpolation.'}
  return data,trace
 raise ValueError('No extraction recipe for '+s['case_id'])

def same(a,b):
 if isinstance(a,dict):return set(a)==set(b)and all(same(a[k],b[k])for k in a)
 if isinstance(a,list):return len(a)==len(b)and all(same(x,y)for x,y in zip(a,b))
 if isinstance(a,(int,float))and isinstance(b,(int,float)):return abs(a-b)<1e-10
 return a==b

def main():
 a=argparse.ArgumentParser();a.add_argument('case',type=Path);a.add_argument('pdf',type=Path);a.add_argument('--output',type=Path);args=a.parse_args();data,trace=recover(args.case,args.pdf)
 expected=args.case/'data.json'
 if expected.exists():assert same(data,json.loads(expected.read_text(encoding='utf-8'))),'Recovered data differ'
 if args.output:args.output.write_text(json.dumps(data,indent=2),encoding='utf-8')
 print(args.case.name+': pinned source and all recovered data fields verified')
if __name__=='__main__':main()
