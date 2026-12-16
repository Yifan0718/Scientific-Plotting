"""Object, matrix, tensor and scientific-geometry layouts from real papers."""
from method_renderer import Canvas

def moco():
    s=Canvas(83,103,'handdrawn','M06')
    s.node('loss',41.5,10,44,11,'Contrastive loss',kind='model',color='teal',fill='tealsoft',focus=True)
    s.node('q',14,34,9,9,r'$q$',kind='circle')
    # The queue is drawn as ordered, movable key records.  Its entrance,
    # exit and old-to-new order carry the mechanism; it is not a notebook icon.
    s.path('(31,26) .. controls (43,25.5) and (65,26.4) .. (78,26) -- (78,47)'
           ' .. controls (62,47.4) and (43,46.7) .. (31,47) -- cycle',
           color='teal',fill='tealsoft',lw=.75)
    for i,(x,label) in enumerate([(36,r'$k_1$'),(47,r'$k_2$'),(68,r'$k_K$')]):
        s.node('key'+str(i),x,35.5,9,13,label,kind='document',color='teal',fill='white',role='small')
    s.text(57,35.5,r'$\cdots$',role='small',color='teal')
    s.path([(75,44),(34,44)],color='teal',lw=.5,arrow=True)
    s.text(54,22,'FIFO key queue',role='panel')
    s.nodes['dictionary']={'id':'dictionary','center_mm':[54.5,36.5],'size_mm':[47,21],
                           'kind':'fifo_queue','label_tex':'','ordered_records':['key0','key1','key2']}
    s.node('old',24,53,9,12,r'$k_{\rm old}$',kind='document',color='muted',fill='paper',role='small')
    s.node('query_encoder',17,72,28,16,r'Query\\encoder',kind='model',fill='paper')
    s.node('key_encoder',64,72,31,16,r'Momentum\\encoder',kind='model',fill='tealsoft',color='teal')
    s.node('positive',64,55,9,8,r'$k^+$',kind='circle',color='teal',fill='tealsoft')
    s.node('query',17,94,28,13,r'Query view\\$x^{\mathrm{query}}$',kind='document')
    s.node('keys',64,94,31,13,r'Key views\\$x_i^{\mathrm{key}}$',kind='document')
    s.edge('query','query_encoder','n','s');s.edge('keys','key_encoder','n','s')
    s.edge('query_encoder','q','n','s')
    s.edge('key_encoder','positive','n','s',color='teal')
    s.edge('positive','key2','n','s',color='teal')
    s.edge('q','loss','n','w',via=[(14,10)])
    s.edge('dictionary','loss','w','s',via=[(27,36.5),(27,18),(41.5,18)],color='teal')
    s.edge('positive','loss','e','e',via=[(81,55),(81,10)],color='teal')
    s.edge('query_encoder','key_encoder',kind='ema',color='muted')
    s.text(40.5,67,'EMA',role='small',color='muted')
    s.edge('key0','old','s','e',via=[(36,53)],color='muted')
    s.text(43,56,'dequeue',role='small',color='muted')
    s.text(53,49,'enqueue',role='small',color='teal')
    return s

def clip():
    s=Canvas(174,99,'standard','M09')
    s.text(3,5,'(a) Contrastive pre-training',role='panel',anchor='west')
    s.text(80,5,'(b) Build a classifier from label text',role='panel',anchor='west')
    s.text(80,62,'(c) Zero-shot prediction',role='panel',anchor='west')
    s.node('text',16,23,25,18,r'Pepper the\\aussie pup',kind='document',role='small')
    s.node('text_encoder',49,23,27,19,r'Text\\encoder',kind='trapezoid',color='violet',fill='violetsoft')
    s.image('image','assets/source_xref_113.png',16,82,19,19)
    s.node('image_encoder',16,57,27,19,r'Image\\encoder',kind='trapezoid',color='teal',fill='tealsoft')
    s.node('matrix',51,59,31,31,'',kind='data',color='rule')
    for i in range(4):
        for j in range(4):
            s.node(f'sim{i}{j}',39.4+j*7.75,47.4+i*7.75,7.5,7.5,'',
                   kind='data',color='rule',fill='bluesoft' if i==j else 'white')
    for j,label in enumerate(['1','2','3','N']):
        s.text(39.4+j*7.75,40,rf'$T_{label}$',role='small',color='violet')
        s.text(32,47.4+j*7.75,rf'$I_{label}$',role='small',color='teal')
    s.edge('text','text_encoder')
    s.edge('image','image_encoder','n','s')
    s.edge('image_encoder','matrix',color='teal')
    s.edge('text_encoder','matrix','s','n',via=[(49,35),(51,35)],color='violet')
    s.text(51,83,r'Similarity $I_i^{\mathsf T}T_j$\\Diagonal: matched pairs',
           role='small',color='blue',width=45)
    s.node('labels',90,26,22,30,r'plane\\car\\dog\\bird',kind='document',fill='paper')
    s.node('prompts',120,26,30,18,r'A photo of\\a \{label\}.',kind='document',role='small')
    s.node('text_encoder_test',153,26,28,20,r'Text\\encoder',kind='trapezoid',color='violet',fill='violetsoft')
    s.node('classifier',151,49,39,11,r'$T_{\rm plane}\quad T_{\rm car}\quad T_{\rm dog}\quad T_{\rm bird}$',
           kind='data',color='violet',fill='violetsoft',role='small')
    s.image('test_image','assets/source_xref_114.png',90,79,19,19)
    s.node('image_encoder_test',119,79,27,19,r'Image\\encoder',kind='trapezoid',color='teal',fill='tealsoft')
    s.node('similarity',151,78,29,15,'Similarity',color='teal',fill='tealsoft')
    s.node('prediction',151,94,29,7,'dog',kind='document',color='amber',fill='ambersoft',focus=True,role='small')
    s.edge('labels','prompts');s.edge('prompts','text_encoder_test')
    s.edge('text_encoder_test','classifier','s','n',color='violet')
    s.edge('test_image','image_encoder_test');s.edge('image_encoder_test','similarity',color='teal')
    s.edge('classifier','similarity','s','n',color='violet')
    s.edge('similarity','prediction','s','n',color='amber')
    return s

def unet():
    import json
    from pathlib import Path
    layout=json.loads((Path(__file__).resolve().parents[1]/'methods/M10_unet/tensor_layout.json').read_text(encoding='utf-8'))['objects']
    s=Canvas(174,123,'standard','M10')
    shapes={}
    def tensor(key,spatial,channels,channel_label=True,size_label=True):
        o=layout[key];x,y=o['center_mm'];w,h=o['size_mm']
        copied=key.endswith('copy')
        s.path(f'({x-w/2},{y-h/2}) rectangle ({x+w/2},{y+h/2})',
               'blue','white' if copied else 'blue',lw=.25)
        s.nodes[key]={'id':key,'center_mm':[x,y],'size_mm':[w,h],'kind':'feature_map',
                      'label_tex':'','channels':channels,'spatial_size':[spatial,spatial],
                      'source_drawing_index':o['source_drawing_index']}
        shapes[key]=(x,y,w,h)
        if channel_label:
            if key=='e4b':
                # The up-convolution occupies the centre above this short map.
                # Place its channel count directly below its own map, clear of
                # the neighbouring 54^2 / 52^2 spatial-size labels.
                s.text(x,y+h/2+3,str(channels),role='small',color='muted')
            elif key in ('d0b','d1b','d2b'):
                # Keep channel numbers clear of the upward convolution edge.
                s.text(x+w/2+1.6,y-h/2-2.2,str(channels),role='small',color='muted',anchor='west')
            else:s.text(x,y-h/2-2.2,str(channels),role='small',color='muted')
        if size_label:
            sx,sy=o['size_label_center_mm']
            # Preserve the measured source y coordinate and keep the rotated
            # TeX glyphs clear of both maps, including the narrow bottom gaps.
            gap=1.79
            if key in ('d0b','d2b','e3b','e4b'):
                prev=shapes[key[:-1]+'a']
                gap=min(gap,(x-w/2-prev[0]-prev[2]/2)/2)
            sx=x-w/2-gap
            s.text(sx,sy,r'\rotatebox{90}{$'+str(spatial)+r'^2$}',role='small',color='muted')
    tensor('input',572,1)
    levels=[(64,570,568),(128,282,280),(256,138,136),(512,66,64),(1024,30,28)]
    for i,(ch,a,b) in enumerate(levels):
        if i:tensor('pool'+str(i),[284,140,68,32][i-1],ch//2,channel_label=False)
        tensor('e'+str(i)+'a',a,ch);tensor('e'+str(i)+'b',b,ch)
        s.edge('pool'+str(i) if i else 'input','e'+str(i)+'a',color='blue',lw=.8)
        s.edge('e'+str(i)+'a','e'+str(i)+'b',color='blue',lw=.8)
        if i:s.edge('e'+str(i-1)+'b','pool'+str(i),'s','n',color='rose',lw=.8)
    last='e4b'
    for j,(ch,up,a,b) in enumerate([(512,56,54,52),(256,104,102,100),(128,200,198,196),(64,392,390,388)]):
        tensor(f'd{j}copy',up,ch,channel_label=False)
        tensor(f'd{j}up',up,ch,channel_label=False,size_label=False)
        cx,cy,cw,chh=shapes[f'd{j}copy'];ux,uy,uw,uh=shapes[f'd{j}up']
        s.text((cx+ux)/2,uy-uh/2-2.2,str(ch*2),role='small',color='muted')
        tensor(f'd{j}a',a,ch);tensor(f'd{j}b',b,ch)
        s.edge(last,f'd{j}up','n','s',color='teal',lw=.8)
        s.edge(f'd{j}up',f'd{j}a',color='blue',lw=.8)
        s.edge(f'd{j}a',f'd{j}b',color='blue',lw=.8)
        s.edge('e'+str(3-j)+'b',f'd{j}copy',kind='copy',color='muted',lw=.85)
        last=f'd{j}b'
    tensor('output',388,2)
    s.edge(last,'output',color='violet',lw=.45,extra='double,double distance=.45pt')
    s.text(5,27.5,r'Input\\image',role='small',width=10)
    s.text(160,27.5,r'Output\\segmentation',role='small',width=25)
    for y,col,label in [(90,'blue',r'$3\times3$ conv, ReLU'),(97,'muted','Copy and crop'),
                        (104,'rose',r'$2\times2$ max pool'),(111,'teal',r'$2\times2$ up-conv'),
                        (118,'violet',r'$1\times1$ conv')]:
        s.path([(137,y),(143,y)],color=col,arrow=True,dashed=col=='muted',
               lw=.45 if y==118 else .85,extra='double,double distance=.45pt' if y==118 else '')
        s.text(145,y,label,role='small',anchor='west',width=28,align='left')
    return s

def nerf():
    s=Canvas(174,55,'scientific','M11')
    s.text(29,4.5,'(a) Position + direction',role='panel',width=57)
    s.text(94,4.5,'(b) Color + density',role='panel',width=49)
    s.text(135,4.5,'(c) Volume rendering',role='panel',width=31)
    s.text(162,4.5,r'(d) Rendering\\loss',role='panel',width=24)
    scale=174/346
    s.image('scientific_geometry','assets/nerf_vector_geometry.pdf',87,12+76*scale/2,174,76*scale)
    def label(px,py,tex,role='small',color='ink'):
        s.text((px-34)*scale,12+(py-52)*scale,tex,role=role,color=color)
    label(128.8,58.7,r'$(x,y,z,\theta,\phi)$')
    label(158.8,73.2,r'$F_\Theta$',role='symbol',color='teal')
    label(186.2,59.4,r'$(R{,}G{,}B{,}\sigma)$')
    label(245.0,60.7,'Ray 1',color='rose')
    label(182.6,72.2,'Ray 2',color='blue')
    label(277.0,66.2,r'$\sigma$')
    label(277.0,96.3,r'$\sigma$')
    label(303.0,68.3,'Ray 1')
    label(303.0,98.3,'Ray 2')
    label(303.0,118.0,'Ray distance')
    for py in (74.0,103.5):label(365.5,py,'g.t.')
    for py in (66.5,96.5):label(377.1,py,r'$ {}^2$')
    for py in (80.3,110.3):label(377.1,py,r'$ {}_2$')
    s.groups.extend([
        {'semantic_role':'sample positioned rays','source_region_pdf_bp':[34,60,149,124]},
        {'semantic_role':'query shared neural field','source_region_pdf_bp':[151,52,273,124]},
        {'semantic_role':'integrate original conceptual density profiles','source_region_pdf_bp':[278,67,326,115]},
        {'semantic_role':'compare rendered pixels with ground truth','source_region_pdf_bp':[334,67,380,115]}
    ])
    return s

def ldm():
    s=Canvas(174,92,'standard','M12')
    s.group(43,6,94,82,fill='tealsoft')
    s.text(88,10,'Latent space',role='panel')
    s.text(16,5,'Pixel space',role='panel')
    s.text(155,5,'Conditioning',role='panel')
    s.node('input',11,20,13,14,r'$x$',kind='document',fill='rosesoft')
    s.node('enc',31,20,15,19,r'$\mathcal E$',kind='trapezoid',color='blue',fill='bluesoft')
    s.node('z',52,20,9,16,r'$z$',kind='stack',color='teal',fill='tealsoft')
    s.node('diffuse',88,20,47,10,'Forward diffusion',fill='paper',role='small')
    s.node('zT',129,20,9,16,r'$z_T$',kind='stack',color='teal',fill='tealsoft')
    s.node('zt',129,49,10,16,r'$z_t$',kind='stack',color='teal',fill='tealsoft')
    s.node('previous',52,49,12,17,r'$z_{t-1}$',kind='stack',color='teal',fill='tealsoft',role='small')
    s.group(65,31,55,33,fill='white')
    s.text(92.5,34.5,r'Denoising U-Net $\epsilon_\theta$',role='small')
    # One connected contracting/bottleneck/expanding silhouette.  Skip links
    # terminate on the actual sloping layer contours, not above the network.
    s.path([(66,39),(92,47),(94,47),(119,39),(119,62),
            (94,58),(92,58),(66,62),(66,39)],'blue','bluesoft',lw=.65)
    for y,xl,xr in [(40,69.25,115.875),(42,75.75,109.625),(44,82.25,103.375)]:
        s.path([(xr,y),(xl,y)],color='muted',arrow=True,dashed=True,lw=.45)
    for i,x in enumerate([73,86,100,113]):
        s.node('attn'+str(i),x,52,11,12,r'$Q$\\$K,V$',fill='ambersoft',color='amber',role='small')
    s.nodes['unet']={'id':'unet','center_mm':[92.5,49],'size_mm':[55,33],'kind':'denoising_network','label_tex':r'$\epsilon_\theta$','cross_attention_sites':4,'skip_links':3}
    s.node('condition',155,20,31,22,r'Text / maps\\images / features',kind='document',fill='paper',role='small')
    s.node('condition_encoder',155,43,29,17,r'Encoder $\tau_\theta$',kind='model',fill='violetsoft',color='violet',role='small')
    s.node('switch',145,68,7,6,'',kind='box',color='violet')
    s.path([(147.5,68),(142.5,68)],color='violet',lw=.6)
    for i,(xx,yy) in enumerate([(142.5,68),(145,66),(147.5,68)]):
        s.node('switch_port'+str(i),xx,yy,.7,.7,'',kind='point',color='violet',fill='violet')
    s.node('z0',52,82,10,10,r'$z_0$',kind='stack',fill='tealsoft',color='teal')
    s.node('dec',31,82,15,14,r'$\mathcal D$',kind='trapezoid',color='blue',fill='bluesoft')
    s.node('output',11,82,13,12,r'$\tilde x$',kind='document',fill='rosesoft')
    for aa,bb in [('input','enc'),('enc','z'),('z','diffuse'),('diffuse','zT')]:s.edge(aa,bb)
    s.edge('zT','zt','s','n',color='teal')
    s.edge('zt','unet','w','e',color='teal')
    s.edge('unet','previous','w','e',color='teal')
    s.edge('previous','zt','s','s',via=[(52,75),(129,75)],color='teal',kind='control')
    s.text(91,72,'Repeat denoising',role='small',color='teal')
    s.edge('previous','z0','s','n',color='teal')
    s.edge('z0','dec','w','e');s.edge('dec','output','w','e')
    s.edge('condition','condition_encoder','s','n',color='violet')
    s.edge('condition_encoder','switch','s','e',via=[(155,68)],color='violet')
    for i,x in enumerate([73,86,100,113]):
        s.edge('switch','attn'+str(i),'w','s',via=[(x,68)],color='violet')
    s.edge('switch','zt','n','e',via=[(145,56),(137.5,56),(137.5,49)],kind='control',color='violet')
    s.text(138.8,53.8,'Concat',role='small',color='violet',anchor='west')
    s.text(156,77,'Switch',role='small',color='violet')
    s.text(91,83,r'$Q$: latent; $K,V$: condition',role='small')
    return s
