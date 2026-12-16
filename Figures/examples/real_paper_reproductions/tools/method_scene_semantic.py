"""Object/action illustrations of real paper figures with a native TeX text layer.

The visible metaphor has explicit scientific roles and identity-preserving
transitions. It does not grant a style classification or a quality approval.
All photo patches are unchanged source assets; painted geometry is conceptual.
"""
from __future__ import annotations
import json
import math
import re
from pathlib import Path
from method_renderer import Canvas, coord

INK = {
    'ink':'373B38', 'muted':'69716B', 'edge':'B8BFB5', 'paper':'FFFEF8',
    'green':'326D5D', 'greenlight':'DDEBDD', 'greenmid':'9FC1A5',
    'orange':'A3622F', 'orangelight':'F4DEC3', 'orangemid':'D7AA70',
    'blue':'3D718A', 'bluelight':'DFECF0', 'red':'A45355', 'redlight':'F2DDDC',
    'blank':'EDEEE8', 'white':'FFFFFF', 'shadow':'D9DDD3', 'mutedlight':'ECEDEA',
}


def curve(source):
    tokens = re.findall(r'[MmLlHhVvCcQqZz]|[-+]?(?:\d*\.\d+|\d+\.?)(?:[eE][-+]?\d+)?', source)
    i=0; command=None; current=(0.,0.); origin=None; first=None; tangent=None; out=[]
    sizes={'M':2,'L':2,'H':1,'V':1,'C':6,'Q':4,'Z':0}
    while i < len(tokens):
        if tokens[i].isalpha(): command=tokens[i]; i+=1
        if command is None: raise ValueError('Path command missing')
        op=command.upper(); rel=command.islower(); n=sizes[op]
        if op=='Z': out.append('-- cycle'); current=origin; command=None; continue
        values=list(map(float,tokens[i:i+n])); i+=n
        if len(values)!=n: raise ValueError('Incomplete path')
        def point(a,b): return (a+current[0],b+current[1]) if rel else (a,b)
        if op in ('M','L'):
            end=point(*values)
            if op=='M':
                out.append(coord(end)); origin=end; first=end if first is None else first
                command='l' if rel else 'L'
            else:
                out.append('-- '+coord(end)); tangent=(end[0]-current[0],end[1]-current[1])
        elif op in ('H','V'):
            end=((current[0]+values[0] if rel else values[0]),current[1]) if op=='H' else (current[0],(current[1]+values[0] if rel else values[0]))
            out.append('-- '+coord(end)); tangent=(end[0]-current[0],end[1]-current[1])
        else:
            if op=='C': a=point(*values[:2]); b=point(*values[2:4]); end=point(*values[4:6])
            else:
                q=point(*values[:2]); end=point(*values[2:4])
                a=(current[0]+2*(q[0]-current[0])/3,current[1]+2*(q[1]-current[1])/3)
                b=(end[0]+2*(q[0]-end[0])/3,end[1]+2*(q[1]-end[1])/3)
            out.append('.. controls '+coord(a)+' and '+coord(b)+' .. '+coord(end))
            tangent=(end[0]-b[0],end[1]-b[1])
        current=end
    return ' '.join(out),first,current,tangent


class SemanticCanvas(Canvas):
    def __init__(self,case_id,height):
        super().__init__(174,height,'handdrawn',case_id)
        self.ports={}; self.transitions=[]
        for key,value in INK.items(): self.raw(r'\definecolor{SFWS'+key+'}{HTML}{'+value+'}%')

    def ink(self,k): return 'SFWS'+k

    def draw(self,d,stroke='ink',fill=None,lw=.65,opacity=1,dash=False):
        p,first,last,tan=curve(d)
        opts=['line cap=round','line join=round',f'line width={lw}pt',f'opacity={opacity}',
              'draw='+self.ink(stroke) if stroke else 'draw=none']
        if fill: opts.append('fill='+self.ink(fill))
        if dash: opts.append('dash pattern=on 1.1mm off .8mm')
        self.raw(r'\path['+','.join(opts)+'] '+p+';')
        return first,last,tan

    def label(self,x,y,text,size=8,color='ink',anchor='center',bold=False,math=False):
        font=(r'\FigMathFont' if math else r'\FigLabelFont')+rf'\fontsize{{{size}}}{{{size*1.16}}}\selectfont'
        if bold: font+=r'\bfseries'
        self.raw(r'\node[inner sep=0pt,align=center,anchor='+anchor+',text='+self.ink(color)+',font={'+font+'}] at '+coord((x,y))+' {'+text+'};')
        self.texts.append({'position_mm':[x,y],'text_tex':text,'font_size_tex_pt':size,
                           'role':'native_math' if math else 'native_label','anchor':anchor})

    def register(self,key,kind,box,ports,role,identity=None):
        if key in self.nodes: raise ValueError('Duplicate object '+key)
        x,y,w,h=box; self.ports[key]=ports
        self.nodes[key]={'id':key,'kind':kind,'center_mm':[x+w/2,y+h/2],
                         'size_mm':[w,h],'ports_mm':ports,'scientific_role':role,
                         'persistent_identity':identity}

    def arrow(self,a,ap,b,bp,d=None,color='ink',lw=.65,kind='data',heads=True):
        start=self.ports[a][ap]; end=self.ports[b][bp]
        d=d or f'M{start[0]},{start[1]} L{end[0]},{end[1]}'
        first,last,tangent=self.draw(d,color,lw=lw,dash=kind=='identity')
        if math.dist(first,start)>1e-5 or math.dist(last,end)>1e-5:
            raise ValueError(f'Object port mismatch {a}:{ap} -> {b}:{bp}')
        if heads:
            tx,ty=tangent; norm=math.hypot(tx,ty)
            if norm<1e-6: raise ValueError('Degenerate arrow tangent')
            ux,uy=tx/norm,ty/norm; vx,vy=-uy,ux; x,y=end
            self.draw(f'M{x-1.7*ux+.65*vx},{y-1.7*uy+.65*vy} L{x},{y} L{x-1.7*ux-.65*vx},{y-1.7*uy-.65*vy}',color,lw=lw)
        self.edges.append({'source':a,'source_port':ap,'target':b,'target_port':bp,
                           'source_xy_mm':start,'target_xy_mm':end,'path':d,'kind':kind,
                           'endpoint_check':'PASS','color_role':color})

    def dot(self,x,y,r=.6,color='ink',fill=None):
        self.raw(r'\path[draw='+self.ink(color)+',fill='+self.ink(fill or color)+',line width=.45pt] '+coord((x,y))+f' circle[radius={r}mm];')

    def card(self,key,x,y,w,h,fill='paper',color='ink',role='scientific state',identity=None):
        self.draw(f'M{x+.45},{y+.2} Q{x+w*.55},{y-.22} {x+w-.15},{y+.25} L{x+w+.1},{y+h-.35} Q{x+w*.5},{y+h+.18} {x+.1},{y+h-.05} Z',color,fill,.55)
        ports={'left':(x+.2,y+h/2),'right':(x+w,y+h/2),'top':(x+w/2,y+.07),'bottom':(x+w/2,y+h+.08)}
        self.register(key,'card', (x,y,w,h),ports,role,identity)

    def label_card(self,key,x,y,w,h,label,color='orange',fill=None,size=8.0,role='text-defined class',identity=None):
        self.card(key,x,y,w,h,fill or (color+'light'),color,role,identity)
        self.label(x+w/2,y+h/2,label,size,color)

    def photo(self,key,path,x,y,w,h,identity,stack=False):
        if stack:
            for d in [1.6,.8]: self.draw(f'M{x+d},{y-d} L{x+w+d},{y-d+.15} L{x+w+d},{y+h-d} L{x+d},{y+h-d} Z','edge','paper',.4)
        self.card(key,x-.7,y-.7,w+1.4,h+2.4,'paper','green','Unchanged source photograph',identity)
        self.raw(r'\node[inner sep=0pt,anchor=north west] at '+coord((x,y))+' {'+rf'\includegraphics[width={w}mm,height={h}mm]{{\detokenize{{{path}}}}}'+'};')
        self.assets.append({'path':path,'position_mm':[x,y],'size_mm':[w,h],'transform':'uniform scale only; source bytes unchanged'})

    def press(self,key,x,y,w,h,label,color='green',identity=None):
        # The entering card is compressed into a representation tag: rollers,
        # a lower output lip and a compact upper housing carry that action.
        self.draw(f'M{x+2},{y+h-1} L{x+w-1},{y+h-1.1} L{x+w},{y+h+.5} L{x+.5},{y+h+.7} Z',color,color+'light',.6)
        self.draw(f'M{x+1.5},{y+h-1} L{x+1.7},{y+3} Q{x+w*.45},{y-.5} {x+w-1.5},{y+2.4} L{x+w-1},{y+h-1}',color,color+'light',.7)
        self.draw(f'M{x+.2},{y+h*.66} Q{x+w*.47},{y+h*.61} {x+w+.7},{y+h*.65}',color,lw=2)
        self.draw(f'M{x+.4},{y+h*.66} Q{x+w*.47},{y+h*.61} {x+w+.5},{y+h*.65}','paper',lw=.7)
        self.draw(f'M{x+2.4},{y+3.2} Q{x+w*.55},{y+1.5} {x+w-2.6},{y+3.1}',color,lw=.45)
        if w >= 18: self.dot(x+w-3,y+5.2,.7,color,'paper')
        self.label(x+w/2,y+h*.32,label,8.0,color,bold=True)
        self.register(key,'representation_press',(x,y,w,h),
                      {'left':(x+.2,y+h*.66),'right':(x+w+.7,y+h*.65),
                       'top':(x+w/2,y+1.4),'bottom':(x+w/2,y+h+.7)},
                      'Learned encoder or decoder transforms the entering representation',identity)

    def board(self,key,x,y,rows,cols,cell,selected=(),color='green'):
        w=cols*cell; h=rows*cell
        self.draw(f'M{x-.8},{y-.9} Q{x+w*.5},{y-1.4} {x+w+1},{y-.7} L{x+w+.8},{y+h+.9} Q{x+w*.5},{y+h+1.2} {x-.8},{y+h+.8} Z','edge','paper',.5)
        children=[]
        for i in range(rows*cols):
            xx=x+(i%cols)*cell; yy=y+(i//cols)*cell
            k=key+'_'+str(i); active=i in selected
            self.card(k,xx+.18,yy+.18,cell-.4,cell-.4,color+'light' if active else 'blank',color if active else 'edge','Spatial token slot',str(i))
            children.append(k)
        self.register(key,'spatial_board',(x-.8,y-.9,w+1.8,h+1.9),
                      {'left':(x-.8,y+h/2),'right':(x+w+.9,y+h/2),
                       'top':(x+w/2,y-1),'bottom':(x+w/2,y+h+1)},
                      'Identity-preserving restoration to original spatial positions')
        self.nodes[key]['children']=children
        self.nodes[key]['selected_positions_0based']=list(selected)

    def transition(self,identity,source,target,action):
        self.transitions.append({'persistent_identity':identity,'source_object':source,'target_object':target,'scientific_action':action})

    def finish(self,directory):
        scene=super().finish(directory)
        metadata={'case_id':self.case_id,'semantic_transitions':self.transitions,
                  'explicit_port_edges':self.edges,'renderer_preset_is_not_style_approval':True,
                  'all_edges_match_declared_ports':True,'release_count_eligible':False}
        (Path(directory)/'object_actions.json').write_text(json.dumps(metadata,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
        return scene


def mae(directory=None):
    c=SemanticCanvas('M03',66)
    c.label(2,4,'a  Encode the visible pieces',8.7,bold=True,anchor='west')
    c.label(87,4,'b  Restore positions and predict pixels',8.7,bold=True,anchor='west')
    c.photo('masked_photo','assets/source_xref_49.png',3,20,26,26,'MAE source flamingo')
    c.label(16,51,'Masked image',8.0)
    visible=[]
    for j,xref in enumerate(range(51,59)):
        xx=34+(j%2)*5.1; yy=13+(j//2)*7.5
        c.card('piece_back_'+str(j),xx-.3,yy-.3,4.7,4.7,'paper','green','Visible source patch',str(j))
        c.raw(r'\node[inner sep=0pt,anchor=north west] at '+coord((xx,yy))+' {'+rf'\includegraphics[width=4.1mm,height=4.1mm]{{assets/source_xref_{xref}.jpeg}}'+'};')
        c.assets.append({'path':f'assets/source_xref_{xref}.jpeg','position_mm':[xx,yy],'size_mm':[4.1,4.1],'source_patch_identity':j,'transform':'uniform scale only'})
        visible.append('piece_back_'+str(j))
    c.register('visible_pieces','visible_patch_group',(33.5,12.5,10.5,28),{'left':(33.5,26.5),'right':(44,26.5)},'Only visible patches enter the encoder')
    c.nodes['visible_pieces']['children']=visible
    c.label(38.7,46.7,'Visible',8.0,'green')
    c.press('encoder',48,15,20,29,'Encoder','green','MAE encoder')
    c.label(58,50.8,'Visible only',8.0,'green')
    for j in range(8):
        c.card('encoded_'+str(j),73,12.6+j*4.2,5.2,3.4,'greenlight','green','Encoded visible patch',str(j))
        c.draw(f'M74,{13.8+j*4.2} l2.7,.05','green',lw=.5)
    c.register('encoded_set','latent_cards',(73,12.6,5.2,32.8),{'left':(73,29),'right':(78.3,29)},'Eight encoded visible-patch identities')
    positions=[2,6,9,10,12,15,19,22]
    c.board('restored',87.8,20,5,5,4.3,positions)
    c.label(98.5,15.5,'Spatial order',8.0,'green')
    for j in range(3):
        c.card('mask_'+str(j),90+j*.8,53-j*.7,6,6,'blank','muted','Shared learned mask-token copies')
    c.register('mask_tokens','learned_mask_stack',(90,51.6,7.6,7.4),{'top':(94.6,51.67),'right':(97.6,55.2)},'Mask tokens join after the encoder')
    c.label(102,56,'Mask tokens',8.0,'muted',anchor='west')
    c.press('decoder',116,22,15,19,'Decoder','orange','MAE lightweight decoder')
    c.label(124,49.8,'Lightweight',8.0,'orange')
    c.board('predictions',137.5,23.5,5,5,3.1,list(range(25)),'red')
    c.label(145.2,18.0,'Predictions',8.0,'red')
    c.photo('target','assets/source_xref_50.png',157,20,15,15,'MAE source target')
    c.label(164.5,15.5,'Target',8.0)
    c.card('loss',140,53,25,8,'redlight','red','Pixel reconstruction loss at masked positions')
    c.label(152.5,57,r'$\mathcal L_{\rm mask}$',9,'red',math=True)
    c.arrow('masked_photo','right','visible_pieces','left','M29.7,33.5 Q31.6,31.5 33.5,26.5','green')
    c.arrow('visible_pieces','right','encoder','left',color='green')
    c.arrow('encoder','right','encoded_set','left',color='green')
    c.arrow('encoded_set','right','restored','left',color='green')
    c.arrow('mask_tokens','top','restored','bottom','M94.6,51.67 Q96.9,47.5 98.55,42.5','muted')
    c.arrow('restored','right','decoder','left',color='green')
    c.arrow('decoder','right','predictions','left',color='orange')
    c.arrow('predictions','bottom','loss','top','M145.25,40 Q145.25,48.5 152.5,53.07','red')
    c.arrow('target','bottom','loss','right','M164.5,36.78 Q170.3,47 165,57','red')
    for j,pos in enumerate(positions):
        c.transition(str(pos),'piece_back_'+str(j),'encoded_'+str(j),'Encode visible source patch')
        c.transition(str(pos),'encoded_'+str(j),'restored_'+str(pos),'Restore original spatial identity')
    c.transitions.append({'scientific_action':'Predict pixels at every patch and compare only masked positions','source_object':'restored','target_object':'loss'})
    return c


def clip(directory=None):
    c=SemanticCanvas('M09',98)
    c.label(2,4,'a  Learn paired representations',8.7,bold=True,anchor='west')
    c.label(77,4,'b  Make classes from text',8.7,bold=True,anchor='west')
    c.label(77,57,'c  Recognize a new image',8.7,bold=True,anchor='west')
    c.draw('M72,8 Q71.2,47 72,94','edge',lw=.45)
    c.photo('train_image','assets/source_xref_113.png',3,14,16,16,'CLIP training puppy',True)
    c.card('train_text',25,14,38,15,'paper','orange','A real text paired with the photograph','CLIP training puppy pair')
    c.label(44,21.5,r'Pepper the\\aussie pup',8.0,'orange')
    c.draw('M12,33 Q11,35 15,35 L42,35 Q44,35 44,32','muted',lw=.55)
    c.label(29,32.6,'paired',8.0,'muted')
    c.press('image_encoder',4,39,23,17,r'Image\\encoder','green','CLIP image encoder')
    c.press('text_encoder',39,39,23,17,r'Text\\encoder','orange','CLIP text encoder')
    c.arrow('train_image','bottom','image_encoder','top',color='green')
    c.arrow('train_text','bottom','text_encoder','top',color='orange')
    c.draw('M17,68 Q37,66.8 61,68 L61,94 Q38,95 17,94 Z','edge','paper',.6)
    for j,l in enumerate(['1','2','3','N']):
        c.label(26+j*9,65.5,rf'$T_{{{l}}}$',8,'orange',math=True)
        c.label(13.1,73+j*6,rf'$I_{{{l}}}$',8,'green',math=True)
    for i in range(4):
        for j in range(4):
            c.card(f'pair_{i}_{j}',21.8+j*9,70.2+i*6,8.1,5.4,'greenlight' if i==j else 'white','green' if i==j else 'edge','Pair identity, not a numerical similarity score',f'{i}:{j}')
            if i==j:c.draw(f'M{24+j*9},{73.1+i*6} l.9,.8 l2,-2','green',lw=.6)
    c.register('pair_board','paired_similarity_board',(17,68,44,26),{'top':(50,67.4),'left':(17,82),'image':(18,69.4)},'Match the diagonal of the cross-modal similarity matrix')
    c.arrow('image_encoder','bottom','pair_board','image','M15.5,56.7 Q10.4,61.6 18,69.4','green')
    c.arrow('text_encoder','bottom','pair_board','top','M50.5,56.7 Q53,60 50,67.4','orange')
    c.label(35,60.8,r'$I_i^{\mathsf T}T_j$',8.0,'ink',math=True)
    for j,word in enumerate(['plane','car','dog','bird']):
        c.label_card('class_'+word,77,11+j*7.6,17,6.3,word,'orange',size=8.0,identity=word)
    c.register('classes','class_cards',(77,11,17,29.1),{'right':(94,25.5)},'Class names define candidate descriptions')
    c.card('prompt',99,16,29,16,'paper','orange','Prompt applied separately to each class')
    c.label(113.5,24,r'A photo of\\a \{label\}.',8.0,'orange')
    c.press('shared_text_encoder',136,14,29,20,r'Text encoder','orange','CLIP text encoder')
    c.arrow('classes','right','prompt','left',color='orange')
    c.arrow('prompt','right','shared_text_encoder','left',color='orange')
    for j,word in enumerate(['plane','car','dog','bird']):
        c.label_card('feature_'+word,100+j*17.8,43,16.5,6.4,rf'$T_{{\rm {word}}}$','orange',size=8.0,role='Text feature used as a classifier',identity=word)
        c.transition(word,'class_'+word,'feature_'+word,'Encode its prompted text with the learned text encoder')
    c.register('text_classifier','classifier_cards',(100,43,69.9,6.4),{'top':(150.5,43.07),'bottom':(143.3,49.48)},'Text-defined classifier features')
    c.arrow('shared_text_encoder','bottom','text_classifier','top',color='orange')
    c.photo('query_image','assets/source_xref_114.png',77,65,18,18,'CLIP test dog')
    c.press('shared_image_encoder',101,64,25,22,r'Image\\encoder','green','CLIP image encoder')
    c.arrow('query_image','right','shared_image_encoder','left',color='green')
    c.card('query_feature',130,72,8,7,'greenlight','green','Encoded query image','query I')
    c.label(134,75.5,r'$I$',9,'green',math=True)
    c.arrow('shared_image_encoder','right','query_feature','left',color='green')
    c.draw('M143,66 L171,65.8 L171,84 L143,84.3 Z','edge','paper',.55)
    for j,word in enumerate(['plane','car','dog','bird']):
        yy=68.2+j*4.0
        if word=='dog':
            c.draw(f'M144,{yy-1.8} L170,{yy-1.8} L170,{yy+1.8} L144,{yy+1.8} Z',None,'orangelight',.4)
        c.label(155.5,yy,rf'$I^{{\mathsf T}}T_{{\rm {word}}}$',8.0,'orange' if word=='dog' else 'ink',math=True)
        if word=='dog': c.draw(f'M166.6,{yy} l.8,.8 l1.7,-1.9','orange',lw=.7)
    c.register('similarity_rack','feature_comparison_rack',(143,66,28,18),{'left':(143,75),'top':(156,66),'bottom':(157,84.15)},'Compare the query with all text-defined classes; the dog exemplar is selected')
    c.arrow('query_feature','right','similarity_rack','left',color='green')
    c.arrow('text_classifier','bottom','similarity_rack','top','M143.3,49.48 Q156,54 156,66','orange')
    c.label(157,62.5,'Similarity',8.0)
    c.label_card('dog_prediction',145,89,25,7,'dog','green',size=8.6,role='Source illustration zero-shot prediction',identity='dog')
    c.arrow('similarity_rack','bottom','dog_prediction','top',color='green')
    c.transition('CLIP text encoder','text_encoder','shared_text_encoder','Reuse the same learned encoder')
    c.transition('CLIP image encoder','image_encoder','shared_image_encoder','Reuse the same learned encoder')
    c.transition('dog','feature_dog','dog_prediction','Select the text class matching the source test image')
    return c


BUILDERS={'M03':mae,'M09':clip}
