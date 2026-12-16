"""Individually designed, complete real-paper method figures M13--M24.
All scientific labels are live TeX. Source images and extracted values stay local to each case.
"""
from __future__ import annotations
import json, math
from pathlib import Path
from method_renderer import Canvas


def rect(c,x,y,w,h,fill='white',color='ink',lw=.55,dashed=False):
    c.path(f'({x},{y}) rectangle ({x+w},{y+h})',color,fill,lw=lw,dashed=dashed)


def matrix(c,x,y,w,h,cols,rows,color='blue',fill='bluesoft',lw=.4):
    rect(c,x,y,w,h,fill,color,lw)
    for i in range(1,cols):c.path([(x+w*i/cols,y),(x+w*i/cols,y+h)],color,lw=.25)
    for i in range(1,rows):c.path([(x,y+h*i/rows),(x+w,y+h*i/rows)],color,lw=.25)


def token_strip(c,x,y,n=4,w=3.2,h=3.2,color='teal',gap=1.4,fill=None):
    for i in range(n):rect(c,x+i*(w+gap),y,w,h,fill or color+'soft',color,.45)


def compact_vertical_geometry(c, factor):
    """Reduce vertical geometric spacing while retaining live TeX font sizes.
    Used only for the all-vector FlashAttention composition. No image scaling is
    allowed. Scene coordinates are updated to the actual native geometry.
    """
    if c.assets:raise ValueError('This case-local transformation excludes images')
    bbox=next(i for i,line in enumerate(c.lines) if 'use as bounding box' in line)
    c.height*=factor
    c.lines[bbox]=rf'\path[use as bounding box] (0,0) rectangle ({c.width},{c.height});'
    c.lines.insert(bbox+1,rf'\begin{{scope}}[yscale={factor}]')
    c.lines.append(r'\end{scope}')
    for n in c.nodes.values():n['center_mm'][1]*=factor;n['size_mm'][1]*=factor
    for e in c.edges:e['points_mm']=[[x,y*factor] for x,y in e['points_mm']]
    for t in c.texts:t['position_mm'][1]*=factor
    for g in c.groups:g['box_mm'][1]*=factor;g['box_mm'][3]*=factor
    return c


def M13(directory):
    c=Canvas(83,82,'standard','M13')
    c.node('W',20,36,26,32,r'Frozen $W_0$\\pretrained\\$d\times d$',color='blue',fill='bluesoft')
    # Actual bottleneck geometry: wide d-dimensional interface, narrow r-dimensional interface.
    c.path('(49,60) -- (75,60) -- (66,46) -- (58,46) -- cycle','teal','tealsoft',.8)
    c.text(62,54,r'$A$\\$\mathcal N(0,\sigma^2)$',role='small',width=23)
    c.path('(58,35) -- (66,35) -- (75,21) -- (49,21) -- cycle','teal','tealsoft',.8)
    c.text(62,27,r'$B$\\zero init.',role='small',width=23)
    c.node('r',62,40.5,8,4,r'$r$',color='teal',fill='white',role='small')
    c.path([(62,46),(62,42.5)],'teal',arrow=True)
    c.path([(62,38.5),(62,35)],'teal',arrow=True)
    matrix(c,10.5,70,59,4,12,1,'amber','ambersoft')
    c.text(74,72,r'$x$',role='symbol')
    c.path([(20,70),(20,52)],'blue',arrow=True)
    c.path([(62,70),(62,60)],'teal',arrow=True)
    c.node('sum',40,12,5.6,5.6,r'$+$',kind='sum',role='symbol')
    c.path([(20,20),(20,12),(37.2,12)],'blue',arrow=True)
    c.path([(62,21),(62,12),(42.8,12)],'teal',arrow=True)
    c.path([(40,9.2),(40,6)],arrow=True)
    matrix(c,10.5,2,59,4,12,1,'amber','ambersoft')
    c.text(74,4,r'$h$',role='symbol')
    c.text(72,65,r'trainable',role='small',color='teal')
    c.path([(10.5,76),(10.5,77.5),(69.5,77.5),(69.5,76)],'muted',lw=.4)
    c.text(40,80,r'$d$',role='small')
    return c


def M14(directory):
    d=json.loads((Path(directory)/'extraction.json').read_text())
    c=Canvas(174,100,'scientific','M14')
    c.text(22,3,'Memory hierarchy',role='panel')
    # Hierarchy dimensions encode locality; the source bandwidth/capacity numbers stay explicit.
    c.path('(22,8.5) -- (8,42) -- (36,42) -- cycle','amber','ambersoft',.65)
    c.text(22,33.75,r'GPU SRAM\\19 TB/s\\20 MB',role='small',width=24)
    c.path('(8,43) -- (36,43) -- (42,64) -- (2,64) -- cycle','teal','tealsoft',.65)
    c.text(22,53.5,r'GPU HBM\\1.5 TB/s\\40 GB',role='small',width=32)
    c.path('(2,65) -- (42,65) -- (45,89) -- (0.8,89) -- cycle','blue','bluesoft',.65)
    c.text(22,77,r'CPU DRAM\\12.8 GB/s\\$>1$ TB',role='small',width=35)
    c.text(22,95,'Bandwidth / capacity',role='small',color='muted')
    c.text(83,3,'Tiled exact attention',role='panel')
    c.text(84,14,r'$K^{\mathsf T}:d\times N$',role='small')
    matrix(c,67,19,35,8,5,2,'rose','rosesoft');rect(c,67,19,7,8,'rose','rose')
    c.text(54,28,r'$Q$',role='math')
    matrix(c,50,34,9,36,2,5,'blue','bluesoft');rect(c,50,34,9,7.2,'blue','blue')
    c.text(54.5,74,r'$N\times d$',role='small')
    c.text(112,28,r'$V$',role='math')
    matrix(c,108,34,9,36,2,5,'rose','rosesoft');rect(c,108,34,9,7.2,'rose','rose')
    c.text(112.5,74,r'$N\times d$',role='small')
    rect(c,65,32,39,39,'white','muted',.55,True)
    c.text(84.5,67.5,r'$QK^{\mathsf T}:N\times N$',role='small',color='muted')
    c.node('tile',84.5,49,28,19,r'SRAM tile\\softmax +\\matmul',color='amber',fill='ambersoft',focus=True,role='small')
    c.path([(59,37.6),(63,37.6),(63,49),(70.5,49)],'blue',arrow=True)
    c.path([(70.5,27),(70.5,30),(84.5,30),(84.5,39.5)],'rose',arrow=True)
    c.path([(108,37.6),(105.8,37.6),(105.8,49),(98.5,49)],'rose',arrow=True)
    matrix(c,67,82,35,8,5,2,'teal','tealsoft');rect(c,67,82,7,8,'teal','teal')
    c.path([(76,58.5),(76,62),(70.5,62),(70.5,82)],'teal',arrow=True)
    c.text(84.5,77,'write to HBM',role='small',color='teal')
    c.text(84.5,95,r'$O:N\times d$',role='small')
    c.path([(67,10),(100,10)],'rose',arrow=True)
    c.text(84,7,'outer: $K,V$ blocks',role='small',color='rose')
    c.path([(47,35),(47,68)],'blue',arrow=True)
    c.text(52,86,r'inner\\$Q$ blocks',role='small',width=14,color='blue')
    # Quantitative panel uses exact traced bar heights. No invented uncertainty or speed claim.
    c.text(149.5,3,'GPT-2 attention',role='panel')
    scale=3.25;bottom=85
    c.path([(128,26),(128,bottom),(173,bottom)],'muted',lw=.45)
    c.text(128,21,'ms',role='small')
    for v in (0,5,10,15):
        y=bottom-v*scale;c.path([(127,y),(128,y)],'muted',lw=.4);c.text(125.8,y,str(v),role='small',anchor='east')
    ys=bottom
    colors=['bluesoft','graysoft','bluesoft','graysoft','bluesoft']
    for i,r in enumerate([r for r in d['records'] if r['method']=='PyTorch']):
        h=r['runtime_ms_digitized']*scale
        rect(c,132,ys-h,19,h,colors[i],'blue',.45)
        c.text(141.5,ys-h/2,r['operation'].replace(' 1','').replace(' 2',''),role='small')
        ys-=h
    rt=[r for r in d['records'] if r['method']=='FlashAttention'][0]['runtime_ms_digitized']
    rect(c,160, bottom-rt*scale,12,rt*scale,'tealsoft','teal',.9)
    c.text(166, bottom-rt*scale-5,'2.2',role='small',color='teal',bold=True)
    c.text(141.5,ys-4,'16.8',role='small')
    c.text(163,33,r'$7.6\times$',role='symbol',color='teal',bold=True)
    c.text(163,38,'faster',role='small',color='teal')
    c.text(141.5,91,'PyTorch',role='small')
    c.text(164,93,r'Flash\\Attention',role='small',width=20)
    c.text(164,67,r'fused\\kernel',role='small',width=18,color='teal')
    return compact_vertical_geometry(c,.8)


def M15(directory):
    c=Canvas(174,101,'handdrawn','M15')
    c.node('req',10,9,17,12,r'Request\\A',kind='document',fill='ambersoft',color='amber',role='small')
    c.text(23,6,r"Prompt: ``Four score and seven years ago our''",role='small',anchor='west')
    c.text(23,12,r"Outputs: ``fathers'' $\rightarrow$ ``brought'' $\rightarrow\cdots$",role='small',anchor='west')
    c.text(34,26,'Logical KV pages',role='panel')
    c.text(89,21,'Block table',role='panel')
    c.text(148,7,r'Physical KV pages\\GPU DRAM',role='panel',width=48)
    tokens=[['Four','score','and','seven'],['years','ago','our','fathers'],['brought','','',''],['','','','']]
    def page(x,y,w,h,rr,physical=False):
        fold=2.2;col='teal' if rr==2 else 'ink'
        # The folded page, four writable pockets, occupancy and page address all participate in the mechanism.
        c.path(f'({x+.8},{y+.2}) .. controls ({x+w*.3},{y-.25}) and ({x+w*.6},{y+.15}) .. ({x+w-fold},{y}) -- ({x+w},{y+fold}) -- ({x+w-.15},{y+h}) .. controls ({x+w*.6},{y+h+.2}) and ({x+w*.3},{y+h-.15}) .. ({x},{y+h-.1}) -- ({x+.8},{y+.2}) -- cycle',col,'paper',.85 if rr==2 else .65)
        c.path([(x+w-fold,y),(x+w-fold,y+fold),(x+w,y+fold)],col,lw=.4)
        cw=(w-3)/4
        for j,t in enumerate(tokens[rr]):
            xx=x+1.3+j*cw
            fill='white';phase=None
            if t:
                phase=1 if rr==0 or (rr==1 and j<3) else 2 if rr==1 else 3
                fill='ambersoft' if phase==1 else 'tealsoft'
            rect(c,xx,y+3.7,cw,h-4.45,fill,'rule',.35)
            if t:
                c.text(xx+cw/2,y+(h+2.95)/2,t,role='small')
                c.text(xx+1.65,y+1.92,str(phase),role='small',color='teal' if phase>1 else 'muted')
    for rr in range(4):
        y=33+12*rr;page(10,y,48,10,rr);c.text(6.5,y+5,str(rr),role='small')
    rect(c,73,25,34,7,'graysoft','ink',.55)
    c.text(81.5,28.5,r'Physical\\block',role='small',width=16)
    c.text(98.5,28.5,r'Filled\\slots',role='small',width=16)
    vals=[('7','4'),('1',r'$3\to4$'),('3','1'),('--','--')]
    for i,(a,b) in enumerate(vals):
        y=32+i*12;rect(c,73,y,34,12,'white','ink',.45);c.path([(90,y),(90,y+12)],'ink',lw=.4)
        c.text(81.5,y+6,a,role='small');c.text(98.5,y+6,b,role='small')
        if i<3:c.path([(58,38+i*12),(73,38+i*12)],'ink',arrow=True,lw=.5)
    c.path([(90,25),(90,32)],'ink',lw=.4)
    # Nine physical slots are a memory rack. Allocated pages can reside at nonadjacent addresses.
    c.path('(123.5,13.3) .. controls (139,12.9) and (161,13.7) .. (173.3,13.3) -- (173.1,91.3) -- (123.5,91.3) -- cycle','muted','white',.7)
    for rr in range(9):
        y=14+rr*8.55;c.text(120.7,y+4.125,str(rr),role='small',anchor='east')
        logical={7:0,1:1,3:2}.get(rr)
        if logical is None:
            for j in range(4):rect(c,125+j*11.5,y+.5,11.1,7.35,'white','rule',.35)
        else:page(124.5,y,48,8.25,logical,True)
        c.path([(124,y+8.35),(173,y+8.35)],'rule',lw=.35)
    for rr,dest,col in [(0,7,'blue'),(1,1,'amber'),(2,3,'teal')]:
        yy=38+rr*12;dy=18.125+dest*8.55
        c.path(f'(107,{yy}) .. controls (115,{yy}) and (117,{dy}) .. (124.5,{dy})',col,arrow=True,lw=.85)
    c.text(4,87,r'1\quad Prefill seven prompt tokens',role='small',anchor='west')
    c.text(4,92.5,r"2\quad Append ``fathers'' to the available slot",role='small',anchor='west')
    c.text(4,98,r"3\quad Allocate a page and write ``brought''",role='small',anchor='west')
    c.text(149,96.5,'4 tokens per page',role='small',color='muted')
    return c

def M16(directory):
    info=json.loads((Path(directory)/'extraction.json').read_text())
    c=Canvas(174,47,'standard','M16')
    # The original operation/color families retain distinct luminance in print.
    # Local colours leave every other figure's palette unchanged.
    operation_fill={'target_encoder':'F4C76D','draft_encoder':'9A3F5B',
                    'target_decoder':'B39BC8','draft_decoder':'DBEBFA'}
    cols={kind:'SFWMm16'+kind.replace('_','') for kind in operation_fill}
    for kind,hex_value in operation_fill.items():
        c.raw(r'\definecolor{'+cols[kind]+r'}{HTML}{'+hex_value+'}')
    edgecols={'target_encoder':'amber','draft_encoder':'rose','target_decoder':'violet','draft_decoder':'blue'}
    x0=20;total=151;origin=info['domain_px'][0];width=info['domain_px'][1]-origin
    for row,y,label in [(0,7,r'$\gamma=7$'),(1,18,r'$\gamma=3$'),(2,29,'Base')]:
        c.text(17,y+3.5,label,role='small',anchor='east')
        for r in info['blocks']:
            if r['row']!=row:continue
            x=x0+(r['x0_px']-origin)/width*total;w=(r['x1_px']-r['x0_px'])/width*total
            rect(c,x,y,w,7,cols[r['kind']],edgecols[r['kind']],.25)
    c.path([(20,39),(171,39)],'muted',arrow=True,lw=.45)
    c.text(95.5,43,'Wall time',role='small')
    for x,y,kind,label in [(112,9,'target_encoder',r'$M_p$ encoder'),(146,9,'draft_encoder',r'$M_q$ encoder'),(112,20,'target_decoder',r'$M_p$ decoder'),(146,20,'draft_decoder',r'$M_q$ decoder')]:
        rect(c,x,y-1.5,4,3,cols[kind],edgecols[kind],.45)
        c.text(x+6,y,label,role='small',anchor='west')
    return c


GRAPH_P={'r':(26,32),'a':(20,20),'b':(31,24),'c':(35,39),'d':(22,43),'e':(17,32),'f':(11,10),'g':(31,10),'h':(42,17),'i':(47,32),'j':(43,46),'k':(33,56),'m':(14,58),'l':(6,28),'n':(4,45)}
GRAPH_E=[('r','a'),('r','b'),('r','c'),('r','d'),('r','e'),('a','f'),('a','l'),('a','g'),('b','g'),('b','h'),('b','c'),('c','i'),('c','j'),('c','k'),('d','m'),('e','n'),('f','l'),('j','k')]
SAMPLED=[('r','a'),('r','c'),('r','d'),('a','f'),('a','l'),('c','i'),('c','k'),('d','m')]


def M17(directory):
    c=Canvas(174,66,'handdrawn','M17')
    offsets=[(3,5),(61,5),(119,5)]
    gp={k:(x,y*.8) for k,(x,y) in GRAPH_P.items()}
    titles=['1  Sample neighborhood','2  Aggregate features','3  Predict']
    for stage,(ox,oy) in enumerate(offsets):
        c.text(ox+25,3,titles[stage],role='panel')
        for a,b in GRAPH_E:
            pa,pb=gp[a],gp[b];c.path([(ox+pa[0],oy+pa[1]),(ox+pb[0],oy+pb[1])],'rule',lw=.5)
        if stage==0:
            c.path(f'({ox+26},{oy+25.6}) ellipse (15.5 and 13.6)','muted',lw=.4,dashed=True)
            c.path(f'({ox+26},{oy+25.6}) ellipse (25.4 and 24)','muted',lw=.4,dashed=True)
            c.text(ox+26,oy+41.8,r'$k=1$',role='small');c.text(ox+39,oy+50.4,r'$k=2$',role='small')
        for key,(x,y) in gp.items():
            fill='white';col='rule' if stage==2 else 'ink'
            if key=='r':fill='ambersoft';col='amber'
            elif stage==0 and key in {'a','c','d','f','l','i','k','m'}:fill='rosesoft';col='rose'
            elif stage==1 and key in {'a','c','d'}:fill='bluesoft';col='blue'
            elif stage==1 and key in {'f','l','i','k','m'}:fill='tealsoft';col='teal'
            c.node(f'{stage}_{key}',ox+x,oy+y,3.4,3.4,'',kind='circle',color=col,fill=fill)
        if stage<2:
            for a,b in SAMPLED:
                p,q=(f'{stage}_{a}',f'{stage}_{b}') if stage==0 else (f'{stage}_{b}',f'{stage}_{a}')
                x1,y1=c.nodes[p]['center_mm'];x2,y2=c.nodes[q]['center_mm'];dx=x2-x1;dy=y2-y1;ln=math.hypot(dx,dy);rad=1.9
                col='rose' if stage==0 else 'blue' if a=='r' else 'teal'
                c.path([(x1+dx/ln*rad,y1+dy/ln*rad),(x2-dx/ln*rad,y2-dy/ln*rad)],col,arrow=True,lw=.9)
            if stage==1:
                for key in ['f','l','i','k','m']:
                    x,y=gp[key];dx=-4.5 if key in {'l','m','k'} else 2.4
                    matrix(c,ox+x+dx,oy+y-5,2.1,5,1,4,'teal','tealsoft')
                # Intermediate representations are part of the original
                # two-hop aggregation, alongside the five outer features.
                for key,x,y in [('a',84.3,20.6),('c',91.1,35.8),('d',78.8,34.4)]:
                    matrix(c,x,y,2.1,5,1,4,'blue','bluesoft')
                c.path([(82.7,21),(84.3,21)],'blue',lw=.35)
                c.path([(93.2,36.2),(94.3,36.2)],'blue',lw=.35)
                c.path([(80.9,39.4),(81.3,39.4)],'blue',lw=.35)
    c.text(27,62,'Sample two hops around the target',role='small',width=54)
    c.path([(66,59),(72,59)],'teal',arrow=True,lw=.9);c.text(74,59,r'aggregator$_2$',role='small',anchor='west')
    c.path([(66,64),(72,64)],'blue',arrow=True,lw=.9);c.text(74,64,r'aggregator$_1$',role='small',anchor='west')
    # The target embedding, rather than a raw node ID, feeds both downstream objectives.
    c.node('z',145,30.6,7,6,r'$z_v$',kind='document',color='amber',fill='ambersoft')
    rect(c,164,7,9,10,'white','ink',.55)
    pp=[(166,10),(171,9),(169,13),(166,15),(172,15)]
    for a,b in [(0,1),(0,2),(1,2),(2,3),(2,4)]:c.path([pp[a],pp[b]],'ink',lw=.35)
    for i,(x,y) in enumerate(pp):c.node('ctx'+str(i),x,y,1,1,'',kind='circle',fill='white')
    c.text(168,4,'context',role='small')
    c.node('label',166,48,14,7,'label',color='ink')
    # Draw the prediction arrows last, ending at the visible destination edges.
    c.path([(148.5,28.6),(166,17)],'ink',arrow=True)
    c.path([(148.5,32.6),(163,44.5)],'ink',arrow=True)
    c.text(146,61,'Embedding supports graph context\nand node labels',role='small',width=55)
    return c


def M18(directory):
    c=Canvas(174,79,'scientific','M18')
    c.text(31,3,'One shared attention mechanism',role='panel')
    c.text(121,3,'Three independent heads',role='panel')
    for j,x in enumerate([17,44]):
        matrix(c,x-8,64,16,5,4,1,'blue','bluesoft')
        c.text(x,74,r'$W\vec h_'+('i' if j==0 else 'j')+'$',role='math')
        c.path([(x,64),(x,59),(30.5,59),(30.5,55)],arrow=True)
    c.node('cat',30.5,51,39,8,r'concatenate; $\vec a^{\mathsf T}$',color='blue',fill='bluesoft',role='small')
    c.node('act',30.5,37,26,8,'LeakyReLU',color='ink',role='small')
    c.node('softmax',30.5,23,26,8,r'softmax over $j$',color='ink',role='small')
    c.node('alpha',30.5,10,13,7,r'$\alpha_{ij}$',kind='circle',role='math',color='teal',fill='tealsoft')
    c.edge('cat','act',start='n',end='s');c.edge('act','softmax',start='n',end='s');c.edge('softmax','alpha',start='n',end='s',color='teal')
    pos={1:(113,38),2:(93,15),3:(77,38),4:(91,63),5:(114,68),6:(139,60)}
    for key,(x,y) in pos.items():
        c.node('h'+str(key),x,y,11,11,r'$\vec h_'+str(key)+'$',kind='circle',color='ink',fill='white',role='symbol')
    colors=['teal','blue','rose']
    for j in range(2,7):
        x,y=pos[j];tx,ty=pos[1];dx=tx-x;dy=ty-y;length=math.hypot(dx,dy);ux,uy=dx/length,dy/length
        for k,col in enumerate(colors):
            off=(k-1)*1.45;px=-uy*off;py=ux*off
            along=math.sqrt(5.5**2-off**2)
            a=(x+ux*along+px,y+uy*along+py);b=(tx-ux*along+px,ty-uy*along+py)
            c.path([a,b],col,arrow=True,lw=.65,dashed=k==1,extra='dotted' if k==2 else '')
    for k,col in enumerate(colors):
        # Keep self-loop ports on the upper arc, separate from the three h2
        # inputs on the upper-left arc. Every endpoint is on the true circle.
        left_x,right_x=113.4-k*.7,114.3+k
        left_y=38-math.sqrt(5.5**2-(left_x-113)**2)
        right_y=38-math.sqrt(5.5**2-(right_x-113)**2)
        c.path(f'({left_x},{left_y}) .. controls ({103-k*1.2},{18-k}) and ({124+k*1.2},{18-k}) .. ({right_x},{right_y})',col,arrow=True,lw=.65,dashed=k==1,extra='dotted' if k==2 else '')
    c.text(113,17,r'$\vec\alpha_{11}$',role='small')
    for x,y,lab in [(94,26,'12'),(94,44,'13'),(94,51,'14'),(107,56,'15'),(136,51,'16')]:c.text(x,y,r'$\vec\alpha_{'+lab+'}$',role='small')
    c.node('out',165,38,12,12,r'$\vec h_1^{\prime}$',kind='circle',role='symbol',color='teal',fill='tealsoft')
    for k,col in enumerate(colors):
        off=(k-1)*1.5
        c.path([(113+math.sqrt(5.5**2-off**2),38+off),
                (165-math.sqrt(6**2-off**2),38+off)],col,arrow=True,lw=.7,
               dashed=k==1,extra='dotted' if k==2 else '')
    c.text(141,31,'concat / average',role='small')
    for k,col in enumerate(colors):
        x=70+34*k;c.path([(x,76),(x+7,76)],col,lw=.8,dashed=k==1,extra='dotted' if k==2 else '');c.text(x+9,76,'head '+str(k+1),role='small',anchor='west')
    return c


def M19(directory):
    c=Canvas(83,56,'lineart','M19')
    c.text(13,3,'(a) Before',role='panel')
    c.text(54,3,'(b) ControlNet',role='panel')
    c.text(13,22,r'$x$',role='math')
    c.node('before',13,31,24,9.5,r'Neural\\network block',role='small')
    c.path([(13,24.5),(13,26.25)],arrow=True,lw=.55)
    c.path([(13,35.75),(13,43)],arrow=True,lw=.55);c.text(13,46,r'$y$',role='math')
    c.text(39,12,r'$x$',role='math');c.text(68,8,r'$c$',role='math')
    c.node('zero_in',68,14.5,26,4.5,'Zero conv.',role='small')
    c.node('add_in',68,22,4,4,r'$+$',kind='sum',role='small')
    c.node('locked',39,31,23,9.5,r'Neural block\\frozen',role='small')
    c.node('copy',68,31,26,9.5,r'Trainable\\copy',role='small',focus=True)
    c.node('zero_out',68,41,26,4.5,'Zero conv.',role='small')
    c.node('add_out',39,47,4,4,r'$+$',kind='sum',role='small')
    c.path([(68,10),(68,12.25)],arrow=True,lw=.55)
    c.edge('zero_in','add_in',start='s',end='n');c.edge('add_in','copy',start='s',end='n')
    c.path([(39,14.5),(39,26.25)],arrow=True,lw=.55)
    c.path([(39,17.5),(51,17.5),(51,22),(66,22)],arrow=True,lw=.55)
    c.edge('copy','zero_out',start='s',end='n')
    c.edge('locked','add_out',start='s',end='n')
    c.path([(68,43.25),(68,47),(41,47)],arrow=True,lw=.55)
    c.path([(39,49),(39,51.5)],arrow=True,lw=.55);c.text(39,54,r'$y_c$',role='math')
    return c


def M20(directory):
    c=Canvas(174,60,'scientific','M20')
    # The source uses the same frame at each unrolled layer. Reuse its exact two embedded images.
    for k,(dx,dy,op) in enumerate([(-4.2,-5.4,.16),(-2.8,-3.6,.3),(-1.4,-1.8,.5),(0,0,1)]):
        c.raw(r'\begin{scope}[opacity='+str(op)+']')
        c.image('frame'+str(k),'assets/frame.jpeg',17+dx,28+dy,23,17)
        c.image('mask'+str(k),'assets/mask_overlay.jpeg',117+dx,28+dy,25,18.5)
        c.raw(r'\end{scope}')
    c.text(17,43,r'frame $t$',role='small');c.text(117,43,r'mask $t$',role='small')
    c.node('imageenc',40,28,18,25,r'Image\\encoder',kind='trapezoid',color='blue',fill='bluesoft',role='small')
    c.node('mematt',66,28,22,20,r'Memory\\attention',color='teal',fill='tealsoft',role='small',focus=True)
    c.node('decoder',89.5,28,17,14,r'Mask\\decoder',color='amber',fill='ambersoft',role='small')
    c.node('memenc',143,28,18,25,r'Memory\\encoder',kind='trapezoid',color='rose',fill='rosesoft',role='small')
    c.node('bank',164,28,15,18,r'Memory\\bank',kind='stack',color='rose',fill='rosesoft',role='small')
    # A white lane through prior frames ends exactly at the current mask.
    c.path([(99.2,28),(103.7,28)],'white',lw=4.5)
    for a,b in [('frame3','imageenc'),('imageenc','mematt'),('mematt','decoder'),('decoder','mask3'),('mask3','memenc'),('memenc','bank')]:c.edge(a,b,lw=.65)
    for i in range(4):
        y=6+i*2.1
        c.path([(164-i*1.1,19-i*.6),(164-i*1.1,y),(66-i*1.1,y),(66-i*1.1,18)],'teal' if i==3 else 'rule',arrow=True,lw=.8 if i==3 else .45)
    c.text(115,3,'memories from prior frames',role='small',color='teal')
    c.node('prompt',89.5,43,40,8,'Prompt encoder',color='violet',fill='violetsoft',role='small')
    c.path([(89.5,39),(89.5,35)],'violet',arrow=True)
    for x,lab in [(75.5,'mask'),(89.5,'points'),(103.5,'box')]:
        c.text(x,55,lab,role='small');c.path([(x,51.5),(x,47)],'violet',arrow=True)
    c.path([(2,46),(12,54)],'muted',arrow=True,lw=.45);c.text(1,53,'time',role='small',anchor='west')
    return c


def M21(directory):
    c=Canvas(174,86,'standard','M21')
    xs=[17,42,67,103,128,153];labs=[r'$\widehat R_{t-1}$',r'$s_{t-1}$',r'$a_{t-1}$',r'$\widehat R_t$',r'$s_t$',r'$a_t$'];cols=['blue','teal','amber']*2
    c.text(0,3,'Return-conditioned causal sequence modeling',role='panel',anchor='west')
    for i,(x,lab,col) in enumerate(zip(xs,labs,cols)):
        c.node('in'+str(i),x,50,12,10,lab,kind='circle',color=col,fill=col+'soft',role='math')
        rect(c,x-10,34,20,5,col+'soft',col,.65)
        c.path([(x,45),(x,39)],col,arrow=True)
        c.path([(x,34),(x,31)],col,arrow=True)
    c.node('transformer',85,25,163,12,'Causal transformer',color='blue',fill='bluesoft',focus=True)
    for i in [1,4]:
        x=xs[i];rect(c,x-10,12,20,4,'ambersoft','amber',.65)
        c.path([(x,19),(x,16)],'blue',arrow=True)
        c.path([(x,12),(x,9)],'blue',arrow=True)
        c.text(x,7,r'$a_{t-1}$' if i==1 else r'$a_t$',role='symbol')
    c.text(170,14,'linear decoder',role='small',anchor='east')
    c.text(85,44.5,r'Modality embeddings\\+ timestep',role='small',width=30)
    c.text(3.5,50,r'$\cdots$',role='symbol')
    c.text(170,50,r'$\cdots$',role='symbol')
    c.node('return',103,69,18,17,'21',color='blue',fill='bluesoft',role='symbol')
    c.image('atari','assets/atari_frame.jpeg',128,69,24,18)
    c.path([(149,61),(157,61),(157,66),(162,66),(162,74),(157,74),(157,79),(149,79),(149,74),(144,74),(144,66),(149,66),(149,61)],'muted',lw=.65)
    rect(c,149,74,8,5,'amber','amber',.55)
    c.path([(103,60),(103,55)],'blue',arrow=True);c.path([(128,60),(128,55)],'teal',arrow=True);c.path([(153,60),(153,55)],'amber',arrow=True)
    for x,lab in [(103,'return'),(128,'state'),(153,'action')]:c.text(x,83,lab,role='small')
    c.text(33,68,r'Past returns, states,\\and actions',role='small',width=58,color='muted')
    return c


def M22(directory):
    c=Canvas(174,69,'scientific','M22')
    c.text(0,3,'Language-conditioned voxel action detection',role='panel',anchor='west')
    c.image('input','assets/voxel_input.jpeg',17,28,30,30)
    # Opposite camera frusta; each projection points inwards at the voxel scene.
    for x,side,label in [(7.3,1,'Left camera'),(26,-1,'Right camera')]:
        c.text(x,9.2,label,role='small')
        eye=(x-side*3.4,12.2)
        screen=[(x+side*u,v) for u,v in [(1.0,12.7),(3.8,14.0),(2.9,18.2),(-.1,16.5)]]
        c.path([eye,screen[0],screen[1],screen[2],screen[3],eye],'ink','bluesoft',lw=.48)
        c.path([eye,screen[1]],'ink',lw=.36)
        c.path([eye,screen[2]],'ink',lw=.36)
        c.path(screen+[screen[0]],'ink',lw=.48)
    c.text(13,43,r'$t=3$',role='small')
    c.text(17,62,r"``open the\\middle drawer''",role='small',width=33)
    c.node('lang',56,48,34,7,'Language encoder',color='teal',fill='tealsoft',role='small')
    c.node('voxenc',99,48,36,7,'Voxel encoder',color='blue',fill='bluesoft',role='small')
    c.text(56,57,r'open\quad the\quad middle\quad drawer',role='small',width=40)
    c.path([(56,54.5),(56,51.5)],'teal',arrow=True,lw=.5)
    # PDF image xrefs are not left-to-right order. Match each input patch to
    # the corresponding decoded patch using source placements, not xref IDs.
    for i,source_patch in enumerate((4,5,1,2,3)):
        c.image('patchin'+str(i),'assets/patch_'+str(source_patch)+'.jpeg',84+i*7,60,5.3,6)
        c.path([(84+i*7,56.8),(84+i*7,51.5)],'blue',arrow=True,lw=.45)
    # The source associates a marked local voxel patch with the patch sequence.
    c.path('(28.5,37) -- (31,37.6) -- (31,40) -- (28.5,39.4) -- cycle','ink',lw=.4,dashed=True)
    c.path('(28.5,37) -- (29.2,35.5) -- (31.7,36.1) -- (31,37.6)','ink',lw=.4,dashed=True)
    c.text(99,67,r'$5^3$ patches',role='small')
    c.node('perceiver',78.5,35,83,9,'PerceiverIO transformer',color='teal',fill='tealsoft',focus=True)
    # Position addition meets the token midlines, behind all eleven tokens.
    c.path([(38.5,42),(113,42)],'amber',lw=.5)
    for x in [44,50,56,62,82,87,92,97,102,107,112]:
        col='teal' if x<70 else 'blue';rect(c,x,41,2,2,col+'soft',col,.45)
        c.path([(x+1,44.5),(x+1,43)],col,arrow=True,lw=.35)
        c.path([(x+1,41),(x+1,39.5)],col,arrow=True,lw=.35)
    c.node('latent',56,18,34,12,r'Latent vectors\\$2048\times512$',kind='stack',color='teal',fill='white',role='small')
    c.path([(56,24),(56,30.5)],'teal',arrow=True)
    c.node('decoder',98,20,42,7,'Voxel decoder',color='blue',fill='bluesoft',role='small')
    c.path([(98,30.5),(98,23.5)],'blue',arrow=True)
    for i in range(5):
        c.image('patchout'+str(i),'assets/patch_output_'+str(i+1)+'.png',84+i*7,8,5.3,6)
        c.path([(84+i*7,16.5),(84+i*7,11.2)],'blue',arrow=True,lw=.45)
    c.path([(117,48),(121,48),(121,22),(119,22)],'muted',arrow=True,lw=.5)
    c.text(120,53,'skip',role='small',color='muted')
    c.node('pos',25,50,18,6,'Pos. emb.',color='amber',fill='ambersoft',role='small')
    c.node('add',36,42,5,5,r'$+$',kind='sum',role='symbol')
    c.path([(34,50),(36,50),(36,44.5)],'amber',arrow=True,lw=.45)
    c.image('output','assets/voxel_output.jpeg',145,20,29,29)
    c.path([(119,18),(130.8,18)],'blue',arrow=True)
    c.path('(151.747,18.188) ellipse (1.6135 and 1.6135)','ink',lw=.7,dashed=True)
    c.text(166,25,r'next best\\voxel',role='small',width=14)
    c.path([(159,24),(153.3,19.2)],'ink',arrow=True,lw=.45)
    c.text(145,36,r'$Q_{\mathrm{trans}}$',role='math')
    c.node('pool',148,41,44,6,'Max-pool',color='amber',fill='ambersoft',role='small')
    c.path([(114,23.5),(114,27),(123.5,27),(123.5,41),(126,41)],'amber',arrow=True,extra='preaction={draw=SFWMwhite,line width=2pt}')
    for x,key in [(128,'open'),(146,'rot'),(166,'collide')]:
        c.node('mlp'+key,x,49,12,6,'MLP',color='amber',fill='ambersoft',role='small')
        c.path([(x,44),(x,46)],'amber',arrow=True,lw=.45)
        c.path([(x,52),(x,54)],'amber',arrow=True,lw=.45)
        if key=='rot':c.image('rotation','assets/rotation_bins.jpeg',x,59,10,10)
        else:
            for j,n in enumerate([0,1]):
                chosen=(key=='open' and n==0) or (key=='collide' and n==1)
                cx=x-3+j*6
                c.node(key+str(n),cx,58,4.8,4.8,str(n),kind='circle',color='rose' if chosen else 'muted',fill='rosesoft' if chosen else 'graysoft',role='small',focus=chosen)
                if chosen:c.path(f'({cx},58) circle (3)','ink',lw=.55)
        c.text(x,67,r'$Q_{\mathrm{'+key+'}}$',role='small')
    return c


def M23(directory):
    c=Canvas(174,108,'standard','M23')
    c.text(0,3,'Task and observation tokens',role='panel',anchor='west')
    c.text(9,10,r'Put the knife\\on the plate',role='small',width=30,anchor='west',align='left')
    c.node('lang',20,21,37,7,'Language encoder',color='teal',fill='tealsoft',role='small')
    c.path([(20,14),(20,17.5)],'teal',arrow=True)
    # The outlined strip is one token-sequence object. Position embeddings
    # act on that whole sequence, not on the third drawn token alone.
    rect(c,1.8,27.2,32.4,4.6,'white','rule',.35)
    token_strip(c,3,28,n=4,w=6,h=3,color='teal',gap=2)
    c.path([(20,24.5),(20,27.2)],'teal',arrow=True,lw=.45)
    c.node('p_task',20,36,5,5,r'$+$',kind='sum',role='symbol')
    c.text(8,36,r'$p$',role='math');c.path([(20,31.8),(20,33.5)],'teal',arrow=True);c.path([(10,36),(17.5,36)],'teal',arrow=True);c.path([(20,38.5),(20,40.2)],'teal',arrow=True)
    rect(c,1.8,40.2,32.4,4.6,'white','rule',.35)
    token_strip(c,3,41,n=4,w=6,h=3,color='teal',gap=2);c.text(38.5,42.5,r'$\mathcal T_T$',role='math')
    c.image('observation','assets/robot_observation.png',20,61,27,27)
    for v in [15.5,24.5]:c.path([(v,47.5),(v,74.5)],'white',lw=.65)
    for v in [56.5,65.5]:c.path([(6.5,v),(33.5,v)],'white',lw=.65)
    c.node('cnn',20,80,26,7,'CNN',kind='trapezoid',color='blue',fill='bluesoft',role='small')
    c.path([(20,74.5),c.port('cnn','n')],'blue',arrow=True)
    rect(c,1.8,85.2,32.4,4.6,'white','rule',.35)
    token_strip(c,3,86,n=4,w=6,h=3,color='blue',gap=2)
    c.path([c.port('cnn','s'),(20,85.2)],'blue',arrow=True,lw=.45)
    c.node('p_obs',20,95,5,5,r'$+$',kind='sum',role='symbol');c.text(8,95,r'$p$',role='math');c.path([(10,95),(17.5,95)],'blue',arrow=True);c.path([(20,97.5),(20,99.2)],'blue',arrow=True)
    c.path([(20,89.8),(20,92.5)],'blue',arrow=True)
    rect(c,1.8,99.2,32.4,4.6,'white','rule',.35)
    token_strip(c,3,100,n=4,w=6,h=3,color='blue',gap=2);c.text(38.5,101.5,r'$\mathcal T_o$',role='math')
    c.path([(43,5),(43,104)],'rule',lw=.45)
    c.text(47,4,'Pre-training',role='panel',anchor='west')
    # The sequence blocks themselves define the model interface and its readout positions.
    specs=[(49,23,'Task','teal'),(74,25,'Observation','blue'),(101,9,'Readout','violet'),(112,25,'Observation','blue'),(139,9,'Readout','violet'),(150,22,'Observation','blue')]
    for i,(x,w,lab,col) in enumerate(specs):
        rect(c,x,14,w,25,col+'soft',col,.5)
        nt=1 if col=='violet' else 4
        tw=(w-3.6-(nt-1)*1.2)/nt
        token_strip(c,x+1.8,16,n=nt,w=tw,h=2.8,color=col,gap=1.2)
        token_strip(c,x+1.8,34,n=nt,w=tw,h=2.8,color=col,gap=1.2)
        c.text(x+w/2,10,lab,role='small',width=w+2)
    c.node('pretrain',110.5,26.5,124,10,'Octo transformer',color='ink',fill='white',focus=True)
    for x,key in [(105.5,'one'),(143.5,'two')]:
        c.node('head'+key,x+8,46,26,7,'Action head',color='violet',fill='violetsoft',role='small')
        c.path([(x,39),(x,42.5)],'violet',arrow=True);c.path([(x+21,46),(x+25,46)],'violet',arrow=True);c.text(x+27,46,r'$a$',role='math')
    c.path([(47,53),(173,53)],'rule',lw=.45)
    c.text(47,57,'Finetuning',role='panel',anchor='west')
    c.node('newobs',103,60,34,7,'New observation',color='blue',fill='bluesoft',role='small')
    c.node('newact',145,67,39,7,'New action space',color='violet',fill='violetsoft',role='small')
    specs2=[(49,23,'teal',False),(74,25,'blue',False),(101,13,'blue',True),(116,9,'violet',False),(127,10,'violet',True),(139,17,'blue',False),(158,14,'blue',True)]
    for x,w,col,new in specs2:
        rect(c,x,74,w,22,col+'soft' if new else 'graysoft',col if new else 'rule',.7 if new else .4,new)
        n=1 if col=='violet' else (2 if new else 4)
        tw=(w-3-(n-1)*1.2)/n
        token_strip(c,x+1.5,76,n=n,w=tw,h=2.8,color=col if new else 'muted',gap=1.2,fill=col+'soft' if new else 'white')
        token_strip(c,x+1.5,91,n=n,w=tw,h=2.8,color=col if new else 'muted',gap=1.2,fill=col+'soft' if new else 'white')
    c.node('adapt',110.5,84.5,124,10,'Octo transformer',color='ink',fill='white',focus=True)
    c.path([(103,63.5),(103,74)],'blue',arrow=True);c.path([(120,60),(165.5,60),(165.5,74)],'blue',arrow=True)
    c.path([(145,70.5),(132,70.5),(132,74)],'violet',arrow=True)
    c.raw(r'\begin{scope}[dashed]')
    c.node('newhead',146,103,38,7,'New action head',color='violet',fill='violetsoft',role='small')
    c.raw(r'\end{scope}')
    c.path([(132,96),(132,99.5)],'violet',arrow=True,dashed=True)
    c.path([(165,103),(169,103)],'violet',arrow=True);c.text(172,103,r'$a$',role='math')
    return c


def M24(directory):
    c=Canvas(174,93,'handdrawn','M24')
    # Follow the original compact horizontal encoder--latent--decoder organization.
    # Actual stroke data enter the recurrent computation; the output drives a pen action.
    c.image('source_sketch','assets/source_stroke_sketch.png',15,7,26,12)
    c.path([(29,7),(33,7)],'ink',arrow=True,lw=.5)
    c.text(50,7,r'$S=(S_1,\ldots,S_{N_s})$',role='small')
    c.text(32,17,'Backward encoder',role='small')
    c.text(32,51,'Forward encoder',role='small')
    ex=[6.5,19,31.5,46,58.5]
    for j,x in enumerate(ex):
        c.node('back'+str(j),x,28,10,13,'RNN',kind='model',color='teal',fill='tealsoft',role='small')
        c.node('forw'+str(j),x,62,10,13,'RNN',kind='model',color='blue',fill='bluesoft',role='small')
        top=[r'N_s',r'N_s-1',r'N_s-2','2','1'][j]
        bot=['1','2','3',r'N_s-1',r'N_s'][j]
        c.text(x,42,r'$S_{'+top+'}$',role='small')
        c.text(x,77,r'$S_{'+bot+'}$',role='small')
        c.path([(x,38.5),(x,34.5)],'teal',arrow=True,lw=.5)
        c.path([(x,73),(x,68.5)],'blue',arrow=True,lw=.5)
    for j in range(4):
        c.edge('back'+str(j),'back'+str(j+1),color='teal',kind='copy' if j==2 else 'data',lw=.55)
        c.edge('forw'+str(j),'forw'+str(j+1),color='blue',kind='copy' if j==2 else 'data',lw=.55)
    c.node('h',69,45,5.5,41,'',kind='stack',color='ink',fill='graysoft')
    c.text(69,45,r'$h$',role='symbol')
    c.path([(63.5,28),(66.25,28)],'teal',arrow=True,lw=.5)
    c.path([(63.5,62),(66.25,62)],'blue',arrow=True,lw=.5)
    c.node('sigma',79,28,5,5,r'$\sigma$',kind='circle',role='small')
    c.node('mu',79,62,5,5,r'$\mu$',kind='circle',role='small')
    c.path([(71.75,28),(76.5,28)],arrow=True,lw=.5)
    c.path([(71.75,62),(76.5,62)],arrow=True,lw=.5)
    c.text(88.5,5,r'$\mathcal N(0,I)$',role='small')
    c.node('eps',91,14,6,6,r'$\epsilon$',kind='circle',role='small')
    c.node('mul',91,28,5,5,r'$\times$',kind='sum',role='small')
    c.node('plus',91,62,5,5,r'$+$',kind='sum',role='symbol')
    c.path([(91,17),(91,25.5)],arrow=True,lw=.5)
    c.path([(81.5,28),(88.5,28)],arrow=True,lw=.5)
    c.path([(81.5,62),(88.5,62)],arrow=True,lw=.5)
    c.path([(91,30.5),(91,59.5)],arrow=True,lw=.55)
    c.node('init',91,74,10,6,r'$\tanh$',color='amber',fill='ambersoft',role='small')
    c.path([(91,64.5),(91,71)],'amber',arrow=True,lw=.5)
    c.text(95,67,r'$z$',role='small',color='amber')
    c.path([(93.5,62),(96.5,62),(96.5,82),(160.5,82)],'amber',lw=.5)
    c.text(169,82,r'$z$',role='small',color='amber')
    dx=[104,119,134,149.5,164.5]
    for j,x in enumerate(dx):
        c.node('dec'+str(j),x,62,10,13,'RNN',kind='model',color='rose',fill='rosesoft',role='small')
        c.node('head'+str(j),x,39,13.5,12,r'GMM\\+ pen',kind='trapezoid',color='violet',fill='violetsoft',role='small')
        c.path([(x,55.5),c.port('head'+str(j),'s')],'rose',arrow=True,lw=.55)
        yi=['1','2','3',r'N_{\max}-1',r'N_{\max}'][j]
        c.text(x+1.1,51.8,r'$y_{'+yi+'}$',role='small',anchor='west')
        c.text(x-4.7,49,r'$\tau$',role='small',color='violet')
        c.path([(x-3.5,48),c.port('head'+str(j),'s',-3.5)],'violet',arrow=True,lw=.4)
        out=['1','2','3',r'N_{\max}-1',r'N_{\max}'][j]
        c.text(x,27,r'$S^{\prime}_{'+out+'}$',role='small')
        c.path([c.port('head'+str(j),'n'),(x,30.5)],'violet',arrow=True,lw=.5)
        prev=['0','1','2',r'N_{\max}-2',r'N_{\max}-1'][j]
        c.text(x,77,r'$S_{'+prev+'}$',role='small')
        c.path([(x,73),(x,68.5)],arrow=True,lw=.5)
        # The off-centre latent input meets the actual lower-left model contour vertex.
        decoder=c.nodes['dec'+str(j)]
        z_port=(x-decoder['size_mm'][0]/2+1,decoder['center_mm'][1]+decoder['size_mm'][1]/2-.4)
        c.path([(x-4,82),(x-4,80),(x-8.5,80),(x-8.5,73.5),(x-4,73.5),z_port] if j>=3 else [(x-4,82),z_port],'amber',arrow=True,lw=.45)
    c.path([(96,74),(98,74),(98,62),(99,62)],'amber',arrow=True,lw=.55,extra='preaction={draw=SFWMwhite,line width=2pt}')
    c.text(97,58,r'$h_0$',role='small',anchor='east')
    for j in range(4):c.edge('dec'+str(j),'dec'+str(j+1),color='rose',kind='copy' if j==2 else 'data',lw=.55)
    # Sampled displacement and pen state act on the visible stroke; no mascot or ornamental sticker.
    c.path([(104,24),(104,10),(113,10)],'violet',arrow=True,lw=.5)
    c.path('(113,12) .. controls (117,5) and (121,15) .. (126,10)','ink',lw=.85)
    c.node('current_pen',126,10,1.2,1.2,'',kind='circle',fill='ink')
    c.path([(126,10),(137,7)],'teal',arrow=True,lw=.7)
    c.path([(137,7),(137.45,4.95),(139.05,6.55),(137,7)],'ink','paper',.45)
    c.path([(137,7),(137.14,6.36),(137.64,6.86),(137,7)],'ink','ink',.3)
    c.path([(137.45,4.95),(139.05,6.55),(144,1.7),(142.4,.8),(137.45,4.95)],'ink','ambersoft',.55)
    c.text(134,17,r'$\Delta x,\Delta y$',role='small')
    c.text(163,17,r'$p_1,p_2,p_3$',role='small')
    c.path([(154,5),(160,5)],'ink',lw=.8)
    c.path([(154,9),(160,9)],'ink',dashed=True,lw=.65)
    c.node('end_state',167,7,2,2,'',kind='circle',fill='ink')
    c.text(1.5,90,r'Encoder: $h_i^B,h_i^F$; $h=[h_{\rightarrow};h_{\leftarrow}]$',
           role='small',anchor='west')
    c.text(102,90,r'Decoder: $h_0,h_1,\ldots,h_{N_{\max}-1}$',
           role='small',anchor='west')
    return c


CASES={f'M{i}':globals()[f'M{i}'] for i in range(13,25)}
