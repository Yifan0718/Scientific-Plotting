"""Scientifically pinned layouts M01--M12. Captions/prose are separate TeX files."""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path
from method_renderer import Canvas,build_case,write
from root_extra_methods import moco,clip,unet,nerf,ldm

ROOT=Path(__file__).resolve().parents[1]/'methods'

def grid(s,key,x,y,rows,cols,side=2.6,colors=None):
    width=cols*side;height=rows*side
    s.node(key,x,y,width+.6,height+.6,'',kind='data',color='rule',fill='white')
    children=[]
    for r in range(rows):
        for c in range(cols):
            cell=key+f'_{r}_{c}';fill=(colors or {}).get((r,c),'graysoft')
            s.node(cell,x-width/2+(c+.5)*side,y-height/2+(r+.5)*side,
                   side-.25,side-.25,'',kind='data',color='white',fill=fill)
            children.append(cell)
    s.nodes[key]['children']=children
    return key

def vit():
    s=Canvas(174,90,'standard','M02')
    s.group(118,9,53,69.5,fill='graysoft')
    s.image('image','assets/source_xref_309.png',16,71,24,24)
    s.image('patches','assets/source_xref_310.png',71,77,74,8)
    s.node('projection',71,62,75,10,'Linear projection of flattened patches',fill='rosesoft',role='small')
    token_ids=[]
    for j in range(10):
        x=36+j*7.8
        s.node('token'+str(j),x,47,6.3,8,str(j),kind='token',
               color='amber' if j==0 else 'ink',fill='ambersoft' if j==0 else 'rosesoft',role='small')
        token_ids.append('token'+str(j))
    s.node('encoder',71,31,76,12,'Transformer encoder',kind='model',fill='tealsoft',color='teal',focus=True)
    s.node('head',36,15,28,10,'MLP head',fill='ambersoft')
    s.node('class',11,15,17,12,'Class',kind='document',fill='paper')
    s.text(11,48,r'Patch +\\position',role='small',width=20)
    s.text(38,88,'0: learned class token',role='small',anchor='west')
    s.edge('image','patches',via=[(31,71),(31,77)])
    s.edge('patches','projection','n','s')
    for token in token_ids:
        x=s.nodes[token]['center_mm'][0]
        if token!='token0':s.edge('projection',token,'n','s',source_offset=x-71)
        s.edge(token,'encoder','n','s',target_offset=x-71)
    # The classification readout is the encoded token at position zero.
    s.edge('encoder','head','n','s',source_offset=-35)
    s.text(31.5,22.5,'0',role='small')
    s.edge('head','class','w','e')
    for key,y,label,kind,fill in [('embedded',83,'Embedded patches','box','rosesoft'),
                                 ('norm1',71,'Norm','box','ambersoft'),
                                 ('attn',59,'Multi-head attention','box','bluesoft'),
                                 ('sum1',48,r'$+$','sum','white'),
                                 ('norm2',37,'Norm','box','ambersoft'),
                                 ('mlp',26,'MLP','box','bluesoft'),
                                 ('sum2',15,r'$+$','sum','white')]:
        small=kind=='sum'
        s.node(key,143,y,5 if small else 35,5 if small else 8,label,kind=kind,fill=fill,role='small' if not small else 'label')
    for a,b in zip(['embedded','norm1','attn','sum1','norm2','mlp'],['norm1','attn','sum1','norm2','mlp','sum2']):
        s.edge(a,b,'n','s')
    # Branch before each sublayer. Sharing the sum's incoming side port with
    # the next skip would visually short-circuit the two residual streams.
    for key,y,source,target,target_y in [
            ('skip_attn_input',77.5,'embedded','sum1',48),
            ('skip_mlp_input',43.5,'sum1','sum2',15)]:
        s.nodes[key]={'id':key,'center_mm':[143,y],'size_mm':[0,0],
                      'kind':'data_junction','label_tex':'','from_node':source}
        s.edge(key,target,'e','e',via=[(166,y),(166,target_y)],color='muted')
    s.text(124,17,r'$L\times$',role='small')
    s.text(143,3.4,'Transformer encoder',role='panel')
    s.nodes['layer_output']={'id':'layer_output','center_mm':[143,7],
                             'size_mm':[0,0],'kind':'output_port','label_tex':''}
    s.edge('sum2','layer_output','n','s')
    return s

def mae():
    s=Canvas(174,82,'handdrawn','M03')
    s.text(3,5,'Keep visible patches',role='panel',anchor='west')
    s.text(82,5,'Restore spatial order',role='panel',anchor='west')
    s.text(135,5,'Predict pixels',role='panel',anchor='west')
    s.shape(17,33,29,30,'document','ink','paper')
    s.image('input','assets/source_xref_49.png',17,33,25,25)
    visible=[]
    for j,xref in enumerate(range(51,59)):
        y=14+j*5.2
        s.image('patch'+str(j),'assets/source_xref_'+str(xref)+'.jpeg',40,y,4.4,4.4)
        visible.append('patch'+str(j))
    s.nodes['visible']={'id':'visible','center_mm':[40,32.2],'size_mm':[5,41],
                        'kind':'source_patch_sequence','label_tex':'','children':visible}
    s.node('encoder',59,33,23,30,'Encoder',kind='model',fill='tealsoft',color='teal',focus=True)
    for j in range(8):
        s.node('encoded'+str(j),78,14+j*5.2,5,4.4,'',kind='token',color='teal',fill='teal!65!white')
    s.nodes['encoded']={'id':'encoded','center_mm':[78,32.2],'size_mm':[5,41],
                        'kind':'latent_sequence','label_tex':'','children':['encoded'+str(j) for j in range(8)]}
    positions=[2,6,9,10,12,15,19,22]
    s.shape(106,33,25,26,'document','ink','paper')
    for j in range(25):
        x=97.2+(j%5)*4.4;y=24.2+(j//5)*4.4
        s.node('full'+str(j),x,y,3.9,3.9,'',kind='token',
               color='teal' if j in positions else 'muted',fill='teal!65!white' if j in positions else 'graysoft')
    s.nodes['full']={'id':'full','center_mm':[106,33],'size_mm':[25,26],
                     'kind':'restored_spatial_sequence','label_tex':'','visible_patch_positions':positions}
    s.node('decoder',133,33,21,19,'Decoder',kind='model',fill='paper',role='small')
    for j in range(25):
        s.node('pred'+str(j),127+(j%5)*3,55+(j//5)*3,2.65,2.65,'',kind='token',color='rose',fill='rosesoft')
    s.nodes['predicted']={'id':'predicted','center_mm':[133,61],'size_mm':[15,15],'kind':'pixel_prediction_grid','label_tex':''}
    s.shape(160,31,24,26,'document','ink','paper')
    s.image('target','assets/source_xref_50.png',160,31,21,21)
    for k in range(3):s.shape(103+k*1.6,64-k*1.5,10,12,'document','muted','graysoft')
    s.nodes['mask']={'id':'mask','center_mm':[106,62.5],'size_mm':[14,15],'kind':'mask_token_stack','label_tex':''}
    s.node('loss',160,61,12,10,r'$\mathcal L_{\rm mask}$',kind='circle',color='rose',fill='rosesoft',role='small')
    for a,b in [('input','visible'),('visible','encoder'),('encoder','encoded'),('encoded','full'),('full','decoder')]:
        s.edge(a,b,color='teal' if a in ('visible','encoder','encoded') else 'ink')
    s.edge('mask','full','n','s',color='muted')
    s.edge('decoder','predicted','s','n',color='rose')
    s.edge('predicted','loss',color='rose');s.edge('target','loss','s','n')
    s.text(17,53,'Masked image',role='small')
    s.text(40,59,'Visible',role='small')
    s.text(77,59,'Encoded',role='small')
    s.text(105,76,'Mask tokens',role='small')
    s.text(133,75,'Predictions',role='small')
    s.text(160,14,'Pixel target',role='small')
    return s

def ijepa():
    s=Canvas(174,88,'handdrawn','M04')
    s.text(3,5,'Predict target representations from one context',role='panel',anchor='west')
    s.group(151,11,21,59,fill='paper')
    s.nodes['feature_loss']={'id':'feature_loss','center_mm':[161.5,40.5],'size_mm':[21,59],
                             'kind':'paired_feature_losses','label_tex':'','targets':[1,2,3]}
    s.shape(14,27,25,26,'document','ink','paper')
    s.image('context_image','assets/source_xref_280.png',14,27,21,21)
    s.node('context_encoder',43,27,27,27,r'Context\\encoder\\$f_\theta$',kind='model',fill='tealsoft',color='teal',focus=True)
    grid(s,'context_features',68,27,3,2,side=2.8)
    s.shape(14,69,25,26,'document','ink','paper')
    s.image('target_image','assets/source_xref_288.png',14,69,21,21)
    s.node('target_encoder',43,69,27,27,r'Target\\encoder\\$f_{\bar\theta}$',kind='model',fill='paper')
    grid(s,'target_features',73,69,4,4,side=3)
    for x,y,w,h,col in [(70,66,6,6,'blue'),(73,69,6,6,'rose'),(70,73.5,6,3,'amber')]:
        s.raw(r'\draw[draw=SFWM'+col+r',line width=.85pt] ('+str(x-w/2)+','+str(y-h/2)+') rectangle ('+str(x+w/2)+','+str(y+h/2)+');')
    s.edge('context_image','context_encoder');s.edge('context_encoder','context_features',color='teal')
    s.edge('target_image','target_encoder');s.edge('target_encoder','target_features')
    s.edge('context_encoder','target_encoder','s','n',kind='ema',color='muted')
    s.text(51,49,'EMA',role='small',color='muted')
    for j,(y,color,fill,rows) in enumerate([(19,'blue','bluesoft',2),(40,'rose','rosesoft',2),(61,'amber','ambersoft',1)],1):
        s.node('position'+str(j),89,y,13,12,rf'$m_{j}$',kind='token',color=color,fill=fill)
        s.node('predictor'+str(j),114,y,29,14,r'Predictor $g_\phi$',kind='model',color=color,fill=fill,role='small')
        grid(s,'prediction'+str(j),140,y,rows,2,side=3,colors={(r,c):fill for r in range(rows) for c in range(2)})
        s.node('loss'+str(j),161.5,y,12,10,rf'$\ell_{j}$',kind='circle',color=color,fill=fill)
        s.edge('context_features','predictor'+str(j),'e','n',via=[(76,27),(76,y-10),(114,y-10)],color='teal')
        s.edge('position'+str(j),'predictor'+str(j),color=color)
        s.edge('predictor'+str(j),'prediction'+str(j),color=color)
        s.edge('prediction'+str(j),'loss'+str(j),color=color)
    # A shared selected-target bus has an explicit branch into every paired
    # loss. Junction indices bind each s_y^(j) to its corresponding ell_j.
    for j,y in enumerate((19,40,61),1):
        s.nodes['selected_target'+str(j)]={'id':'selected_target'+str(j),
            'center_mm':[171,y],'size_mm':[0,0],'kind':'data_junction',
            'label_tex':rf'$s_y^{{({j})}}$','from_node':'target_features','target_index':j}
    s.edge('target_features','selected_target1','s','s',via=[(73,83),(171,83)],
           kind='control',color='muted',arrow=False)
    for j,color in enumerate(('blue','rose','amber'),1):
        s.edge('selected_target'+str(j),'loss'+str(j),'w','e',kind='control',color=color)
    s.text(80,11,'Target position',role='small',anchor='west')
    s.text(111,79,r'Select $s_y^{(j)}$ for $\ell_j$; stop gradient',role='small')
    s.text(161,7,'$L_2$ feature loss',role='small')
    return s

def transformer():
    s=Canvas(174,130,'standard','M01')
    s.group(19,45,53,53,fill='graysoft')
    s.group(98,31,56,69,fill='graysoft')
    s.text(9,71,r'$N\times$',role='small')
    s.text(164,67,r'$N\times$',role='small')
    s.text(45,10,'Encoder',role='panel')
    s.text(94.5,29,'Decoder',role='panel',anchor='west')
    s.node('source',45,124,43,7,'Input tokens',kind='document')
    s.node('embedx',45,113,39,9,'Input embedding',fill='ambersoft')
    s.node('addx',45,102,5,5,r'$+$',kind='sum')
    s.node('posx',9,102,14,12,'Position',kind='document',role='small',color='muted')
    s.node('encattn',45,90,35,12,r'Multi-head\\self-attention',fill='bluesoft')
    s.node('encnorm1',45,78,35,7,r'Add \& Norm',fill='tealsoft')
    s.node('encff',45,64,35,10,'Feed forward',fill='bluesoft')
    s.node('encnorm2',45,52,35,7,r'Add \& Norm',fill='tealsoft')
    s.node('memory',45,29,39,12,'Encoder outputs',kind='stack',color='teal',fill='tealsoft',focus=True)
    s.node('target',126,124,45,7,'Outputs shifted right',kind='document',role='small')
    s.node('embedy',126,113,39,9,'Output embedding',fill='ambersoft')
    s.node('addy',126,103,5,5,r'$+$',kind='sum')
    s.node('posy',166,103,14,12,'Position',kind='document',role='small',color='muted')
    s.node('decattn1',126,92,37,11,r'Masked multi-head\\self-attention',fill='bluesoft',role='small')
    s.node('decnorm1',126,81,37,7,r'Add \& Norm',fill='tealsoft')
    s.node('cross',126,69,37,11,r'Multi-head\\cross-attention',fill='tealsoft',color='teal',focus=True,role='small')
    s.node('decnorm2',126,58,37,7,r'Add \& Norm',fill='tealsoft')
    s.node('decff',126,46.5,37,10,'Feed forward',fill='bluesoft')
    s.node('decnorm3',126,35.5,37,7,r'Add \& Norm',fill='tealsoft')
    s.node('linear',126,25,32,8,'Linear',fill='violetsoft')
    s.node('softmax',126,14,32,8,'Softmax',fill='tealsoft')
    s.text(126,4,'Output probabilities',role='small')
    s.nodes['probabilities']={'id':'probabilities','center_mm':[126,4],
                              'size_mm':[32,5],'kind':'output_label',
                              'label_tex':'Output probabilities'}
    for a,b in [('source','embedx'),('embedx','addx'),('addx','encattn'),('encattn','encnorm1'),
                ('encnorm1','encff'),('encff','encnorm2'),('encnorm2','memory'),
                ('target','embedy'),('embedy','addy'),('addy','decattn1'),('decattn1','decnorm1'),
                ('decnorm1','cross'),('cross','decnorm2'),('decnorm2','decff'),('decff','decnorm3'),
                ('decnorm3','linear'),('linear','softmax'),('softmax','probabilities')]:
        s.edge(a,b,'n','s')
    s.edge('posx','addx',color='muted')
    s.edge('posy','addy','w','e',color='muted')
    # Each skip starts on the corresponding sublayer input, between blocks.
    # Its side segment ends at that Add & Norm only; the following skip starts
    # above the block, with a visible gap instead of a continuous common bus.
    for key,source,y,dst in [('enc_skip_attn','addx',98,'encnorm1'),
                             ('enc_skip_ff','encnorm1',72,'encnorm2')]:
        s.nodes[key]={'id':key,'center_mm':[45,y],'size_mm':[0,0],
                      'kind':'data_junction','label_tex':'','from_node':source}
        s.edge(key,dst,'w','w',via=[(23,y),(23,s.port(dst,'w')[1])],color='muted')
    for key,source,y,dst in [('dec_skip_attn','addy',99.5,'decnorm1'),
                             ('dec_skip_cross','decnorm1',76.5,'decnorm2'),
                             ('dec_skip_ff','decnorm2',53.5,'decnorm3')]:
        s.nodes[key]={'id':key,'center_mm':[126,y],'size_mm':[0,0],
                      'kind':'data_junction','label_tex':'','from_node':source}
        s.edge(key,dst,'e','e',via=[(150,y),(150,s.port(dst,'e')[1])],color='muted')
    s.edge('memory','cross','e','w',via=[(83,29),(83,67)],target_offset=-2,color='teal',lw=.85)
    s.edge('memory','cross','e','w',via=[(87,29),(87,71)],target_offset=2,color='teal',lw=.85)
    s.text(91,64,r'$K,V$',role='small',color='teal')
    # The decoder main stream supplies Q; the body states that relationship.
    # Three-millimetre sublayer-input gaps keep each skip on the arrow stem,
    # clear of the 1.6 mm arrowhead and adjacent node borders.
    return s

def byol():
    s=Canvas(174,63,'lineart','M05')
    s.text(35,5,'Online branch',role='panel',anchor='west')
    s.text(35,60,'Target branch',role='panel',anchor='west')
    s.node('image',10,32,13,17,r'Image\\$x$',kind='document')
    for suffix,y in [('o',18),('t',47)]:
        theta=r'\theta' if suffix=='o' else r'\xi'
        prime='' if suffix=='o' else r"^\prime"
        s.node('view'+suffix,37,y,18,12,r'$v'+prime+r'$',kind='document')
        s.node('enc'+suffix,67,y,27,13,r'Encoder\\$f_'+theta+r'$',kind='model')
        s.node('rep'+suffix,94,y,10,10,r'$y_'+theta+prime+r'$',kind='circle')
        s.node('proj'+suffix,116,y,23,13,r'Projector\\$g_'+theta+r'$',kind='model')
        s.node('z'+suffix,138,y,10,10,r'$z_'+theta+prime+r'$',kind='circle')
        for a,b in [('view','enc'),('enc','rep'),('rep','proj'),('proj','z')]:s.edge(a+suffix,b+suffix)
    s.node('predictor',160,18,23,13,r'Predictor\\$q_\theta$',kind='model',focus=True)
    s.node('sg',160,47,23,13,'Stop gradient',kind='box',role='small')
    s.node('loss',160,32,9,8,r'$\mathcal L$',kind='circle')
    s.edge('image','viewo',via=[(24,32),(24,18)])
    s.edge('image','viewt',via=[(24,32),(24,47)])
    s.text(26,23,r'$t$',role='small')
    s.text(26,41,r"$t^\prime$",role='small')
    s.edge('zo','predictor');s.edge('zt','sg')
    s.edge('predictor','loss','s','n');s.edge('sg','loss','n','s')
    s.edge('enco','enct','s','n',kind='ema');s.edge('projo','projt','s','n',kind='ema')
    s.text(77,32,'EMA',role='small');s.text(126,32,'EMA',role='small')
    s.text(94,5,'Representation',role='small',width=25)
    return s

def simclr():
    s=Canvas(83,91,'lineart','M07')
    s.node('image',41.5,82,10,10,r'$x$',kind='circle')
    for side,x,index in [('i',18,'i'),('j',65,'j')]:
        s.node('view'+side,x,65,12,12,rf'$\widetilde x_{index}$',kind='circle')
        s.node('enc'+side,x,49,22,10,r'$f(\cdot)$',kind='model')
        s.node('rep'+side,x,35,10,10,rf'$h_{index}$',kind='circle')
        s.node('proj'+side,x,22,22,10,r'$g(\cdot)$',kind='model')
        s.node('z'+side,x,9,9,9,rf'$z_{index}$',kind='circle')
        s.edge('image','view'+side,'n','s')
        for a,b in [('view','enc'),('enc','rep'),('rep','proj'),('proj','z')]:
            s.edge(a+side,b+side,'n','s')
    s.node('loss',41.5,9,13,10,r'$\mathcal L$',kind='circle')
    s.edge('zi','loss');s.edge('zj','loss','w','e')
    s.text(41.5,20,'Contrastive loss',role='small')
    s.text(41.5,35,'Representation',role='small',width=28)
    s.text(41.5,49,'Shared weights',role='small',width=23)
    s.text(23,76,r'$t\sim\mathcal T$',role='small')
    s.text(61,76,r"$t^\prime\sim\mathcal T$",role='small')
    return s

def dino():
    s=Canvas(83,105,'standard','M08')
    s.node('image',41.5,96,10,10,r'$x$',kind='circle')
    for side,x,i in [('s',19,1),('t',64,2)]:
        s.node('view'+side,x,80,10,10,rf'$x_{i}$',kind='circle')
        s.node('enc'+side,x,63,30,13,
               r'Student $g_{\theta_s}$' if side=='s' else r'Teacher $g_{\theta_t}$',
               kind='model',fill='bluesoft' if side=='s' else 'tealsoft',color='blue' if side=='s' else 'teal')
        s.node('softmax'+side,x,34,30,12,
               r'$\operatorname{softmax}(\cdot/\tau_s)$' if side=='s' else r'$\operatorname{softmax}(\cdot/\tau_t)$',
               fill='paper',role='small')
        s.node('p'+side,x,18,10,10,rf'$p_{i}$',kind='circle')
        s.edge('image','view'+side,'n','s');s.edge('view'+side,'enc'+side,'n','s')
        s.edge('softmax'+side,'p'+side,'n','s')
    s.node('center',64,49,29,9,'Centering',fill='tealsoft',color='teal')
    s.node('loss',41.5,5,33,8,r'Loss $=-p_2\log p_1$',color='teal',fill='tealsoft',focus=True,role='small')
    s.edge('encs','softmaxs','n','s');s.edge('enct','center','n','s');s.edge('center','softmaxt','n','s')
    s.edge('encs','enct',kind='ema',color='teal');s.text(41.5,58,'EMA',role='small',color='teal')
    s.edge('ps','loss','n','w',via=[(19,5)],color='blue')
    s.edge('pt','loss','n','e',via=[(64,5)],color='teal')
    s.path([(62.5,9.5),(65.5,8.5)],color='teal',lw=.7)
    s.path([(62.5,11),(65.5,10)],color='teal',lw=.7)
    s.text(72,10,'sg',role='small',color='teal')
    return s

BUILDERS={'M01':('transformer',transformer),'M02':('vit',vit),'M03':('mae',mae),'M04':('ijepa',ijepa),
          'M05':('byol',byol),'M06':('moco',moco),'M07':('simclr',simclr),'M08':('dino',dino),
          'M09':('clip',clip),'M10':('unet',unet),'M11':('nerf',nerf),'M12':('ldm',ldm)}

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--case',choices=['all',*BUILDERS],default='all')
    parser.add_argument('--engine',default='pdflatex')
    parser.add_argument('--tex-env',type=Path)
    parser.add_argument('--font-profile',default='paper-serif')
    parser.add_argument('--paper-fonts',type=Path)
    args=parser.parse_args()
    cases=list(BUILDERS) if args.case=='all' else [args.case]
    for case in cases:
        slug,builder=BUILDERS[case];directory=ROOT/(case+'_'+slug)
        result=build_case(directory,builder(),engine=args.engine,tex_env=args.tex_env,
                          font_profile=args.font_profile,paper_fonts=args.paper_fonts)
        print(case,result['status'],flush=True)

if __name__=='__main__':main()
