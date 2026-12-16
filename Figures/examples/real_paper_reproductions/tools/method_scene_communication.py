"""Complete Fan et al. Figure 1 as an editable object/action illustration.

Experimental drawings/stimuli are exact source crops. Explanatory actors are
new vector paths; pose, gaze and thought ownership encode the task itself.
"""
from pathlib import Path
from PIL import Image
from method_scene_semantic import SemanticCanvas, coord


def actor(c,key,x,y,scale,color='blue',facing=1,pose='think',role='viewer'):
    c.raw(r'\begin{scope}[shift={'+coord((x,y))+f'}},scale={scale},xscale={facing}]')
    # Main contours use a small number of intentional paths. No random jitter.
    c.draw('M4.2,7.2 L4.1,9.1 L7.8,9.2 L7.6,6.8','ink','paper',.55)
    c.draw('M3.7,2.3 C4.4,.4 7.4,.3 8.3,2.1 Q8.8,3.2 8.4,4.3 L9.1,4.8 L8.2,5.1 Q8,7.3 6,7.4 C3.6,7.5 2.8,4.5 3.7,2.3 Z',color,'paper',.7)
    c.draw('M3.6,2.6 Q5.7,3.1 7.7,1.9',color,lw=.55)
    c.dot(7.55,3.65,.19,color)
    c.draw('M7.3,5.7 l.7,-.1',color,lw=.45)
    c.draw('M3.4,8.7 Q5.6,8.1 8.1,8.9 L9.1,18.3 Q6,19.3 2.9,18.6 L3.4,8.7 Z',color,color+'light',.75)
    c.draw('M3.2,18.9 L5.9,19 L5.3,28.1 L2.5,29 L2.1,28.1 L3.4,26.9 Z',color,color+'light',.7)
    c.draw('M6.2,19.1 L8.9,18.7 L9.6,27.4 L11.7,28.7 L11.5,29.3 L8.2,28.8 L7.2,24 Z',color,color+'light',.7)
    c.draw('M3.8,9.8 L1.3,15.5 L4.1,18.5',color,lw=1.5)
    c.draw('M3.8,9.8 L1.3,15.5 L4.1,18.5',color+'light',lw=.6)
    if pose=='draw':
        c.draw('M8.1,10 L11.4,13.8 L15.5,8.7',color,lw=1.6)
        c.draw('M8.1,10 L11.4,13.8 L15.5,8.7',color+'light',lw=.65)
        c.dot(15.5,8.7,.65,color,'paper')
        c.draw('M13.7,8 L19.6,10','ink',lw=.9)
    elif pose=='point':
        c.draw('M8.2,10 L12.1,12.7 L17,10.4',color,lw=1.6)
        c.draw('M8.2,10 L12.1,12.7 L17,10.4',color+'light',lw=.65)
        c.dot(17,10.4,.55,color,'paper')
        c.draw('M17,10.4 l1.25,-.4',color,lw=.6)
    else:
        c.draw('M8.1,10 L10.7,14.1 L8.4,6.7',color,lw=1.6)
        c.draw('M8.1,10 L10.7,14.1 L8.4,6.7',color+'light',lw=.65)
        c.dot(8.4,6.7,.55,color,'paper')
    c.raw(r'\end{scope}')
    left=min(x,x+18.25*scale*facing);width=18.25*scale
    c.register(key,'human_actor',(left,y,width,30*scale),
               {'gaze':(x+8.4*scale*facing,y+3.7*scale),
                'hand':(x+(17 if pose=='point' else 15.5 if pose=='draw' else 8.4)*scale*facing,y+(10.4 if pose=='point' else 8.7 if pose=='draw' else 6.7)*scale)},
               role,key)
    c.nodes[key]['pose']=pose
    c.nodes[key]['facing']=facing


def asset(c,directory,name,x,y,w,h=None,identity=None):
    p=Path(directory)/'assets'/(name+'.png')
    with Image.open(p) as im: iw,ih=im.size
    if h is None:h=w*ih/iw
    scale=min(w/iw,h/ih); dw,dh=iw*scale,ih*scale
    xx,yy=x+(w-dw)/2,y+(h-dh)/2
    path='assets/'+name+'.png'
    c.raw(r'\node[inner sep=0pt,anchor=north west] at '+coord((xx,yy))+' {'+rf'\includegraphics[width={dw:.6f}mm,height={dh:.6f}mm]{{{path}}}'+'};')
    c.assets.append({'path':path,'position_mm':[xx,yy],'size_mm':[dw,dh],
                     'identity':identity or name,'transform':'uniform scale only; exact source crop bytes unchanged'})


def scene(directory):
    c=SemanticCanvas('M26',77)
    c.label(2,4,'a  Communication',8.7,bold=True,anchor='west')
    c.label(59,4,'b  Context',8.7,bold=True,anchor='west')
    c.label(103,4,'c  Recognition',8.7,bold=True,anchor='west')
    # The inferred viewer is inside the sketcher's thought bubble.
    c.draw('M3,14 C1,9 10,8.5 13,10 Q19,7 25,10 Q32,7.4 37,10.4 C45,7.7 53,13 50.7,18 Q54,23 49,26 Q50,32 40,31 Q33,34.5 27,31.4 Q21,34.6 14,32.4 Q9.2,33.15 6,31.95 C1.4,32.3 0.6,27.7 1.7,23.9 Q0.4,21.5 3,14 Z','edge','bluelight',.65)
    c.dot(10.7,34.1,.8,'edge','bluelight')
    actor(c,'inferred_viewer',45,13,.46,'blue',-1,'think','The sketcher models the viewer interpreting the sketch')
    c.card('inferred_sketch',25,16,8.7,10.8,'paper','blue','The communicated sketch as seen by the modeled viewer','same sparse bird sketch')
    asset(c,directory,'sparse_sketch',25.7,16.8,7.3,9.2)
    placements=[('dog',5,13.8),('car',14,12.4),('target_bird',14.2,25),('chair',4.5,24)]
    for name,x,y in placements:
        # These are four unchanged experimental stimulus crops. Uniform
        # picture frames make their source backgrounds intentional within
        # the imagined choice set, without masking or altering any pixels.
        c.draw(f'M{x-.5},{y-.5} L{x+7.5},{y-.5} L{x+7.5},{y+6.5} L{x-.5},{y+6.5} Z',
               'edge','white',.4)
        c.register('considered_'+name,'candidate_stimulus',(x-.5,y-.5,8,7),{},
                   'One of the four original candidate objects considered by the inferred viewer',name)
        asset(c,directory,name,x,y,7,6)
    # Routes to the outer candidates stay within the open centre gutter.
    for path in ('M25,18.7 L21.5,15.4',
                 'M25,20.7 L21.5,20.45 L13.35,20.45 L12.5,19.45',
                 'M25,22.25 L21.5,22.6 L13.0,22.6 L12,24.3',
                 'M25,24.3 L21.7,28'):
        c.draw(path,'muted',lw=.48,dash=True)
    c.transitions.append({'source_object':'sketcher','target_object':'inferred_viewer','scientific_action':'Infer which sketch lets the partner identify the target in the shared candidate set'})
    # Paired communication: the same sketch appears at both screens.
    actor(c,'sketcher',1,33,1.0,'red',1,'draw','Draws a marked target for the partner')
    actor(c,'viewer',55.2,33,1.0,'blue',-1,'think','Infers the target from the sketch and alternatives')
    for key,x,color in [('drawing_canvas',20.5,'red'),('received_canvas',33.1,'blue')]:
        c.card(key,x,40,10.2,12.8,'paper',color,'Shared drawing canvas','same sparse bird sketch')
        asset(c,directory,'sparse_sketch',x+.8,41,8.6,10.8)
    c.arrow('drawing_canvas','right','received_canvas','left',color='muted')
    # The stylus meets the visible screen edge as part of the actor's pose.
    names=['dog','car','target_bird','chair']
    for i,name in enumerate(names):
        x=1.5+i*6.35;asset(c,directory,name,x,64,5.7,6.5)
        if name=='target_bird':c.draw(f'M{x-.3},63.8 Q{x+3},63.3 {x+6},63.8 L{x+6},70.8 Q{x+3},71.3 {x-.3},70.8 Z','orange',lw=.75)
    for i,name in enumerate(['target_bird','chair','dog','car']):
        asset(c,directory,name,29.3+i*6,64,5.4,6.5)
    c.label(11,74,'Sketcher',8.0,'red')
    c.label(43,74,'Viewer',8.0,'blue')
    c.register('sketcher_context','four_object_set',(1.2,63.3,25.4,8),{},'Same four object identities; target marked only for the sketcher')
    c.register('viewer_context','four_object_set',(29.3,64,23.4,6.5),{},'Same objects in an independently permuted order; target is not revealed')
    c.transition('four shared objects','sketcher_context','viewer_context','Preserve identities while independently changing screen order')
    # Original experimental sketches/stimuli are immutable evidence pixels.
    c.label(76,10,'Close',8.0)
    asset(c,directory,'close_context',59,13,33)
    c.label(76,44.5,'Far',8.0)
    asset(c,directory,'far_context',59,47,33)
    c.register('close_context','source_observation',(59,13,33,28.8),{},'Target bird among three other birds; retain its diagnostic drawing detail','same target bird')
    c.register('far_context','source_observation',(59,47,33,28.8),{},'Same target bird among dog, car, and chair; preserve the actual sparse drawing','same target bird')
    c.transition('same target bird','close_context','far_context','Change the distractor context, retaining target identity')
    # Independent recognition uses all 32 real objects and a NEW participant.
    asset(c,directory,'recognition_board',103,15.5,56.8)
    actor(c,'naive_viewer',174,35,.85,'muted',-1,'point','A new participant selects among all 32 objects')
    c.label(137,11,'32 objects',8.0)
    c.label(163,74.4,'Naive viewer',8.0,'muted')
    c.register('recognition_array','source_observation',(103,15.5,56.8,56.8),{},'Independent recognition task, all 32 objects; original sketch and stimulus pixels')
    c.groups.extend([{'panel_id':'a','role':'paired communication','box_mm':[1,8,53,68]},
                     {'panel_id':'b','role':'two context conditions','box_mm':[59,8,34,69]},
                     {'panel_id':'c','role':'independent recognition experiment','box_mm':[103,8,71,69]}])
    return c
