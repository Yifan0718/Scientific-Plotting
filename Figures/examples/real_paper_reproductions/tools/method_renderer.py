"""Native-size, locally scoped TeX renderer for real-paper reconstruction studies."""
from __future__ import annotations
import hashlib
import json
import math
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys

EXAMPLES=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(EXAMPLES))
from pdf_text_placement import verify_native_placement, extract_pdf_glyphs
sys.path.insert(0,str(EXAMPLES/'fig1_paper_suite/tools'))
from tex_engine import tex_command

COLORS={'ink':'233841','muted':'63747C','rule':'CBD4D7','paper':'FBF8F0',
        'teal':'176C74','tealsoft':'E4F0EF','blue':'3E6996','bluesoft':'E9F0F8',
        'amber':'AB6A13','ambersoft':'FAE9C8','rose':'A34F64','rosesoft':'F5E7EC',
        'violet':'765590','violetsoft':'EFE8F4','white':'FFFFFF','graysoft':'F2F4F5'}

def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def write(path,text):Path(path).write_text(text,encoding='utf-8',newline='\n')
def coord(p):return '('+','.join(f'{v:.4f}'.rstrip('0').rstrip('.') for v in p)+')'

class Canvas:
    def __init__(self,width=174,height=80,style='standard',case_id=''):
        if style not in ('standard','lineart','handdrawn','scientific'):raise ValueError(style)
        self.width,self.height,self.style,self.case_id=width,height,style,case_id
        self.lines=[r'\begingroup%']
        self.lines += [r'\definecolor{SFWM'+k+'}{HTML}{'+v+'}%' for k,v in COLORS.items()]
        self.lines += [r'\begin{tikzpicture}[x=1mm,y=-1mm,font=\FigLabelFont,>=Latex]',
                       rf'\path[use as bounding box] (0,0) rectangle ({width},{height});']
        self.nodes={};self.edges=[];self.texts=[];self.assets=[];self.groups=[]
        self.model_port_marks=[];self._model_ports_drawn=False

    def color(self,c):
        if c.startswith('SFWM'):return c
        if self.style=='lineart':
            if c.endswith('soft') or c in ('paper','white'):c='white'
            elif c!='rule':c='ink'
        if '!' in c:return '!'.join(self.color(v) if v in COLORS else v for v in c.split('!'))
        return 'SFWM'+c

    def raw(self,line):self.lines.append(line)

    def path(self,points,color='ink',fill=None,lw=.65,arrow=False,dashed=False,extra=''):
        opts=[f'draw={self.color(color)}',f'line width={lw}pt','line join=round','line cap=round']
        if fill:opts.append('fill='+self.color(fill))
        if arrow:opts.append('-{Latex[length=1.6mm,width=1.05mm]}')
        if dashed:opts.append('dashed')
        if extra:opts.append(extra)
        path=points if isinstance(points,str) else ' -- '.join(coord(p) for p in points)
        self.raw(r'\draw['+','.join(opts)+'] '+path+';')

    def text(self,x,y,label,role='label',width=None,anchor='center',align='center',
             color='ink',bold=False):
        font={'label':r'\FigLabelFont','small':r'\FigSmallFont','panel':r'\FigPanelFont',
              'symbol':r'\FigSymbolFont','math':r'\FigMathFont'}[role]
        if bold:font+=r'\bfseries'
        opts=[f'anchor={anchor}',f'align={align}','inner sep=0pt',
              f'text={self.color(color)}','font={'+font+'}']
        if width:opts.append(f'text width={width}mm')
        self.raw(r'\node['+','.join(opts)+'] at '+coord((x,y))+' {'+label+'};')
        self.texts.append({'position_mm':[x,y],'text_tex':label,'role':role,'width_mm':width})

    def group(self,x,y,w,h,label='',color='rule',fill=None,top_label=True):
        self.path(f'({x},{y}) rectangle ({x+w},{y+h})',color,fill,lw=.45,
                  extra='rounded corners=1mm')
        if label:self.text(x+2,y+3,label,role='panel',anchor='west',align='left',width=w-4)
        self.groups.append({'box_mm':[x,y,w,h],'label_tex':label})

    def shape(self,x,y,w,h,kind,color,fill,focus=False):
        a,b=w/2,h/2;lw=.85 if focus else .6
        self.raw(r'\begin{scope}[shift={'+coord((x,y))+'}]')
        hand=self.style=='handdrawn'
        if kind in ('circle','sum','point'):
            if hand:
                self.path(f'({-a},0) .. controls ({-a},{-b*.7}) and ({-a*.4},{-b-.2}) .. (0,{-b})'
                          f' .. controls ({a*.7},{-b}) and ({a+.15},{-b*.5}) .. ({a},0)'
                          f' .. controls ({a},{b*.7}) and ({a*.35},{b+.2}) .. (0,{b})'
                          f' .. controls ({-a*.7},{b}) and ({-a-.15},{b*.4}) .. ({-a},0) -- cycle',
                          color,fill,lw)
            else:self.path(f'(0,0) ellipse ({a} and {b})',color,fill,lw)
        elif kind in ('document','token','image'):
            fold=min(w*.12,h*.25,3)
            if hand:
                outline=f'({-a},{-b+.2}) .. controls (0,{-b-.25}) and ({a*.4},{-b+.2}) .. ({a-fold},{-b})'
                outline+=f' -- ({a},{-b+fold}) -- ({a-.1},{b}) .. controls (0,{b+.2}) and ({-a*.5},{b-.1}) .. ({-a},{b-.1}) -- cycle'
            else:outline=f'({-a},{-b}) -- ({a-fold},{-b}) -- ({a},{-b+fold}) -- ({a},{b}) -- ({-a},{b}) -- cycle'
            self.path(outline,color,fill,lw)
            self.path(f'({a-fold},{-b}) -- ({a-fold},{-b+fold}) -- ({a},{-b+fold})',color,lw=.4)
        elif kind in ('memory','notebook'):
            self.path(f'({-a+1},{-b+1}) -- ({a},{-b+.6}) -- ({a},{b}) -- ({-a+1},{b}) -- cycle',color,'white',.4)
            self.path(f'({-a},{-b}) .. controls (0,{-b-.25}) and ({a*.5},{-b+.15}) .. ({a-.8},{-b})'
                      f' -- ({a-1},{b-1.1}) -- ({-a},{b-1}) -- cycle',color,fill,lw)
            self.path(f'({-a+2.5},{-b+.5}) -- ({-a+2.5},{b-1.5})',color,lw=.4)
            for yy in (-b+3,0,b-3):
                self.path(f'({-a-1},{yy+.6}) .. controls ({-a-2},{yy-1.3}) and ({-a+.3},{yy-1.6}) .. ({-a+1},{yy})',color,lw=.5)
        elif kind=='stack':
            for dx,dy in ((1.8,-1.8),(.9,-.9),(0,0)):
                self.path(f'({-a+dx},{-b+dy}) rectangle ({a+dx},{b+dy})',color,fill,lw=.45 if dx else lw)
        elif kind=='model' and hand:
            self.path(f'({-a+1},{-b+.25}) .. controls ({-a*.4},{-b-.5}) and ({a*.6},{-b+.3}) .. ({a-1},{-b+.1})'
                      f' .. controls ({a+.2},{-b+1}) and ({a},{b-1}) .. ({a-1},{b-.3})'
                      f' .. controls (0,{b+.15}) and ({-a*.6},{b-.2}) .. ({-a+1},{b-.4})'
                      f' .. controls ({-a-.3},{b-1}) and ({-a-.2},{-b+1}) .. ({-a+1},{-b+.25}) -- cycle',
                      color,fill,lw)
            # Connector marks are drawn from actual edges at finish time.
            # A model does not acquire unused left/right ports as decoration.
        elif kind=='trapezoid':
            self.path(f'({-a},{-b}) -- ({a},{-b*.55}) -- ({a},{b*.55}) -- ({-a},{b}) -- cycle',color,fill,lw)
        else:
            self.path(f'({-a},{-b}) rectangle ({a},{b})',color,fill,lw,
                      extra='rounded corners=.65mm' if kind in ('model','box') else '')
        self.raw(r'\end{scope}')

    def node(self,key,x,y,w,h,label='',kind='box',color='ink',fill='white',
             focus=False,role='label'):
        if key in self.nodes:raise ValueError('Duplicate node '+key)
        self.shape(x,y,w,h,kind,color,fill,focus)
        inset=1.2 if kind in ('circle','sum','point') else 3.2
        if label:self.text(x,y,label,role=role,width=max(1,w-inset),bold=focus)
        self.nodes[key]={'id':key,'center_mm':[x,y],'size_mm':[w,h],'label_tex':label,
                         'kind':kind,'color':color,'fill':fill}
        return key

    def port(self,key,side,offset=0):
        n=self.nodes[key];x,y=n['center_mm'];w,h=n['size_mm']
        if n['kind'] in ('circle','sum','point'):
            if side in ('e','w'):extent=w/2*math.sqrt(max(0,1-(offset/(h/2))**2))
            else:extent=h/2*math.sqrt(max(0,1-(offset/(w/2))**2))
            return {'e':(x+extent,y+offset),'w':(x-extent,y+offset),
                    'n':(x+offset,y-extent),'s':(x+offset,y+extent)}[side]
        if n['kind']=='trapezoid' and side in ('n','s'):
            # The sloped top/bottom meet the centre column at 0.775*h/2.
            extent=h/2*(.775-.45*offset/w)
            return (x+offset,y-extent if side=='n' else y+extent)
        return {'e':(x+w/2,y+offset),'w':(x-w/2,y+offset),
                'n':(x+offset,y-h/2),'s':(x+offset,y+h/2)}[side]

    def edge(self,source,target,start='e',end='w',via=(),color='ink',
             kind='data',source_offset=0,target_offset=0,arrow=True,lw=.65,extra=''):
        points=[self.port(source,start,source_offset),*via,self.port(target,end,target_offset)]
        self.path(points,color,lw=lw,arrow=arrow,dashed=kind in ('ema','gradient','control','copy'),extra=extra)
        self.edges.append({'source':source,'target':target,'points_mm':points,'kind':kind,
                           'source_port':start,'target_port':end,'color':color,'arrow':arrow,'line_style':extra})

    def draw_connected_model_ports(self):
        if self._model_ports_drawn or self.style!='handdrawn':return
        self._model_ports_drawn=True
        seen=set()
        for edge in self.edges:
            for endpoint,index in (('source',0),('target',-1)):
                key=edge[endpoint]
                node=self.nodes[key]
                if node.get('kind')!='model':continue
                side=edge[endpoint+'_port']
                side={'left':'w','right':'e','top':'n','bottom':'s'}.get(side,side)
                if side not in ('w','e','n','s'):
                    raise ValueError('Unsupported model port side: '+str(side))
                if 'points_mm' in edge:point=edge['points_mm'][index]
                elif endpoint+'_xy_mm' in edge:point=edge[endpoint+'_xy_mm']
                else:raise ValueError('Connected model edge is missing its physical endpoint')
                ident=(key,side,round(point[0],4),round(point[1],4))
                if ident in seen:continue
                seen.add(ident)
                inward={'w':(1,0),'e':(-1,0),'n':(0,1),'s':(0,-1)}[side]
                tangent=(0,1) if side in ('w','e') else (1,0)
                x,y=point
                points=[(x+tangent[0]*t+inward[0]*depth,
                         y+tangent[1]*t+inward[1]*depth)
                        for t,depth in ((-.9,0),(-.9,1.4),(.9,1.4),(.9,0))]
                self.path(points,node.get('color','ink'),lw=.45)
                self.model_port_marks.append({'node':key,'side':side,'position_mm':list(point)})

    def image(self,key,path,x,y,w,h):
        self.raw(r'\node[inner sep=0pt] at '+coord((x,y))+' {'
                 +rf'\includegraphics[width={w}mm,height={h}mm,keepaspectratio]{{\detokenize{{{Path(path).as_posix()}}}}}'+'};')
        self.nodes[key]={'id':key,'center_mm':[x,y],'size_mm':[w,h],'kind':'source_image','label_tex':''}
        self.assets.append({'path':Path(path).as_posix(),'center_mm':[x,y],'max_size_mm':[w,h]})

    def finish(self,directory):
        directory=Path(directory);directory.mkdir(parents=True,exist_ok=True)
        self.draw_connected_model_ports()
        write(directory/'figure.tex','\n'.join(self.lines+[r'\end{tikzpicture}%',r'\endgroup%'])+'\n')
        scene={'case_id':self.case_id,'style':self.style,'canvas_mm':[self.width,self.height],
               'nodes':list(self.nodes.values()),'edges':self.edges,'texts':self.texts,
               'groups':self.groups,'assets':self.assets,'model_port_marks':self.model_port_marks}
        write(directory/'scene.json',json.dumps(scene,ensure_ascii=False,indent=2)+'\n')
        return scene

def build_case(directory,canvas,engine='pdflatex',tex_env=None,font_profile='paper-serif',paper_fonts=None):
    import fitz
    profiles=('paper-serif','coordinated-sans','computer-modern','latin-modern','manuscript')
    if font_profile not in profiles:raise ValueError('Unknown font profile: '+font_profile)
    if font_profile=='manuscript' and paper_fonts is None:
        raise ValueError('manuscript font profile requires the manuscript paper_fonts source')
    directory=Path(directory).resolve();scene=canvas.finish(directory)
    fontfile=Path(paper_fonts) if paper_fonts else EXAMPLES/'paper_fonts.tex'
    if font_profile=='computer-modern':fonts=r'\usepackage{fix-cm,amsmath,amssymb}'+'\n'
    elif font_profile=='latin-modern':fonts=r'\usepackage[T1]{fontenc}'+'\n'+r'\usepackage{fix-cm,lmodern,amsmath,amssymb}'+'\n'
    else:fonts=fontfile.read_text(encoding='utf-8')
    if font_profile=='coordinated-sans':fonts+=r'\providecommand{\FigureFontFamily}{\sffamily}'+'\n'
    if font_profile=='manuscript':fonts+=r'\providecommand{\FigureFontFamily}{\normalfont}'+'\n'
    write(directory/'paper_fonts.tex',fonts)
    shutil.copyfile(EXAMPLES/'figure_typography.tex',directory/'figure_typography.tex')
    preamble=r'''\usepackage{graphicx,xcolor,tikz}
\usetikzlibrary{arrows.meta,calc,positioning,shapes.geometric}
\input{figure_typography.tex}
'''
    write(directory/'preamble.tex',preamble)
    write(directory/'standalone.tex',r'''\documentclass[tikz,border=0pt]{standalone}
\input{paper_fonts.tex}
\input{preamble.tex}
\ifdefined\pdfinfoomitdate\pdfinfoomitdate=1\fi
\ifdefined\pdftrailerid\pdftrailerid{}\fi
\begin{document}
\input{figure.tex}
\end{document}
''')
    paper_source=r'''\documentclass[10pt,a4paper]{article}
\usepackage[textwidth=174mm,top=17mm,bottom=20mm,columnsep=6mm]{geometry}
\input{paper_fonts.tex}
\input{preamble.tex}
\ifdefined\pdfinfoomitdate\pdfinfoomitdate=1\fi
\ifdefined\pdftrailerid\pdftrailerid{}\fi
\usepackage{caption,catchfile,multicol}
\usepackage[hidelinks]{hyperref}
\captionsetup{font=small,labelfont=bf}
\CatchFileDef{\SFWCurrentCaption}{caption.tex}{\endlinechar=32}
\newsavebox{\SFWCurrentFigure}
\AtBeginDocument{\sbox{\SFWCurrentFigure}{\input{figure.tex}\unskip}
\ifdim\wd\SFWCurrentFigure>\textwidth
\PackageError{real-paper-reproduction}{Native figure exceeds manuscript width}{Reflow the source.}\fi}
\brokenpenalty=10000\widowpenalty=10000\clubpenalty=10000
\begin{document}
\section*{\input{title.tex}}
\begin{center}
\usebox{\SFWCurrentFigure}
\captionof{figure}{\SFWCurrentCaption}\label{fig:reconstructed}
\end{center}
\begin{multicols}{2}\raggedcolumns
\input{body.tex}
\end{multicols}
\end{document}
'''
    if canvas.width<=83.03:
        paper_source=paper_source.replace('[10pt,a4paper]','[10pt,twocolumn,a4paper]')
        paper_source=paper_source.replace('columnsep=6mm','columnsep=8mm')
        paper_source=paper_source.replace(r'\wd\SFWCurrentFigure>\textwidth',
                                          r'\wd\SFWCurrentFigure>\columnwidth')
        paper_source=paper_source.replace(r'\begin{multicols}{2}\raggedcolumns','')
        paper_source=paper_source.replace(r'\end{multicols}','')
    write(directory/'paper.tex',paper_source)
    env=os.environ.copy()
    if tex_env:env.update(json.loads(Path(tex_env).read_text(encoding='utf-8')))
    commands=[]
    for name,passes in (('standalone.tex',1),('paper.tex',2)):
        for n in range(passes):
            command=tex_command(engine,name)
            p=subprocess.run(command,cwd=directory,env=env,capture_output=True,text=True,
                             encoding='utf-8',errors='replace',timeout=180)
            write(directory/(Path(name).stem+f'.pass{n+1}.txt'),p.stdout+'\n'+p.stderr)
            commands.append({'argv':command,'pass':n+1,'returncode':p.returncode})
            if p.returncode:raise RuntimeError(f'{directory.name}/{name}: '+p.stdout[-2400:])
        log=(directory/Path(name).with_suffix('.log')).read_text(encoding='utf-8',errors='replace')
        defects=[token for token in ('Missing character:','LaTeX Font Warning:',
                  'Overfull \\hbox','Overfull \\vbox') if token in log]
        if defects:raise RuntimeError(f'{directory.name}/{name}: '+', '.join(defects)+'; inspect complete log')
    shutil.copyfile(directory/'standalone.pdf',directory/'figure.pdf')
    reports={}
    for name in ('figure','paper'):
        doc=fitz.open(directory/(name+'.pdf'));pages=[]
        for i,page in enumerate(doc):
            fonts=[]
            for font in page.get_fonts(full=True):
                _,_,kind,data=doc.extract_font(font[0])
                fonts.append({'name':font[3],'kind':kind,'embedded_bytes':len(data)})
            spans=[s for block in page.get_text('dict')['blocks'] for line in block.get('lines',[]) for s in line['spans']]
            outside=[s['text'] for s in spans if s['text'].strip()
                     and not (page.rect+(-.2,-.2,.2,.2)).contains(fitz.Rect(s['bbox']))]
            if outside:raise RuntimeError(f'{directory.name}/{name}: text outside PDF page: '+str(outside))
            for dpi in ((96,300) if name=='figure' else (144,)):
                target=directory/(f'{name}_{i+1}_{dpi}dpi.png')
                page.get_pixmap(dpi=dpi,alpha=False).save(target)
            if name=='figure' and i==0:
                page.get_pixmap(dpi=180,alpha=False).save(directory/'figure.png')
                write(directory/'figure.svg',page.get_svg_image(text_as_path=True))
                page.get_pixmap(dpi=96,colorspace=fitz.csGRAY,alpha=False).save(directory/'figure_gray.png')
            pages.append({'page':i+1,'size_mm':[page.rect.width*25.4/72,page.rect.height*25.4/72],
                          'fonts':fonts,'spans':[{k:s[k] for k in ('text','font','size','bbox')} for s in spans],
                          'glyphs':extract_pdf_glyphs(page),
                          'all_fonts_embedded':all(f['embedded_bytes']>0 for f in fonts),
                          'type3_count':sum(f['kind']=='Type3' for f in fonts)})
        reports[name]={'sha256':sha(directory/(name+'.pdf')),'pages':pages}
    dimensions=reports['figure']['pages'][0]['size_mm']
    geometry_ok=abs(dimensions[0]-canvas.width)<.03 and abs(dimensions[1]-canvas.height)<.03
    fonts_ok=all(p['all_fonts_embedded'] and not p['type3_count'] for r in reports.values() for p in r['pages'])
    def placement_report(report):
        return {'pages':[{'page':page['page'],'glyphs':page['glyphs'],'spans':[
            {'text':span['text'],'font':span['font'],'size_pdf_bp':span['size'],
             'bbox_pdf_bp':span['bbox']} for span in page['spans']]} for page in report['pages']]}
    placement=verify_native_placement(placement_report(reports['figure']),placement_report(reports['paper']))
    placement_ok=placement['status']=='PASS'
    report={'status':'BUILT_CANDIDATE' if geometry_ok and fonts_ok and placement_ok else 'FAIL_ENGINEERING',
            'case_id':canvas.case_id,'native_canvas_mm':[canvas.width,canvas.height],
            'native_size_matches':geometry_ok,'font_profile':font_profile,'font_embedding_pass':fonts_ok,
            'native_placement':placement,'execution_platform':platform.platform(),
            'native_platform':platform.system(),'log_defects':[],
            'renderer_sha256':sha(Path(__file__)),
            'placement_verifier_sha256':sha(EXAMPLES/'pdf_text_placement.py'),
            'commands':commands,'pdfs':reports,
            'inputs':{p.name:sha(p) for p in directory.iterdir() if p.is_file() and p.suffix in ('.tex','.json','.py') and p.name!='build_report.json'}}
    write(directory/'build_report.json',json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    if not geometry_ok or not fonts_ok or not placement_ok:raise RuntimeError('Engineering audit failed '+directory.name)
    return report
