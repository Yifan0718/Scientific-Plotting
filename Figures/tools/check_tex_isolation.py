#!/usr/bin/env python3
"""Compile adversarial multi-figure, ID and host-style regression fixtures.

Run on TeX Live/MacTeX/MiKTeX with the normal plotting dependencies. Every command
uses an argv array, UTF-8 files and pathlib. No shell, Bash or platform emulation.
A PASS is an engineering result; illustration approval remains a separate review.
"""
from __future__ import annotations
import argparse
import copy
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(value, encoding='utf-8', newline='\n')


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_module(name, path):
    sys.path.insert(0, str(path.parent))
    spec=importlib.util.spec_from_file_location(name, path)
    module=importlib.util.module_from_spec(spec)
    sys.modules[name]=module
    spec.loader.exec_module(module)
    return module


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--output', type=Path, required=True)
    ap.add_argument('--engine', default='pdflatex')
    ap.add_argument('--tex-env', type=Path)
    ap.add_argument('--semantic-output', type=Path, help='A freshly built semantic-comic job to import live')
    args=ap.parse_args()
    out=args.output.expanduser().resolve()
    if out.exists():ap.error('Output exists; use a new directory.')
    executable=shutil.which(args.engine)
    if not executable:ap.error('TeX executable not found: '+args.engine)
    env=os.environ.copy()
    if args.tex_env:env.update({str(k):str(v) for k,v in json.loads(args.tex_env.read_text(encoding='utf-8')).items()})
    env.update(PYTHONUTF8='1', PYTHONDONTWRITEBYTECODE='1', SOURCE_DATE_EPOCH='1796688000', FORCE_SOURCE_DATE='1')
    env['PATH']=str(Path(executable).parent)+os.pathsep+env.get('PATH','')
    out.mkdir(parents=True)
    job=out/'主稿 space';job.mkdir()
    logdir=out/'logs';logdir.mkdir()
    report={'status':'RUNNING', 'platform':platform.platform(), 'native_platform':platform.system(),
            'python':sys.version, 'engine':executable, 'commands':[], 'checks':[],
            'scope':'Identifier identity, actual PDF values, host TikZ isolation, import paths and font interfaces'}

    def check(label, condition, evidence):
        if not condition:raise AssertionError(label+': '+str(evidence))
        report['checks'].append({'check':label,'status':'PASS','evidence':evidence})
        print('PASS '+label,flush=True)

    def run(label, command, cwd=job, expect_failure=False):
        p=subprocess.run([str(x) for x in command],cwd=cwd,env=env,capture_output=True,text=True,
                         encoding='utf-8',errors='replace',timeout=240)
        path=logdir/(label+'.txt');write(path,p.stdout+'\n'+p.stderr)
        report['commands'].append({'label':label,'argv':[str(x) for x in command],
                                   'cwd':str(cwd),'returncode':p.returncode,
                                   'log':path.relative_to(out).as_posix(),'log_sha256':digest(path)})
        if (p.returncode==0)==expect_failure:raise RuntimeError(label+': '+p.stdout[-1800:]+p.stderr[-500:])
        return p

    def tex(name, source, passes=2, failure=None, cwd=job):
        write(cwd/(name+'.tex'),source)
        for n in range(passes):
            p=run(name+'_'+str(n+1),[executable,'-interaction=nonstopmode','-halt-on-error',
                  '-file-line-error','-no-shell-escape',name+'.tex'],cwd,failure is not None)
            if failure is not None:
                check(name+' expected diagnostic',''.join(failure.split()) in ''.join(p.stdout.split()),{'message':failure})
                return
        log=(cwd/(name+'.log')).read_text(encoding='utf-8',errors='replace')
        bad=[x for x in ('Missing character:','LaTeX Font Warning:','Overfull \\hbox','Overfull \\vbox') if x in log]
        check(name+' clean TeX log',not bad,{'warnings':bad,'passes':passes})

    try:
        import fitz
        import numpy as np
        from PIL import Image
        sys.path.insert(0,str(ROOT/'examples'))
        from tex_metric_registry import metric_macro, write_metric_definitions
        ids=['a-1','a_1','a1','A1','a__1','a--1','1','a','b']
        tuples=[('case',a,'method',b) for a in ids for b in ids]
        names=[metric_macro(*x) for x in tuples]
        check('injective legal-ID tuples',len(names)==len(set(names)),{'tuples':len(tuples),'IDs':ids})

        # Use the actual scientific image fixture and the public qualitative builder.
        source=ROOT/'examples/qualitative_grid/paper_configs/with_reference.json'
        config=json.loads(source.read_text(encoding='utf-8'))
        remap={'baseline':'m-1','ours':'m_1','reference':'truth'}
        for method in config['methods']:method['id']=remap[method['id']]
        config['method_order']=[remap[x] for x in config['method_order']]
        for key in ('focus_method','baseline_method'):config[key]=remap[config[key]]
        config['residuals']['reference_method']='truth'
        for ident,case in zip(('a-1','a_1'),config['cases']):
            case['id']=ident
            for item in case['annotations']:item['methods']=[remap[x] for x in item['methods']]
            images={}
            for key,value in case['images'].items():
                src=(source.parent/value['path']).resolve()
                dst=out/'inputs'/src.name;dst.parent.mkdir(exist_ok=True);shutil.copyfile(src,dst)
                images[remap[key]]={**value,'path':'inputs/'+dst.name}
            case['images']=images
        cfgs={}
        for label in ('A','B'):
            cfg=copy.deepcopy(config);cfg['figure_id']='collision_'+label
            if label=='B':
                cfg['cases'].reverse()
                for ident,case in zip(('a-1','a_1'),cfg['cases']):case['id']=ident
            cfgpath=out/('config_'+label+'.json');write(cfgpath,json.dumps(cfg,ensure_ascii=False,indent=2)+'\n')
            target=job/('数据 '+label)
            run('qualitative_'+label,[sys.executable,ROOT/'examples/qualitative_grid/build_paper.py',
                '--config',cfgpath,'--output-dir',target])
            cfgs[label]=json.loads((target/'metrics_index.json').read_text(encoding='utf-8'))
            expected=[x for x in cfgs[label]['metrics'] if x['parts'][-1]=='mae']
            check(label+' actual builder preserves four colliding IDs',len(expected)==4 and len({x['macro'] for x in expected})==4,
                  {'metrics':expected,'omitted_ambiguous_aliases':cfgs[label]['omitted_aliases']})

        # The ablation route previously had a second lossy ID-to-command mapper.
        focus_code=r'''from pathlib import Path
import json,sys
root=Path(sys.argv[1]);out=Path(sys.argv[2]);sys.path.insert(0,str(root/'examples/contribution_focus'))
from build_paper import write_analysis_metrics
s=json.loads((root/'examples/contribution_focus/paper_outputs/analysis.json').read_text(encoding='utf-8'))
for row,ident in zip(s['ablations'],['ab_c','ab__c','ab_1']):row['id']=ident
write_analysis_metrics(s,out/'ablation_metrics.tex')
'''
        write(out/'make_ablation_fixture.py',focus_code)
        run('ablation_IDs',[sys.executable,out/'make_ablation_fixture.py',ROOT,job])
        ablations=json.loads((job/'metrics_index.json').read_text(encoding='utf-8'))
        abrows=[x for x in ablations['metrics'] if 'ablation' in x['parts']]
        check('ablation IDs preserve underscores and digits',len(abrows)==3 and len({x['macro'] for x in abrows})==3,
              {'metrics':abrows,'omitted_ambiguous_aliases':ablations['omitted_aliases']})

        for name in ('figure_typography.tex','paper_fonts.tex','figure_metrics.tex'):
            shutil.copyfile(ROOT/'examples'/name,job/name)
        semantic=load_module('sfw_semantic_build',ROOT/'examples/semantic_comics/build.py')
        write(job/'semantic_preamble.tex',semantic.preamble())
        shutil.copyfile(ROOT/'examples/fig1_paper_suite/tex/figure_preamble.tex',job/'suite_preamble.tex')
        common=r'''\documentclass[10pt,letterpaper]{article}
\usepackage[left=18mm,right=18mm,top=15mm,bottom=15mm]{geometry}
\input{paper_fonts.tex}
\usepackage{graphicx,tikz,pgf,caption,catchfile,import}
\usetikzlibrary{arrows.meta}
\input{figure_metrics.tex}
\def\FigureTypographySource{figure_typography.tex}
\tikzset{every picture/.style={font=\sffamily\fontsize{12}{14.4}\selectfont},>=Stealth,
 op/.style={draw=blue,text=blue,fill=gray!10,minimum width=50mm,minimum height=12mm}}
'''
        modules=r'''\input{suite_preamble.tex}
\input{semantic_preamble.tex}
'''
        host=r'''\begin{tikzpicture}
\node[op] (host) {HOST SENTINEL 12};
\draw[->,blue] (0,-1)--(2,-1);
\draw[gray,line width=1pt] (-2,-1)--(-1,-1);
\end{tikzpicture}'''
        tex('host_control',common+r'\begin{document}'+host+r'\end{document}')
        tex('host_modules',common+modules+r'\begin{document}'+host+r'\end{document}')
        docs=[fitz.open(job/(name+'.pdf')) for name in ('host_control','host_modules')]
        pixels=[d[0].get_pixmap(dpi=300,alpha=False).samples for d in docs]
        host_spans=[[s for b in d[0].get_text('dict')['blocks'] for line in b.get('lines',[]) for s in line['spans']
                     if 'HOST SENTINEL' in s['text']] for d in docs]
        check('host TikZ survives both preambles pixel-for-pixel',pixels[0]==pixels[1],
              {'dpi':300,'font_before':host_spans[0],'font_after':host_spans[1],
               'raster_sha256':[hashlib.sha256(x).hexdigest() for x in pixels]})
        for name,d in zip(('host_control','host_modules'),docs):d[0].get_pixmap(dpi=144,alpha=False).save(job/(name+'.png'));d.close()

        def macro(label,cid,mid):
            return next(x['macro'] for x in cfgs[label]['metrics'] if x['parts']==['qualitative',cid,mid,'mae'])
        expected_tokens=[]
        cards=[]
        for label in ('A','B'):
            lines=[]
            for i,cid in enumerate(('a-1','a_1'),1):
                for j,mid in enumerate(('m-1','m_1'),1):
                    key=macro(label,cid,mid)
                    value=next(x['value'] for x in cfgs[label]['metrics'] if x['macro']==key)
                    marker=f'{label}{i}{j}'
                    lines.append(marker+': '+rf'\Grid{label}{{{key}}}'+r'\par'+'\n')
                    expected_tokens.append(marker+': '+value)
            cards.append(r'\begin{minipage}[t]{.43\textwidth}\centering\textbf{Set '+label+r'}\par '+''.join(lines)+r'\end{minipage}')
        bindings=r'''\SFWBindMetrics{\GridA}{数据 A/metrics.tex}
\SFWBindMetrics{\GridB}{数据 B/metrics.tex}
\SFWBindMetrics{\AblationSet}{ablation_metrics.tex}
'''
        write(job/'caption_a.tex',r'First input set. Matched-ROI MAE is \GridA{'+macro('A','a-1','m-1')+r'} for the first method.'+'\n')
        write(job/'caption_b.tex',r'Second input set. Matched-ROI MAE is \GridB{'+macro('B','a-1','m-1')+r'} for the first method.'+'\n')
        source_main=common+modules+bindings+r'''\CatchFileDef{\CaptionA}{caption_a.tex}{\endlinechar=32}
\CatchFileDef{\CaptionB}{caption_b.tex}{\endlinechar=32}
\begin{document}
\section*{Multi-figure engineering fixture}
'''+host+r'\par\medskip{}'+cards[0]+r'\hfill'+cards[1]+r'\par\medskip{}'+''.join(
            'Ablation '+str(i+1)+': '+r'\AblationSet{'+row['macro']+r'}\par'+'\n' for i,row in enumerate(abrows))+r'''
\begingroup\def\PaperPlotAssetPath{数据 A/figure}
\input{数据 A/figure/figure.pgf}\unskip\endgroup
\captionof{figure}{\CaptionA}
\clearpage
'''+host+r'''
\par\medskip
\begingroup\def\PaperPlotAssetPath{数据 B/figure}
\input{数据 B/figure/figure.pgf}\unskip\endgroup
\captionof{figure}{\CaptionB}
'''+r'ReturnA: \GridA{'+macro('A','a-1','m-1')+r'}; ReturnB: \GridB{'+macro('B','a-1','m-1')+r'}.\par'+host+r'''
\clearpage\listoffigures
\end{document}
'''
        tex('multi_figure',source_main,3)
        d=fitz.open(job/'multi_figure.pdf');alltext='\n'.join(p.get_text() for p in d)
        normalized=' '.join(alltext.split())
        expected_tokens+=['ReturnA: 0.0712; ReturnB: 0.0728.']
        expected_tokens+=['Ablation '+str(i+1)+': '+row['value'] for i,row in enumerate(abrows)]
        check('actual PDF keeps A/B and ablation values distinct',all(x in normalized for x in expected_tokens),
              {'tokens':expected_tokens,'pages':len(d),'pdf_sha256':digest(job/'multi_figure.pdf')})
        actual_host=[s for p in d for b in p.get_text('dict')['blocks'] for line in b.get('lines',[]) for s in line['spans'] if 'HOST SENTINEL' in s['text']]
        expected_host=host_spans[0][0]
        check('host glyphs survive before and after real PGF figures',len(actual_host)==3 and all(
                s['font']==expected_host['font'] and abs(s['size']-expected_host['size'])<.001 and s['color']==expected_host['color'] for s in actual_host),
              {'sentinels':[{k:s[k] for k in ('text','font','size','color')} for s in actual_host]})
        for n,p in enumerate(d,1):p.get_pixmap(dpi=144,alpha=False).save(job/f'multi_figure_page_{n}.png')
        d.close();write(job/'multi_figure_extracted.txt',alltext)

        # Local legacy aliases stay useful; bound names also reject deleted fields.
        write_metric_definitions(job/'numbers_a.tex',{'FocusQualityGain':'2.1','DeletedField':'12'})
        write_metric_definitions(job/'numbers_b.tex',{'FocusQualityGain':'7.3'})
        mechanics=common+modules+r'''\def\FocusQualityGain{99.9}
\SFWBindMetrics{\NumbersA}{numbers_a.tex}
\SFWBindMetrics{\NumbersB}{numbers_b.tex}
\begin{document}
BoundA: \NumbersA{FocusQualityGain}; BoundB: \NumbersB{FocusQualityGain}.\par
\begingroup\input{numbers_a.tex}LocalA: \FocusQualityGain;
\input{numbers_b.tex}LocalB: \FocusQualityGain.\par
\ifdefined\DeletedField\PackageError{probe}{Stale deleted local metric}{}\else DeletedLocal: removed.\fi
\endgroup\par
RestoredHost: \FocusQualityGain.\par
\SFWBindMetrics{\NumbersA}{numbers_b.tex}
ReboundA: \NumbersA{FocusQualityGain}.\par
\end{document}'''
        tex('numeric_scopes',mechanics)
        d=fitz.open(job/'numeric_scopes.pdf');txt=' '.join(d[0].get_text().split());d.close()
        tokens=['BoundA: 2.1; BoundB: 7.3.','LocalA: 2.1; LocalB: 7.3.','DeletedLocal: removed.','RestoredHost: 99.9.','ReboundA: 7.3.']
        check('fresh local aliases and frozen multi-set bindings',all(x in txt for x in tokens),{'PDF_text':txt})
        negative=mechanics.replace('ReboundA: \\NumbersA{FocusQualityGain}.','Deleted: \\NumbersA{DeletedField}.')
        tex('deleted_field_rejected',negative,1,'Unknown metric DeletedField')

        # Exercise each retained font-selection branch with actual PDF glyphs.
        profiles=[]
        font_probe=r'''\begingroup\begin{tikzpicture}[font=\FigLabelFont,>=Latex]
\node[text=SFWSCblue] at (0,0) {FIGURE LABEL};
\node at (0,-.6) {$x_t+\lambda\mathcal L$};
\node at (0,-1.2) {\texttt{token\_id}};
\end{tikzpicture}\endgroup'''
        supplied=job/'custom_manuscript_fonts.tex'
        write(supplied,r'''\usepackage{fix-cm}
\usepackage[T1]{fontenc}
\usepackage{lmodern,amsmath,amssymb}
\renewcommand{\familydefault}{\sfdefault}
''')
        for profile in semantic.PROFILES:
            fdir=job/('font '+profile);fdir.mkdir()
            write(fdir/'paper_fonts.tex',semantic.font_source(profile,supplied if profile=='manuscript' else None))
            shutil.copyfile(ROOT/'examples/figure_typography.tex',fdir/'figure_typography.tex')
            write(fdir/'preamble.tex',semantic.preamble())
            src=r'\documentclass{article}'+'\n'+r'\input{paper_fonts.tex}'+'\n'+semantic.family_declaration(profile)+r'\input{preamble.tex}\begin{document}'+font_probe+r'\end{document}'
            tex('font_'+profile,src,cwd=fdir)
            d=fitz.open(fdir/('font_'+profile+'.pdf'));p=d[0]
            spans=[s for b in p.get_text('dict')['blocks'] for line in b.get('lines',[]) for s in line['spans']]
            label=next(s for s in spans if 'FIGURE LABEL' in s['text'])
            fonts=[{'name':font[3],'kind':font[2],'embedded_bytes':len(d.extract_font(font[0])[3])} for font in p.get_fonts()]
            check(profile+' embedded text and math',all(f['kind']!='Type3' and f['embedded_bytes'] for f in fonts),{'label':label,'fonts':fonts})
            p.get_pixmap(dpi=144,alpha=False).save(fdir/'proof.png');d.close()
            profiles.append({'profile':profile,'label':label,'fonts':fonts})
        check('sans and manuscript font branches take effect',
              profiles[1]['label']['font']==expected_host['font'] and 'Sans' in profiles[4]['label']['font'],profiles)

        # Real semantic figure, supplied by the release build after visual redesign.
        if args.semantic_output:
            sem=job/'语义 diagram'
            shutil.copytree(args.semantic_output.resolve(),sem,ignore=shutil.ignore_patterns('*.log','*.aux','*.png','record.json'))
            assets=args.semantic_output.resolve()/'assets'
            if assets.exists():shutil.copytree(assets,sem/'assets',dirs_exist_ok=True)
            # The main manuscript selects its font stack; figure-only preamble remains reusable.
            live=common+r'\import{\detokenize{语义 diagram/}}{preamble.tex}'+r'\begin{document}'+host+r'\par'+r'\import{\detokenize{语义 diagram/}}{figure.tex}\unskip\par'+host+r'\end{document}'
            tex('semantic_live',live)
            d=fitz.open(job/'semantic_live.pdf')
            sent=[s for p in d for b in p.get_text('dict')['blocks'] for line in b.get('lines',[]) for s in line['spans'] if 'HOST SENTINEL' in s['text']]
            check('real semantic figure preserves host glyphs',len(sent)==2 and all(s['font']==expected_host['font'] and s['color']==255 and abs(s['size']-expected_host['size'])<.001 for s in sent),sent)
            for n,p in enumerate(d,1):p.get_pixmap(dpi=144,alpha=False).save(job/f'semantic_live_page_{n}.png')
            d.close();report['semantic_job']=str(args.semantic_output.resolve())

        # Public SVG route: collisions in asset or port IDs must remain distinct.
        arch=load_module('sfw_architecture',ROOT/'examples/architecture_compositor/build.py')
        svgdir=out/'svg identities';svgdir.mkdir()
        root=ET.Element('{'+arch.SVG+'}svg',{'width':'100','height':'50','viewBox':'0 0 100 50'})
        fixtures=[('a--b','c',5,'#216F78'),('a','b--c',55,'#C27C22')]
        for outer,inner,x,color in fixtures:
            asset=svgdir/(outer+'.svg')
            write(asset,'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 20 20"><rect id="'+inner+'" x="3" y="3" width="14" height="14" fill="'+color+'"/></svg>')
            arch.imported_asset(root,{'id':outer,'box':[x,5,40,40]},{'id':outer},asset)
        xml=ET.tostring(root,encoding='utf-8',xml_declaration=True);(svgdir/'distinct.svg').write_bytes(xml)
        identities=[n.get('id') for n in root.iter() if n.get('id')]
        check('SVG asset identities avoid delimiter collision',len(identities)==len(set(identities)),identities)
        old=copy.deepcopy(root)
        for group,(outer,inner,_,_) in zip(old,fixtures):
            for node in group.iter():
                if node.get('id','').startswith('sfw:'):node.set('id',outer+'--'+inner)
        before=ET.tostring(old,encoding='utf-8',xml_declaration=True);(svgdir/'old_collision.svg').write_bytes(before)
        a=fitz.open(stream=xml,filetype='svg');b=fitz.open(stream=before,filetype='svg')
        pa=a[0].get_pixmap(matrix=fitz.Matrix(3,3),alpha=True);pb=b[0].get_pixmap(matrix=fitz.Matrix(3,3),alpha=True)
        check('SVG identity repair preserves appearance',pa.samples==pb.samples,{'render_scale':3,'duplicate_old_id':'a--b--c'})
        pa.save(svgdir/'distinct.png');a.close();b.close()
        run('architecture_public_build',[sys.executable,ROOT/'examples/architecture_compositor/build.py','--output',out/'architecture'])
        run('architecture_public_verify',[sys.executable,ROOT/'examples/architecture_compositor/verify.py',
             '--output',out/'architecture','--report',out/'architecture_checks.json'])
        oldpng=ROOT/'examples/architecture_compositor/outputs/architecture.png'
        a=np.asarray(Image.open(out/'architecture/architecture.png'));b=np.asarray(Image.open(oldpng))
        check('formal SVG architecture pixels unchanged',a.shape==b.shape and np.array_equal(a,b),{'shape':list(a.shape)})
        renderer=load_module('sfw_real_method_renderer',ROOT/'examples/real_paper_reproductions/tools/method_renderer.py')
        rdir=out/'method renderer 中文 space';rdir.mkdir()
        for name,value in {'title.tex':'Renderer engineering fixture',
          'caption.tex':'The input is encoded and transferred through a retained state to an output.',
          'body.tex':'The diagram is inserted at its native size. Mathematical labels, caption, and body share the manuscript font configuration. This fixture verifies the renderer integration interface.'}.items():
            write(rdir/name,value+'\n')
        (rdir/'assets').mkdir();shutil.copyfile(ROOT/'examples/qualitative_grid/assets/reference/camera.png',rdir/'assets/输入 图像.png')
        canvas=renderer.Canvas(width=174,height=45,style='handdrawn',case_id='ENGINEERING_ONLY')
        canvas.image('input','assets/输入 图像.png',15,22,22,22)
        canvas.node('encoder',57,22,35,16,r'Encoder $f_\theta$',kind='model',color='teal',fill='tealsoft')
        canvas.node('state',100,22,32,16,r'State $z_t$',kind='memory',color='amber',fill='ambersoft')
        canvas.node('output',149,22,32,16,r'Output $h_t$',kind='document')
        canvas.edge('input','encoder');canvas.edge('encoder','state');canvas.edge('state','output')
        rr=renderer.build_case(rdir,canvas,engine=executable,tex_env=args.tex_env)
        check('real-paper renderer native placement and Unicode asset',rr['native_placement']['status']=='PASS',rr['native_placement'])
        report['status']='PASS'
    except Exception as exc:
        report['status']='FAIL';report['failure']=str(exc)
    report['public_source_sha256']={p.relative_to(ROOT).as_posix():digest(p) for p in [
        ROOT/'tools/check_tex_isolation.py',ROOT/'examples/tex_metric_registry.py',ROOT/'examples/figure_metrics.tex',
        ROOT/'examples/paper_plot_support.py',ROOT/'examples/qualitative_grid/build_paper.py',
        ROOT/'examples/contribution_focus/build_paper.py',ROOT/'examples/semantic_comics/build.py',
        ROOT/'examples/semantic_comics/compose.py',ROOT/'examples/pdf_text_placement.py',
        ROOT/'examples/real_paper_reproductions/tools/method_renderer.py',
        ROOT/'examples/fig1_paper_suite/tex/figure_preamble.tex',ROOT/'examples/fig1_paper_suite/tools/build.py',
        ROOT/'examples/architecture_compositor/build.py',ROOT/'examples/architecture_compositor/verify.py']}
    write(out/'ENGINEERING_SIGNOFF.json',json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({'status':report['status'],'report':str(out/'ENGINEERING_SIGNOFF.json'),
                      'failure':report.get('failure')},ensure_ascii=False),flush=True)
    return 0 if report['status']=='PASS' else 1


if __name__=='__main__':raise SystemExit(main())
