"""A deliberately composed, continuous three-band career map for gallery prints.

The bands are editorially placed, not a force-directed network. The same fixed
stations and co-credits feed the map. Routes follow successive credited films,
with continuous nested turns linking the deliberately selected bands.
"""
import json
import csv
from pathlib import Path
import textwrap
import numpy as np


def compose(data):
    stations=data['stations']; actors=data['actors']
    names=[a['name'] for a in actors]
    assert len(stations)==54
    # Chosen editorial breakpoints: Moonraker closes the classic era; Casino
    # Royale closes the transition into the Craig era. Keep each cluster intact.
    bounds=[0,18,37,54]
    assert stations[17]['film_title']=='Moonraker'
    assert stations[36]['film_title']=='Casino Royale'
    W,H=5000,3320
    xs=(520,4480);centres=(780,1690,2600);gap=34
    hits={n:[i for i,s in enumerate(stations) if n in s['actors']] for n in names}
    p=[]; bands=[]
    for b,(lo,hi) in enumerate(zip(bounds,bounds[1:])):
        sign=1 if b%2==0 else -1
        xseq=np.linspace(xs[0] if sign==1 else xs[1],xs[1] if sign==1 else xs[0],hi-lo)
        for i,x in zip(range(lo,hi),xseq):
            active=sorted((n for n in names if hits[n][0]<=i<=hits[n][-1]),key=lambda n:stations[i]['positions'][n])
            lane={n:centres[b]+sign*(j-(len(active)-1)/2)*gap for j,n in enumerate(active)}
            member_ys=sorted(lane[n] for n in stations[i]['actors'])
            assert len(member_ys)==len(stations[i]['actors']) and all(abs(y1-y0-gap)<.001 for y0,y1 in zip(member_ys,member_ys[1:]))
            p.append(dict(x=float(x),lanes=lane,band=b,members=member_ys));bands.append(b)
    # At each fold, continuing lanes have identical order when viewed in
    # direction of travel. Make nested outer/inner shared corridor turns.
    folds={}
    for i in (17,36):
        a,b=p[i],p[i+1];direction=1 if a['band']%2==0 else -1
        common=set(a['lanes'])&set(b['lanes'])
        ordered=sorted(common,key=a['lanes'].get)
        assert ordered==sorted(common,key=b['lanes'].get,reverse=True)
        for k,n in enumerate(ordered):
            x0=a['x'];x1=b['x'];y0=a['lanes'][n];y1=b['lanes'][n]
            edge=(W-145-k*31) if direction==1 else (145+k*31)
            c=48
            assert direction*(edge-x0)>c+12
            folds[i,n]=[(x0,y0),(edge-direction*c,y0),(edge,y0+c),(edge,y1-c),(edge-direction*c,y1),(x1,y1)]
    paths={}
    for n in names:
        start,end=hits[n][0],hits[n][-1]
        i=start;first=p[i];sign=1 if first['band']%2==0 else -1
        points=[(first['x']-14*sign,first['lanes'][n]),(first['x'],first['lanes'][n])]
        while i<end:
            a,b=p[i],p[i+1]
            if a['band']!=b['band']:
                points.extend(folds[i,n][1:])
            else:
                x0,x1=a['x'],b['x'];y0,y1=a['lanes'][n],b['lanes'][n]
                dy=abs(y1-y0);sgn=1 if x1>x0 else -1;mid=(x0+x1)/2
                assert abs(x1-x0)>=dy+28,(n,i,dy)
                points.extend([(mid-sgn*dy/2,y0),(mid+sgn*dy/2,y1),(x1,y1)])
            i+=1
        sign=1 if p[end]['band']%2==0 else -1
        points.append((p[end]['x']+14*sign,p[end]['lanes'][n]))
        # Actual path vertices are exactly horizontal, vertical or 45°.
        for (x0,y0),(x1,y1) in zip(points,points[1:]):
            assert abs(x1-x0)<.001 or abs(y1-y0)<.001 or abs(abs(x1-x0)-abs(y1-y0))<.001
        paths[n]=points
    return p,paths,centres,W,H


def render_career_gallery_compose(repo_root,config,rows):
    import matplotlib.pyplot as plt
    import matplotlib.patheffects as pe
    from matplotlib.patches import FancyBboxPatch
    from PIL import Image, ImageChops
    root=Path(repo_root);data=json.loads((root/config['layout_file']).read_text(encoding='utf8'))
    assert {r['film_id'] for r in rows}=={s['film_id'] for s in data['stations']}
    with (root/config['bond_station_file']).open(newline='',encoding='utf8') as f:
        bond_rows=list(csv.DictReader(f))
    bond_ids={r['film_id'] for r in bond_rows}
    station_index={r['film_id']:r for r in data['stations']}
    assert len(bond_ids)==len(bond_rows)==25 and bond_ids<=set(station_index)
    assert all(r['film_title']==station_index[r['film_id']]['film_title'] and int(r['release_year'])==station_index[r['film_id']]['release_year'] and r['source_url']=='https://www.007.com/the-films/' for r in bond_rows)
    # The official 007 screen actors are in first-film order. Supporting
    # cast are ordered by their first mapped official Bond credit, not birth
    # year or arbitrary route order. Ties sort by surname then first name.
    lead_names=list(config['bond_actor_order'])
    assert len(lead_names)==len(set(lead_names))==6
    actor_index={a['name']:a for a in data['actors']}
    first_bond_year={n:min(s['release_year'] for s in data['stations'] if s['film_id'] in bond_ids and n in s['actors']) for n in actor_index}
    assert set(lead_names)<=set(actor_index)
    assert [first_bond_year[n] for n in lead_names]==sorted(first_bond_year[n] for n in lead_names)
    supports=sorted(set(actor_index)-set(lead_names),key=lambda n:(first_bond_year[n],n.split()[-1].casefold(),n.casefold()))
    legend=[actor_index[n] for n in lead_names+supports]
    assert len(legend)==len(actor_index)==18
    p,paths,centres,W,H=compose(data)
    bg='#F3F4F6'; ink='#171B20';muted='#53606B'
    # Gallery-only colour override: keep the base interactive data palette
    # uniquely coloured. Black unifies the six leads, not their identities.
    gallery_palette=config['gallery_route_palette']
    actor_codes={a['name']:a['code'] for a in data['actors']}
    assert set(gallery_palette)==set(actor_codes.values())
    route_colour={n:gallery_palette[c] for n,c in actor_codes.items()}
    assert {route_colour[n] for n in lead_names}=={'#111111'}
    assert len({route_colour[n] for n in supports})==12 and all(route_colour[n]!='#111111' for n in supports)
    def luminance(h):
        a=np.array([int(h[i:i+2],16)/255 for i in (1,3,5)])
        return np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4)@np.array([.2126,.7152,.0722])
    route_contrast={n:(luminance(bg)+.05)/(luminance(c)+.05) for n,c in route_colour.items()}
    assert min(route_contrast.values())>=float(config.get("gallery_min_route_contrast",3.35))
    print('Gallery palette QA: six black leads, twelve distinct supporting colours; min contrast',round(min(route_contrast.values()),2))
    # Extend the canvas, rather than squeezing the network or changing its
    # label/font geometry. Matching pale paper yields an uninterrupted margin.
    # A-series landscape proportions allow framing/printing without cropping.
    side=float(config.get('gallery_outer_margin',0))
    paper_ratio=float(config.get('gallery_paper_aspect',W/H))
    bottom_extra=float(config.get('gallery_bottom_extra',0))
    outer_w=W+2*side
    outer_h=outer_w/paper_ratio
    top=(outer_h-H-bottom_extra)/2
    bottom=top+bottom_extra
    assert side>=0 and top>=0 and bottom>=0
    fig=plt.figure(figsize=(22*outer_w/W,22*outer_h/W),facecolor=bg)
    ax=fig.add_axes([side/outer_w,bottom/outer_h,W/outer_w,H/outer_h])
    ax.set(xlim=(0,W),ylim=(H,0),aspect='equal');ax.axis('off')
    def label(x,y,s,**kw):
        return ax.text(x,y,s,color=kw.pop('color',ink),**kw)
    label(150,100,'THE BOND UNDERGROUND',fontsize=42,weight='bold',va='top')
    label(150,272,'18 Bond cast members  ·  54 shared films  ·  147 co-credits',fontsize=15,va='top')
    label(W-150,116,'1948–2021',fontsize=28,weight='bold',ha='right',va='top')
    label(W-150,252,'CAREER CONNECTIONS  /  GALLERY EDITION',fontsize=11,ha='right',color=muted,va='top')
    label(150,361,'Black routes and bold initials = actors who played 007. Coloured routes = supporting cast. Change lines at white interchanges. Bold titles = official Bond films.',
          color=muted,fontsize=11.1,va='top')
    codes={a['name']:a['code'] for a in data['actors']}
    # For every film, choose a horizontal label above/below alternating.
    # Use nearby rails' envelope, rather than remote fixed leader-line bands.
    label_texts=[]
    # Hand-set breaks on long titles; keep phrases and numbered parts together.
    breaks={
        "The Pirates of Blood River":"The Pirates of\nBlood River",
        "Bons Baisers de Hong Kong":"Bons Baisers de\nHong Kong",
        "The Lord of the Rings: The Fellowship of the Ring":"The Lord of the Rings:\nThe Fellowship\nof the Ring",
        "Harry Potter and the Deathly Hallows – Part 1":"Harry Potter and the\nDeathly Hallows\n– Part 1",
        "Harry Potter and the Deathly Hallows – Part 2":"Harry Potter and the\nDeathly Hallows\n– Part 2",
        "Percy Jackson & the Olympians: The Lightning Thief":"Percy Jackson & the\nOlympians:\nThe Lightning Thief",
        "Miss Peregrine's Home for Peculiar Children":"Miss Peregrine's Home\nfor Peculiar Children",
    }
    for i,s in enumerate(data['stations']):
        q=p[i];x=q['x'];lo,hi=q['members'][0],q['members'][-1]
        upper=(i%2==0)
        # Nearest neighbour envelope covers the text's half-width. Exclude
        # turns outside the band to leave the edge captions undisturbed.
        near=[p[j] for j in (i-1,i,i+1) if 0<=j<len(p) and p[j]['band']==q['band']]
        outer_min=min(min(z['lanes'].values()) for z in near);outer_max=max(max(z['lanes'].values()) for z in near)
        anchor=outer_min-40 if upper else outer_max+40
        ax.plot([x,x],[lo-21 if upper else hi+21,anchor+6 if upper else anchor-6],color='#B4BDC5',lw=.65,zorder=0)
        # Longer titles use two or three short horizontal lines.
        title=breaks.get(s['film_title'],'\n'.join(textwrap.wrap(s['film_title'],width=22,break_long_words=False,break_on_hyphens=False)))
        label_texts.append(label(x,anchor,title+'\n'+str(s['release_year']),
                                 fontsize=10.7 if s['film_id'] in bond_ids else 10.0,
                                 weight='bold' if s['film_id'] in bond_ids else 'normal',
                                 color=ink if s['film_id'] in bond_ids else muted,ha='center',
                                 va='bottom' if upper else 'top',linespacing=1.06))
    # Draw continuous coloured rails over the light label connectors.
    for a in data['actors']:
        pts=paths[a['name']]
        line,=ax.plot([q[0] for q in pts],[q[1] for q in pts],color=route_colour[a['name']],
                     lw=3.6,solid_capstyle='round',solid_joinstyle='round',zorder=2)
        line.set_path_effects([pe.Stroke(linewidth=5.0,foreground=bg),pe.Normal()])
    code_texts=[]
    for i,s in enumerate(data['stations']):
        q=p[i];x=q['x'];lo,hi=q['members'][0],q['members'][-1]
        ax.add_patch(FancyBboxPatch((x-32,lo-21),64,hi-lo+42,
                                  boxstyle='round,pad=0,rounding_size=17',
                                  facecolor='white',edgecolor=ink,lw=1.15,zorder=5))
        for n in s['actors']:
            code_texts.append((label(x,q['lanes'][n],codes[n],fontsize=7.4 if n in lead_names else 6.7,
                  weight='bold' if n in lead_names else 'normal',color=ink if n in lead_names else muted,
                  va='center',ha='center',zorder=6),x,lo,hi))

    # Direction annotations fit between the three deliberate route bands, not
    # over the actor lines or film names. Dates in the labels carry chronology.
    ax.plot([150,W-150],[3050,3050],color='#D3D8DD',lw=.8)
    # Group the chronological Bond leads as the first row and supporting
    # cast as the next two rows. Station code positions continue to follow
    # their actual rail positions; only the key changes order.
    key_texts=[]
    key_texts.append(label(150,3104,'BOND ACTORS',fontsize=10.1,weight='bold',va='center'))
    key_texts.append(label(150,3192,'SUPPORTING\nCAST',fontsize=10.1,color=muted,va='center',linespacing=1.03))
    for i,a in enumerate(legend):
        c,r=i%6,i//6;x=490+c*(W-640)/6;y=3104+r*60
        ax.plot([x,x+62],[y,y],color=route_colour[a['name']],lw=4.15,solid_capstyle='round')
        key_texts.append(label(x+78,y,f"{a['code']}  {a['name']}",fontsize=10.75,
                               weight='bold' if r==0 else 'normal',color=ink if r==0 else muted,va='center'))
    label(150,H-33,'Adam Green  /  coffeetableviz',fontsize=10.2,va='center',weight='medium')
    label(W-150,H-33,'Wikidata + cast listings; official films: 007.com  ·  selected cohort; film order, not elapsed time',fontsize=9.1,color=muted,ha='right',va='center')

    fig.canvas.draw();renderer=fig.canvas.get_renderer();inv=ax.transData.inverted()
    # Check camera-ready text extents, including every two-letter code, at the
    # actual output backend. At least 5 schematic units of side padding and 4
    # vertically; use an interior rectangle to keep text off rounded corners.
    assert len(code_texts)==data['counts']['credits']==147
    for t,x,lo,hi in code_texts:
        bb=t.get_window_extent(renderer);x0,y1=inv.transform((bb.x0,bb.y0));x1,y0=inv.transform((bb.x1,bb.y1))
        assert x0>=x-27 and x1<=x+27 and y0>=lo-17 and y1<=hi+17,(t.get_text(),x0,x1,y0,y1)
    assert sum(t.get_fontweight()=='bold' for t,*_ in code_texts)==sum(n in lead_names for s in data['stations'] for n in s['actors'])
    key_boxes=[]
    for t in key_texts:
        bb=t.get_window_extent(renderer);x0,y1=inv.transform((bb.x0,bb.y0));x1,y0=inv.transform((bb.x1,bb.y1))
        assert x0>=135 and x1<W-135 and y0>3055 and y1<3260,(t.get_text(),x0,x1,y0,y1)
        assert not any(bb.overlaps(x) for x in key_boxes),('legend overlap',t.get_text())
        key_boxes.append(bb)
    boxes=[]
    for t in label_texts:
        bb=t.get_window_extent(renderer);x0,y1=inv.transform((bb.x0,bb.y0));x1,y0=inv.transform((bb.x1,bb.y1))
        assert x0>75 and x1<W-75 and y0>410 and y1<3040,(t.get_text(),x0,x1,y0,y1)
        assert not any(bb.overlaps(x) for x in boxes),(t.get_text(),'label collision')
        boxes.append(bb)
    output=root/config['output_file'];output.parent.mkdir(parents=True,exist_ok=True)
    fig.savefig(output,dpi=config.get('dpi',240),facecolor=bg)
    with plt.rc_context({'pdf.fonttype':42}):
        fig.savefig(output.with_suffix('.pdf'),facecolor=bg,metadata={'Title':'The Bond Underground | Composed gallery edition','Author':'Adam Green / coffeetableviz'})
    plt.close(fig)
    with Image.open(output) as im:
        rgb=im.convert('RGB')
        assert abs(im.width/im.height-paper_ratio)<.001
        if side:
            # The actual output must have clean, uninterrupted margins in the
            # same background colour (no marks, labels, crop or edge clipping).
            px_l=int(side/outer_w*rgb.width)-2
            px_t=int(top/outer_h*rgb.height)-2
            px_b=int(bottom/outer_h*rgb.height)-2
            strips=[(0,0,px_l,rgb.height),(rgb.width-px_l,0,rgb.width,rgb.height),
                    (0,0,rgb.width,px_t),(0,rgb.height-px_b,rgb.width,rgb.height)]
            for box in strips:
                patch=rgb.crop(box)
                assert ImageChops.difference(patch,Image.new('RGB',patch.size,bg)).getbbox() is None,('margin not blank',box)
            print('Gallery margin QA:',{'canvas_px':rgb.size,'blank_side_px':px_l,'blank_top_px':px_t,'blank_bottom_px':px_b})
        for w in (1600,390,320):
            im.convert('RGB').resize((w,round(im.height*w/im.width)),Image.Resampling.LANCZOS).save(output.with_name(f'qa_{w}_{output.name}'))
    print('Key order:',[(a['name'],first_bond_year[a['name']]) for a in legend])
    print('Composed print QA',len(p),'stations',len(paths),'actor paths, two continuous folds,',len(bond_ids),'official Bond labels,',len(code_texts),'padded actor codes')
    return output
