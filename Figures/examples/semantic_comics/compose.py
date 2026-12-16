"""Exact semantic-comic composition. Artwork never owns labels or topology."""
from __future__ import annotations

import json
import math
from pathlib import Path

PALETTE = {'ink':'263C45','muted':'63747C','rule':'CBD4D7','paper':'FAF7F0',
           'teal':'216F78','tealsoft':'E6F1F0','amber':'C27C22','ambersoft':'FAECCD',
           'blue':'406B9C','bluesoft':'EAF0F8','rose':'A85668','rosesoft':'F6E9ED',
           'gray':'8B979D','graysoft':'F2F4F5','white':'FFFFFF'}

def f(v):
    return f'{v:.3f}'.rstrip('0').rstrip('.') if isinstance(v, float) else str(v)

def pt(xy):
    return '('+','.join(f(v) for v in xy)+')'

class Scene:
    def __init__(self, case, height=106, style='comic'):
        self.case, self.height, self.style = case, height, style
        self.lines = [r'\begin{tikzpicture}[x=1mm,y=-1mm]',
                      rf'\path[use as bounding box] (0,0) rectangle (174,{height});']
        self.nodes, self.edges, self.illustrations, self.annotations = {}, [], [], []

    def raw(self, text):
        self.lines.append(text)

    def text(self, x, y, text, role='label', width=None, color='ink', bold=False,
             anchor='center', align='center'):
        font={'label':r'\FigLabelFont','small':r'\FigSmallFont','panel':r'\FigPanelFont',
              'math':r'\FigMathFont','symbol':r'\FigSymbolFont'}[role]
        if bold:font += r'\bfseries'
        if role=='panel':font+=r'\hyphenpenalty=10000\exhyphenpenalty=10000\relax'
        opts=f'anchor={anchor},align={align},inner sep=0pt,text={color},font={{{font}}}'
        if width:opts+=f',text width={f(width)}mm'
        self.raw(r'\node['+opts+'] at '+pt((x,y))+' {'+text+'};')
        self.annotations.append({'at_mm':[x,y],'text_tex':text,'role':role,'width_mm':width})

    def panel(self, x, w, letter, title, focus=False, bottom=87):
        fill='tealsoft!32!white' if focus else 'white'
        self.raw(rf'\draw[draw=rule,fill={fill},line width=0.45pt,rounded corners=1.2mm] '
                 f'({f(x)},2) rectangle ({f(x+w)},{f(bottom)});')
        self.text(x+3,7.5,f'({letter}) '+title,role='panel',anchor='west',width=w-6,align='left')
        self.raw(rf'\draw[rule,line width=0.35pt] ({f(x+3)},12) -- ({f(x+w-3)},12);')

    def node(self, key, x, y, w, h, label, color='ink', fill='white', focus=False,
             role='label', kind='state', rounded=0.9):
        if key in self.nodes:raise ValueError('Duplicate node '+key)
        font={'label':r'\FigLabelFont','small':r'\FigSmallFont','math':r'\FigMathFont',
              'symbol':r'\FigSymbolFont'}[role]
        if focus:font+=r'\bfseries'
        self.raw(r'\node[draw='+color+',fill='+fill+rf',line width={0.8 if focus else 0.5}pt,'
                 f'rounded corners={rounded}mm,minimum width={f(w)}mm,minimum height={f(h)}mm,'
                 f'text width={f(w-2.2)}mm,inner sep=0.65mm,outer sep=0pt,align=center,'
                 'font={'+font+'},text=ink] ('+key+') at '+pt((x,y))+' {'+label+'};')
        self.nodes[key]={'id':key,'center_mm':[x,y],'width_mm':w,'height_mm':h,
                         'label_tex':label,'kind':kind,'color':color,'fill':fill}
        return key

    def port(self, key, side, offset=0):
        n=self.nodes[key];x,y=n['center_mm'];w,h=n['width_mm'],n['height_mm']
        if n['kind']=='graph_node':
            r=w/2
            if abs(offset)>r:raise ValueError('Circle port outside radius')
            extent=math.sqrt(r*r-offset*offset)
            return {'east':(x+extent,y+offset),'west':(x-extent,y+offset),
                    'north':(x+offset,y-extent),'south':(x+offset,y+extent)}[side]
        return {'east':(x+w/2,y+offset),'west':(x-w/2,y+offset),
                'north':(x+offset,y-h/2),'south':(x+offset,y+h/2)}[side]

    def edge(self, src, dst, start='east', end='west', via=(), color='ink',
             kind='data', source_offset=0,target_offset=0,arrow=True, width=0.6):
        a=self.port(src,start,source_offset);b=self.port(dst,end,target_offset)
        points=[a,*via,b]
        dash=',dashed' if kind in ('update','control') else ''
        tip=',-{Latex[length=1.8mm,width=1.15mm]}' if arrow else ''
        self.raw(rf'\draw[draw={color},line width={width}pt,line join=round{dash}{tip}] '
                 +' -- '.join(pt(v) for v in points)+';')
        self.edges.append({'source':src,'target':dst,'source_port':start,
                           'target_port':end,'points_mm':points,'kind':kind,'color':color})

    def bridge(self,x,y,over_color,under_color,under_kind='data',radius=0.8,width=0.6):
        """An explicit horizontal overpass at a known non-junction crossing."""
        self.raw(r'\draw[white,line width=2.5pt] '+pt((x-radius,y))+' -- '+pt((x+radius,y))+';')
        dash=',dashed' if under_kind in ('control','update') else ''
        self.raw(rf'\draw[{under_color},line width=0.6pt{dash}] '+pt((x,y-radius-0.7))+' -- '+pt((x,y+radius+0.7))+';')
        arc=pt((x-radius,y))+rf' arc[start angle=180,end angle=0,radius={radius}mm];'
        self.raw(r'\draw[white,line width=2.2pt] '+arc)
        self.raw(rf'\draw[{over_color},line width={width}pt] '+arc)
        self.annotations.append({'non_junction_bridge_mm':[x,y],'horizontal_over':over_color,
                                 'vertical_under':under_color,'radius_mm':radius})

    def asset(self, name, x, y, w, h, role):
        self.illustrations.append({'asset':name,'center_mm':[x,y],'max_size_mm':[w,h],
                                   'semantic_role':role,'style':self.style})
        if self.style=='comic':
            self.raw(r'\node[inner sep=0pt] at '+pt((x,y))+' {'
                     +rf'\includegraphics[width={w}mm,height={h}mm,keepaspectratio]'
                     +'{assets/'+name+'.png}};')
        elif self.style=='lineart':
            # A native vector role glyph, not a raster conversion of the illustration.
            self.raw(rf'\begin{{scope}}[shift={{{pt((x,y))}}}]')
            self.raw(r'\draw[ink,line width=0.65pt,rounded corners=1mm,fill=white] (-6,-8) rectangle (6,1);')
            self.raw(r'\draw[ink,line width=0.55pt] (-2.8,-3.7) -- (-1.3,-3.7) (1.3,-3.7) -- (2.8,-3.7);')
            self.raw(r'\draw[ink,line width=0.65pt,rounded corners=1mm,fill=white] (-5,2) rectangle (5,9);')
            if name=='evidence_checker':
                self.raw(r'\draw[teal,line width=0.8pt,fill=white] (5,4) circle (3); \draw[teal,line width=0.8pt] (7.1,6.1)--(10,9);')
            elif name=='memory_reader':
                self.raw(r'\draw[teal,line width=0.65pt,fill=white] (-12,3) rectangle (-6,10); \draw[teal] (-11,5)--(-7,5) (-11,7)--(-7,7);')
            else:
                self.raw(r'\draw[teal,line width=0.65pt,fill=white] (6,3) rectangle (13,10); \draw[amber,line width=0.9pt] (5,9)--(10,3);')
            self.raw(r'\end{scope}')
        else:
            self.raw(r'\node[draw=ink,fill=graysoft,rounded corners=1mm,line width=0.6pt,'
                     rf'minimum width=29mm,text width={w-2.2}mm,minimum height=16mm,align=center,font=\FigLabelFont] at '
                     +pt((x,y))+' {'+role+'};')

    def token(self,key,x,y,text,color='teal',fill='tealsoft',w=10,h=9,focus=False):
        return self.node(key,x,y,w,h,text,color,fill,focus,kind='token')

    def dot(self,key,x,y,label,color='teal',fill='tealsoft',radius=5):
        self.raw(rf'\node[circle,draw={color},fill={fill},line width=0.8pt,'
                 f'minimum size={2*radius}mm,inner sep=0pt,outer sep=0pt,font='+r'\FigLabelFont]'
                 +' ('+key+') at '+pt((x,y))+' {'+label+'};')
        self.nodes[key]={'id':key,'center_mm':[x,y],'width_mm':2*radius,'height_mm':2*radius,
                         'label_tex':label,'kind':'graph_node','color':color,'fill':fill}

    def finish(self, directory):
        directory=Path(directory);directory.mkdir(parents=True,exist_ok=True)
        self.raw(r'\end{tikzpicture}')
        (directory/'figure.tex').write_text('\n'.join(self.lines)+'\n',encoding='utf-8',newline='\n')
        spec={'case':self.case,'style':self.style,'canvas_mm':[174,self.height],
              'nodes':list(self.nodes.values()),'edges':self.edges,
              'illustrations':self.illustrations,'annotations':self.annotations}
        (directory/'composition.json').write_text(json.dumps(spec,ensure_ascii=False,indent=2)+'\n',
                                                  encoding='utf-8',newline='\n')
        return spec


def memory_agent(style):
    s=Scene('memory_agent',104,style)
    for x,l,t,focus in [(2,'a','Recall relevant context',True),(61,'b','Act with context',False),(120,'c','Write the new episode',True)]:
        s.panel(x,52,l,t,focus)
    for name,x,role in [('memory_reader',28,'Memory reader'),('draft_writer',87,'Action policy'),('evidence_checker',146,'Episode writer')]:
        s.asset(name,x,28,35,25,role)
    s.node('goal',15,47,20,9,r'Goal $g_t$')
    s.node('obs',40,47,21,9,r'Input $o_t$')
    s.node('retrieve',28,62,34,10,'Retrieve episodes','teal','tealsoft',True)
    s.node('memory',28,79,39,10,r'Memory $M_t$','teal','tealsoft',True)
    s.node('context',87,47,39,12,r'Context $(g_t,o_t,R_t)$','teal','tealsoft')
    s.node('policy',87,62,35,10,r'Policy $\pi_\theta$')
    s.node('action',87,79,29,9,r'Action $a_t$','amber','ambersoft')
    s.node('tool',146,47,39,9,'Tool / environment')
    s.node('newobs',146,62,39,10,r'Observation $o_{t+1}$')
    s.node('episode',146,79,41,10,r'Store $(o_t,a_t,o_{t+1})$','teal','tealsoft',True)
    s.edge('goal','retrieve','south','north',via=[(15,54),(23,54)],target_offset=-5)
    s.edge('obs','retrieve','south','north',via=[(40,54),(33,54)],target_offset=5)
    s.edge('memory','retrieve','north','south',color='teal')
    s.edge('retrieve','context',via=[(57,62),(57,47)],color='teal',width=0.8)
    s.edge('context','policy','south','north')
    s.edge('policy','action','south','north')
    s.edge('action','tool',via=[(116,79),(116,47)],color='amber')
    s.edge('tool','newobs','south','north')
    s.edge('newobs','episode','south','north')
    s.edge('episode','memory','south','south',via=[(146,94),(28,94)],color='teal',kind='update',width=0.8)
    s.text(87,99,'Append episode',role='small',color='teal')
    return s


def speculative_decoding(style):
    s=Scene('speculative_decoding',99,style)
    for x,l,t,focus in [(2,'a','Draft a short continuation',False),(61,'b','Score in parallel',True),(120,'c','Commit the next tokens',False)]:
        s.panel(x,52,l,t,focus,bottom=94)
    for n,x,r in [('draft_writer',28,'Draft model $q$'),('evidence_checker',87,'Target model $p$'),('draft_writer',146,'Prefix writer')]:
        s.asset(n,x,28,34,25,r)
    s.node('prefix',28,47,42,9,r'Prefix $y_{<t}$')
    s.node('draft',28,61,42,10,r'Draft model $q$')
    for j,x in enumerate([10,22,34,46],1):s.token('draft'+str(j),x,79,rf'$\tilde y_{j}$',fill='paper',color='ink',w=8)
    s.edge('prefix','draft','south','north')
    s.edge('draft','draft1','south','north',via=[(28,69),(10,69)])
    for j in range(1,4):s.edge('draft'+str(j),'draft'+str(j+1))
    s.raw(r'\draw[rule,line width=0.4pt,rounded corners=0.7mm] (3,72.5) rectangle (53,85.5);')
    s.nodes['proposal']={'id':'proposal','center_mm':[28,79],'width_mm':50,'height_mm':13,
        'kind':'token_sequence','children':['draft1','draft2','draft3','draft4'],'label_tex':r'$\tilde y_{1:k}$'}
    s.node('target',87,47,43,9,r'Target pass $p_{1:k+1}$','teal','tealsoft',True)
    s.node('test',87,63,43,10,'Accept the longest prefix','teal','tealsoft',True)
    s.edge('proposal','target',via=[(57,79),(57,47)])
    s.edge('target','test','south','north')
    s.node('reject',75,81,22,10,r'First\\rejection','amber','ambersoft',role='small')
    s.node('all',100,81,21,10,r'All $k$\\accepted','teal','tealsoft',role='small')
    s.edge('test','reject','south','north',source_offset=-7,via=[(80,72),(75,72)],color='amber')
    s.edge('test','all','south','north',source_offset=7,via=[(94,72),(100,72)],color='teal')
    s.node('correct',146,48,43,10,'Sample a residual token','amber','ambersoft')
    for j,(x,lab,c,fill) in enumerate([(132,r'$\tilde y_1$','teal','tealsoft'),(145,r'$\tilde y_2$','teal','tealsoft'),(158,r'$y_3^*$','amber','ambersoft')]):
        s.token('commit'+str(j),x,66,lab,c,fill)
    s.node('extra',146,86,43,13,r'Commit $\tilde y_{1:k}$\\plus one token from $p_{k+1}$','teal','tealsoft',role='small')
    s.edge('reject','correct',start='south',via=[(75,90),(116,90),(116,48)],color='amber')
    s.edge('all','extra',via=[(114.5,81),(114.5,86)],color='teal')
    s.edge('correct','commit2','south','north',via=[(146,56),(158,56)],color='amber')
    s.text(145,74,r'Discard the suffix $\tilde y_{3:4}$',role='small',color='muted')
    s.bridge(116,86,'teal','amber')
    return s


def evidence_rag(style):
    s=Scene('evidence_rag',90,style)
    for x,l,t,focus in [(2,'a','Retrieve candidate passages',False),(61,'b','Bind claims to evidence',True),(120,'c','Write with citations',False)]:
        s.panel(x,52,l,t,focus,bottom=86)
    for n,x,r in [('memory_reader',28,'Passage retriever'),('evidence_checker',87,'Evidence selector'),('draft_writer',146,'Answer writer')]:
        s.asset(n,x,28,35,25,r)
    s.node('d2',28,47,39,9,r'Passage $d_2$','teal','tealsoft')
    s.node('d1',28,62,39,9,r'Passage $d_1$','amber','ambersoft')
    s.node('d3',28,77,39,9,r'Passage $d_3$','gray','graysoft')
    s.node('chosen2',73,47,16,10,r'$d_2$','teal','tealsoft')
    s.node('chosen1',73,69,16,10,r'$d_1$','amber','ambersoft')
    s.node('claim1',99,47,22,10,r'Claim $c_1$')
    s.node('claim2',99,69,22,10,r'Claim $c_2$')
    s.node('answer1',146,47,41,12,r'$c_1$ with $[d_2]$','teal','tealsoft',True)
    s.node('answer2',146,69,41,12,r'$c_2$ with $[d_1]$','amber','ambersoft',True)
    s.edge('d2','chosen2',color='teal')
    s.edge('d1','chosen1',via=[(57,62),(57,69)],color='amber')
    s.edge('chosen2','claim1',color='teal')
    s.edge('chosen1','claim2',color='amber')
    s.edge('claim1','answer1',color='teal',width=0.8)
    s.edge('claim2','answer2',color='amber',width=0.8)
    return s


def latent_execution(style):
    s=Scene('latent_execution',111,style)
    for x,l,t,focus in [(2,'a','Search in the world model',False),(61,'b','Execute the planned code',True),(120,'c','Observe the new state',False)]:
        s.panel(x,52,l,t,focus,bottom=91)
    for n,x,r in [('draft_writer',28,'World-model planner'),('memory_reader',87,'Code-conditioned executor'),('evidence_checker',146,'State observer')]:
        s.asset(n,x,28,35,25,r)
    s.node('goal',15,47,20,9,'Goal')
    s.node('obs',40,47,21,9,'Observation',role='small')
    s.node('search',28,63,42,10,'Model-based search')
    for j,x in enumerate([14,28,42],1):s.token('code'+str(j),x,82,rf'$\hat c_{j}$','teal','tealsoft',w=11,focus=j==2)
    s.edge('goal','search','south','north',via=[(15,54),(23,54)],target_offset=-5)
    s.edge('obs','search','south','north',via=[(40,54),(33,54)],target_offset=5)
    s.raw(r'\draw[rule,line width=0.4pt,rounded corners=0.7mm] (6.5,75.5) rectangle (49.5,89);')
    s.nodes['plan']={'id':'plan','center_mm':[28,82.25],'width_mm':43,'height_mm':13.5,
                     'kind':'ordered_plan','children':['code1','code2','code3'],
                     'active_child':'code2','label_tex':r'$\hat c_{1:H}$'}
    s.text(7,72,'Ordered plan',role='small',anchor='west',color='teal')
    s.edge('search','plan','south','north',color='teal')
    s.edge('code1','code2',color='teal')
    s.edge('code2','code3',color='teal')
    s.node('active',75,48,23,10,r'Code $\hat c_{j(t)}$','teal','tealsoft')
    s.node('state',100,48,21,10,r'State $s_t$','amber','ambersoft')
    s.node('executor',87,67,43,12,r'Executor $f_\theta$','teal','tealsoft',True)
    s.node('action',87,84,33,9,r'Action $u_t$','amber','ambersoft')
    s.edge('code2','active','south','west',via=[(28,96),(58.5,96),(58.5,48)],color='teal')
    s.edge('active','executor','south','north',via=[(75,56),(81,56)],target_offset=-6,color='teal')
    s.edge('state','executor','south','north',via=[(100,56),(93,56)],target_offset=6,color='amber')
    s.edge('executor','action','south','north')
    s.node('env',146,47,40,10,'Environment')
    s.node('newstate',146,65,40,10,r'New state $s_{t+1}$','amber','ambersoft')
    s.node('newobs',146,83,40,10,r'New observation $o_{t+1}$',role='small')
    s.edge('action','env',via=[(114,84),(114,45)],target_offset=-2,color='amber')
    s.edge('env','newstate','south','north')
    s.edge('env','newobs','east','north',via=[(169,47),(169,74),(146,74)])
    s.edge('newstate','state','west','east',via=[(117.5,65),(117.5,48)],color='amber',kind='control')
    s.edge('newobs','obs','east','east',via=[(170,83),(170,103),(55,103),(55,47)],color='muted',kind='update')
    s.text(108,107.5,'Next planning step',role='small',color='muted')
    s.bridge(114,48,'amber','amber')
    s.bridge(55,96,'teal','muted',under_kind='update',width=0.6)
    return s


def paged_cache(style):
    s=Scene('paged_cache',96,style)
    for x,l,t,focus in [(2,'a','Keep the logical sequence',False),(61,'b','Resolve block addresses',True),(120,'c','Read physical blocks',False)]:
        s.panel(x,52,l,t,focus,bottom=92)
    s.text(28,20,'Request A',bold=True)
    for j,x in enumerate([13,28,43]):s.token('a'+str(j),x,32,'A'+str(j),'teal','tealsoft',w=12,h=11,focus=j==1)
    s.text(28,49,'Request B',bold=True)
    for j,x in enumerate([20.5,35.5]):s.token('b'+str(j),x,61,'B'+str(j),'blue','bluesoft',w=12,h=11)
    s.node('b2',28,81,26,10,'Append B2','blue','bluesoft')
    mapping=[('A0',2,'teal'),('A1',5,'teal'),('A2',0,'teal'),('B0',4,'blue'),('B1',1,'blue')]
    for i,(name,slot,c) in enumerate(mapping):
        s.node('map'+name,87,24+12*i,43,9,rf'{name}\hspace{{8mm}}$\mapsto$\hspace{{8mm}}{slot}',c,
               'tealsoft' if c=='teal' else 'bluesoft',focus=name=='A1',role='small')
    layout={0:'A2',1:'B1',2:'A0',3:'free',4:'B0',5:'A1',6:'free',7:'free'}
    for slot,lab in layout.items():
        x=127.5+12*(slot%4);y=30 if slot<4 else 61
        c='teal' if lab.startswith('A') else 'blue' if lab.startswith('B') else 'gray'
        fill='tealsoft' if c=='teal' else 'bluesoft' if c=='blue' else 'white'
        s.token('slot'+str(slot),x,y,lab,c,fill,w=10,h=11,focus=slot==5)
        s.text(x-3,y-9,str(slot),role='small',color='muted')
    s.text(146,16,'Before append',role='small',color='muted')
    s.edge('a1','mapA1','south','west',via=[(28,41),(57,41),(57,36)],color='teal',width=0.8)
    s.edge('mapA1','slot5','east','north',via=[(116,36),(116,45),(139.5,45)],color='teal',width=0.8)
    s.node('mapB2',87,84,43,9,r'$+$ B2\hspace{5mm}$\mapsto$\hspace{5mm}3','blue','bluesoft',True,role='small')
    s.node('alloc',146,84,43,10,r'Slot 3: B2','blue','bluesoft',True)
    s.text(146,71,'After append',role='small',color='blue')
    s.edge('b2','mapB2',via=[(57,81),(57,84)],color='blue')
    s.edge('mapB2','alloc',color='blue')
    s.edge('slot3','alloc','east','north',via=[(170.5,30),(170.5,74),(156,74)],target_offset=10,color='blue',kind='update')
    return s


def graph_messages(style):
    s=Scene('graph_messages',94,style)
    for x,l,t,focus in [(2,'a','Gather the neighborhood',False),(61,'b','Weight each message',True),(120,'c','Update the center node',False)]:
        s.panel(x,52,l,t,focus,bottom=90)
    s.dot('n1',14,29,'A','teal','tealsoft',5.5)
    s.dot('n2',43,29,'B','amber','ambersoft',5.5)
    s.dot('n3',14,70,'C','blue','bluesoft',5.5)
    s.dot('center',36,53,r'$i$','ink','white',6)
    s.text(14,19,'2',role='symbol',color='teal')
    s.text(43,19,'6',role='symbol',color='amber')
    s.text(14,81,'4',role='symbol',color='blue')
    s.edge('n1','center','south','north',via=[(14,39),(32,39)],target_offset=-4,color='teal',kind='topology',arrow=False)
    s.edge('n2','center','south','north',via=[(43,39),(40,39)],target_offset=4,color='amber',kind='topology',arrow=False)
    s.edge('n3','center','east','south',via=[(27,70),(36,70)],color='blue',kind='topology',arrow=False)
    s.asset('memory_reader',87,28,35,25,'Message collector')
    for j,(x,v,c,fill) in enumerate([(74,2,'teal','tealsoft'),(87,6,'amber','ambersoft'),(100,4,'blue','bluesoft')],1):
        s.token('msg'+str(j),x,50,['A: 2','B: 6','C: 4'][j-1],c,fill,w=11,h=10)
    for x,value,c in [(74,'0.2','teal'),(87,'0.5','amber'),(100,'0.3','blue')]:
        s.text(x+4.2,61,value,role='small',color=c)
    s.node('sum',87,79,43,11,'Weighted aggregation','teal','tealsoft',True)
    for j,(x,c) in enumerate([(74,'teal'),(87,'amber'),(100,'blue')],1):
        s.edge('msg'+str(j),'sum','south','north',via=[(x,68),(87+(j-2)*9,68)],target_offset=(j-2)*9,color=c)
    # One group-level query identifies the neighborhood; repeated source IDs carry
    # the exact A/B/C-to-message correspondence without drawing crossing wires.
    s.raw(r'\draw[rule,line width=0.4pt,rounded corners=0.6mm] (66.5,43) rectangle (107.5,57);')
    s.nodes['messages']={'id':'messages','center_mm':[87,50],'width_mm':41,'height_mm':14,
                         'label_tex':r'$\mathcal N(i)$','kind':'message_collection',
                         'children':['msg1','msg2','msg3'],'identity_map':{'A':'msg1','B':'msg2','C':'msg3'}}
    s.edge('center','messages','east','west',via=[(57,53),(57,50)],color='ink',kind='control')
    s.dot('updated',146,49,r'$i$','teal','tealsoft',11)
    s.text(146,70,r'$4.6$',role='symbol',bold=True,color='teal')
    s.text(146,80,'Updated feature',role='small')
    s.edge('sum','updated',via=[(116,79),(116,49)],color='teal',width=0.8)
    return s


def feedback_repair(style):
    s=Scene('feedback_repair',92,style)
    for x,l,t,focus in [(2,'a','Draft the program',False),(61,'b','Execute the test',True),(120,'c','Revise the program',False)]:
        s.panel(x,52,l,t,focus,bottom=88)
    for n,x,r in [('draft_writer',28,'Program proposer'),('evidence_checker',87,'Test runner'),('draft_writer',146,'Program reviser')]:
        s.asset(n,x,28,35,25,r)
    s.node('program0',28,57,43,24,r'Program $P^{(0)}$\\[1.2mm]{\ttfamily\mdseries return x + 1}',fill='paper')
    s.node('test',87,46,43,10,r'Same test: $P(2)=4$')
    s.node('observed3',87,66,43,14,r'Observed output: $3$','rose','rosesoft',True)
    s.node('program1',146,57,43,24,r'Program $P^{(1)}$\\[1.2mm]{\ttfamily\mdseries return 2 * x}',color='teal',fill='tealsoft',focus=True)
    s.node('observed4',146,80,43,10,r'Same test returns $4$','teal','tealsoft',True)
    for x,c in [(28,'ink'),(146,'teal')]:
        s.raw(rf'\draw[{c},line width=0.45pt] ({f(x+16.5)},45)--({f(x+16.5)},50)--({f(x+21.5)},50);')
    s.edge('program0','test',via=[(57,57),(57,46)])
    s.edge('test','observed3','south','north')
    s.edge('observed3','program1',via=[(116,66),(116,57)],color='rose')
    s.edge('program1','observed4','south','north',color='teal')
    return s


def state_conditioning(style):
    s=Scene('state_conditioning',88,style)
    panels=[(2,'a','Plan future targets'),(61,'b','Adapt to the current state'),(120,'c','Advance and reuse the plan')]
    targets=[(1,1),(2,1),(3,2)]
    s.world_states=[]
    for idx,(left,letter,title) in enumerate(panels):
        s.panel(left,52,letter,title,idx==1,bottom=84)
        origin=(left+8,59)
        def xy(p):return (origin[0]+10*p[0],origin[1]-10*p[1])
        # The scene itself is exact vector geometry: persistent map, targets and body state.
        for k in range(4):
            x=origin[0]+k*10
            s.raw(rf'\draw[rule!65,line width=0.3pt] ({f(x)},29)--({f(x)},62);')
        for k in range(4):
            y=origin[1]-k*10
            s.raw(rf'\draw[rule!65,line width=0.3pt] ({f(origin[0]-3)},{f(y)})--({f(origin[0]+33)},{f(y)});')
        route=[(0,0),*targets]
        s.raw(r'\draw[amber,dashed,line width=0.7pt] '+' -- '.join(pt(xy(p)) for p in route)+';')
        for j,p in enumerate(targets,1):
            x,y=xy(p)
            s.raw(rf'\draw[amber,fill=ambersoft,line width=0.7pt] ({f(x-1.6)},{f(y-1.6)}) rectangle ({f(x+1.6)},{f(y+1.6)});')
            s.text(x,y-5,rf'$z_{j}$',role='small',color='amber')
            s.nodes[f'p{idx+1}z{j}']={'id':f'p{idx+1}z{j}','persistent_id':f'z{j}',
                'center_mm':[x,y],'width_mm':3.2,'height_mm':3.2,'world_position':list(p),
                'kind':'planned_target','label_tex':rf'$z_{j}$'}
        state=[(0,0),(.3,.4),(1,1)][idx]
        sx,sy=xy(state)
        fill='graysoft' if idx==0 else 'bluesoft'
        c='gray' if idx==0 else 'blue'
        s.raw(rf'\draw[{c},fill={fill},line width=0.7pt,rounded corners=0.6mm] ({f(sx-2.3)},{f(sy-2.1)}) rectangle ({f(sx+2.3)},{f(sy+2.1)});')
        s.raw(rf'\draw[{c},line width=1.0pt] ({f(sx-2.9)},{f(sy-1.1)})--({f(sx-2.9)},{f(sy+1.1)}) ({f(sx+2.9)},{f(sy-1.1)})--({f(sx+2.9)},{f(sy+1.1)});')
        s.nodes[f'state{idx+1}']={'id':f'state{idx+1}','persistent_id':'agent_body',
             'center_mm':[sx,sy],'width_mm':5.8,'height_mm':4.2,'world_position':list(state),'kind':'body_state'}
        if idx:
            target=targets[idx-1];tx,ty=xy(target)
            # Trim exact state-to-target vector at the visible glyph boundaries.
            dx,dy=tx-sx,ty-sy;dist=math.hypot(dx,dy)
            a=(sx+dx/dist*3.2,sy+dy/dist*3.2);b=(tx-dx/dist*2,ty-dy/dist*2)
            s.raw(r'\draw[teal,line width=1.0pt,-{Latex[length=1.6mm,width=1.1mm]}] '+pt(a)+' -- '+pt(b)+';')
            action=[round(target[k]-state[k],3) for k in (0,1)]
            s.world_states.append({'panel':idx+1,'state':list(state),'target_id':f'z{idx}',
                                   'target':list(target),'action':action,
                                   'next_state':[round(state[k]+action[k],3) for k in (0,1)]})
        if idx==0:
            s.text(left+26,20,'A reusable target sequence',role='small',color='amber')
            s.node('plan',left+26,73,44,12,r'$z_1\;\to\;z_2\;\to\;z_3$','amber','ambersoft')
        elif idx==1:
            s.text(left+26,20,'Observe the actual body state',role='small',color='blue')
            s.node('adapt1',left+26,73,44,12,r'State $(0.3,0.4)$\\Action $(0.7,0.6)$','teal','tealsoft',True,role='small')
        else:
            s.text(left+26,20,'Keep the remaining targets',role='small',color='amber')
            s.node('adapt2',left+26,73,44,12,r'State $(1,1)$\\Action $(1,0)$','teal','tealsoft',True,role='small')
    s.raw(r'\draw[ink,line width=0.65pt,-{Latex[length=1.8mm,width=1.15mm]}] (54,47)--(61,47);')
    s.raw(r'\draw[ink,line width=0.65pt,-{Latex[length=1.8mm,width=1.15mm]}] (113,47)--(120,47);')
    s.annotations.append({'scientific_world_states':s.world_states,'world_units':'arbitrary consistent coordinate units'})
    return s


BUILDERS={'memory_agent':memory_agent,'speculative_decoding':speculative_decoding,
          'evidence_rag':evidence_rag,'latent_execution':latent_execution,
          'paged_cache':paged_cache,'graph_messages':graph_messages,
          'feedback_repair':feedback_repair,'state_conditioning':state_conditioning}

def compose(case, directory, style='comic'):
    if style not in ('comic','lineart','technical'):raise ValueError(style)
    return BUILDERS[case](style).finish(directory)
