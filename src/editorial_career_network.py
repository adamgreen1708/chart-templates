"""Two-dimensional metro schematic. Layout is derived solely from shared credits.

Single station per verified film; each colour is a single actor. Each route
connects that actor's successive shared films in chronological order. The
octilinear routing grid is independent of release time or geography.
"""
from collections import defaultdict
from heapq import heappop, heappush
import json
import math
from pathlib import Path
import textwrap
import numpy as np

DIR=((1,0),(1,1),(0,1),(-1,1),(-1,0),(-1,-1),(0,-1),(1,-1))
UNIT=28
COLS,ROWS=12,8
CELLX,CELLY=14,11
GX,GY=COLS*CELLX+8,ROWS*CELLY+8

def layout(data):
    stations=data['stations']; actors=data['actors']; n=len(stations)
    edges=defaultdict(list)
    for a in actors:
        hits=[i for i,s in enumerate(stations) if a['name'] in s['actors']]
        for u,v in zip(hits,hits[1:]): edges[u,v].append(a['name'])
    assert sum(map(len,edges.values()))==sum(len(s['actors']) for s in stations)-len(actors)
    # Weighted spring layout, with a weak bias for early/late neighbourhoods.
    rng=np.random.default_rng(4707)
    p=rng.normal(0,.65,(n,2))
    p[:,0]+=np.linspace(-1.35,1.35,n)
    weights=np.zeros((n,n))
    for (i,j),a in edges.items():weights[i,j]=weights[j,i]=1+.20*(len(a)-1)
    k=.48
    for it in range(650):
        diff=p[:,None,:]-p[None,:,:]
        d=np.maximum(np.linalg.norm(diff,axis=2),.04)
        np.fill_diagonal(d,1)
        f=(k*k/d**2-weights*d/k)
        np.fill_diagonal(f,0)
        delta=(diff*f[:,:,None]).sum(axis=1)
        delta[:,0]+=.07*(np.linspace(-1.8,1.8,n)-p[:,0])
        delta-=.035*p
        step=.10*(1-it/650)+.006
        p+=delta/np.maximum(np.linalg.norm(delta,axis=1)[:,None],1)*step
    # Map to distinct cells using deterministic greedy + local swap refinement.
    mn=p.min(axis=0); mx=p.max(axis=0)
    target=(p-mn)/(mx-mn)*[COLS-1,ROWS-1]
    cells=[(x,y) for y in range(ROWS) for x in range(COLS)]
    remaining=set(cells); assigned=[None]*n
    # Place high-degree stations first; give all labels similar room.
    for i in sorted(range(n),key=lambda i:(-weights[i].sum(),i)):
        c=min(remaining,key=lambda c:((c[0]-target[i,0])**2+(c[1]-target[i,1])**2,c))
        assigned[i]=c;remaining.remove(c)
    def loss(i,c):
        c=np.asarray(c)
        v=.65*np.sum((c-target[i])**2)
        for j in np.nonzero(weights[i])[0]:
            if j!=i: v+=weights[i,j]*np.linalg.norm((c-np.asarray(assigned[j]))*[1,.85])*.34
        return v
    for _ in range(8):
        for i in range(n):
            cur=assigned[i];base=loss(i,cur)
            best=min(remaining,key=lambda c:(loss(i,c),c))
            if loss(i,best)+.02<base:
                assigned[i]=best;remaining.remove(best);remaining.add(cur)
    pos=[(7+x*CELLX,8+y*CELLY) for x,y in assigned]
    # Reserve a small station and horizontal title region immediately above it.
    block={}
    for i,(x,y) in enumerate(pos):
        # A label may use up to three 18-char lines + year, within a cell.
        for yy in range(y-6,y+1):
            for xx in range(x-6,x+7):
                if yy==y: continue
                block[xx,yy]=i
        # Block all other lines from using the station itself or capsule.
        for xx in range(x-3,x+4):
            block[xx,y]=i
            block[xx,y+1]=i
    # Shared consecutive film pairs are routed as one bundle, then offset.
    # Avoid reused segments, other station footprints, and excessive bends.
    uses=defaultdict(int);point_use=defaultdict(int);paths={}
    def key(a,b):return tuple(sorted((a,b)))
    def route(u,v):
        st,fin=pos[u],pos[v]
        def heuristic(q):
            a,b=abs(q[0]-fin[0]),abs(q[1]-fin[1])
            return max(a,b)+.41421356*min(a,b)
        heap=[(heuristic(st),0,st,8)];dist={(st,8):0};prev={}
        while heap:
            _,cost,q,last=heappop(heap);state=(q,last)
            if cost>dist[state]+1e-8:continue
            if q==fin:
                path=[q]
                while state in prev:
                    state=prev[state];path.append(state[0])
                return path[::-1]
            for d,(dx,dy) in enumerate(DIR):
                if last!=8 and (d-last)%8 in (3,4,5):continue
                z=(q[0]+dx,q[1]+dy)
                if not(2<=z[0]<GX-2 and 2<=z[1]<GY-2):continue
                owner=block.get(z)
                if owner is not None and owner not in (u,v):continue
                # Never travel through even our own label block.
                if owner is not None and z[1]<pos[owner][1]:continue
                if dx and dy and any((o:=block.get(k)) is not None and (o not in (u,v) or k[1]<pos[o][1]) for k in ((q[0]+dx,q[1]),(q[0],q[1]+dy))):continue
                if z==st:continue
                near= min(max(abs(z[0]-p[0]),abs(z[1]-p[1])) for p in (st,fin))<=2
                e=key(q,z)
                if uses[e] and q!=st and z!=fin:continue
                # Strong disincentive for coinciding routes; crossing is acceptable.
                w=(1.41421356 if dx and dy else 1)+(.6 if last!=8 and d!=last else 0)
                w+=(8.0 if near else 100.0)*uses[e]
                w+=(.22 if near else 1.6)*point_use[z]
                ns=(z,d);nc=cost+w
                if nc+1e-8<dist.get(ns,float('inf')):
                    dist[ns]=nc;prev[ns]=state;heappush(heap,(nc+heuristic(z),nc,z,d))
        raise ValueError(f'No routed edge for {stations[u]["film_title"]} → {stations[v]["film_title"]}')
    for u,v in sorted(edges,key=lambda e:(-len(edges[e]),np.linalg.norm(np.asarray(pos[e[0]])-pos[e[1]]),e)):
        pts=route(u,v)
        assert pts[0]==pos[u] and pts[-1]==pos[v]
        for a,b in zip(pts,pts[1:]):
            uses[key(a,b)]+=1;point_use[b]+=1
        # Compress only collinear runs, leaving the octilinear vertices.
        compact=[pts[0]]
        for i in range(1,len(pts)-1):
            a,b,c=pts[i-1:i+2]
            if (b[0]-a[0],b[1]-a[1])!=(c[0]-b[0],c[1]-b[1]):compact.append(b)
        compact.append(pts[-1])
        paths[u,v]=compact
    shared={i for i,q in enumerate(pos) if any(v>1 and q in e for e,v in uses.items())}
    assert all(v<=1 or any(q in e for q in pos) for e,v in uses.items()),'Shared segment outside interchange'
    return stations,actors,edges,pos,paths,uses

def render_career_network(repo_root,config,rows):
    import matplotlib.pyplot as plt
    import matplotlib.patheffects as pe
    from matplotlib.patches import FancyBboxPatch
    from PIL import Image
    root=Path(repo_root);data=json.loads((root/config['layout_file']).read_text(encoding='utf8'))
    assert {r['film_id'] for r in rows}=={s['film_id'] for s in data['stations']}
    stations,actors,edges,pos,paths,uses=layout(data)
    colors={a['name']:a['color'] for a in actors};codes={a['name']:a['code'] for a in actors}
    W=GX*UNIT; H=GY*UNIT+550
    yoff=330; bg='#F3F4F6';ink='#171B20';muted='#53606B'
    fig=plt.figure(figsize=(22,22*H/W),facecolor=bg)
    ax=fig.add_axes([0,0,1,1]);ax.set(xlim=(0,W),ylim=(H,0),aspect='equal');ax.axis('off')
    def xy(p):return np.array([p[0]*UNIT,p[1]*UNIT+yoff])
    def label(x,y,s,**kw):return ax.text(x,y,s,color=kw.pop('color',ink),**kw)
    label(150,80,'THE BOND UNDERGROUND',fontsize=39,weight='bold',va='top')
    label(150,243,'18 Bond cast members  ·  54 shared films  ·  147 co-credits',fontsize=14,va='top')
    label(W-150,90,'1948–2021',fontsize=25,weight='bold',ha='right',va='top')
    label(W-150,200,'CAREER CONNECTIONS  /  GALLERY EDITION',fontsize=10.5,ha='right',color=muted,va='top')
    label(150,320,'Follow a coloured career route. Interchange capsules mark shared film credits; plain crossings do not.',fontsize=11,color=muted,va='top')

    # Offset a bundle perpendicular to its octilinear centreline with mitered bends.
    # Each actor retains its own colour and a separate visible path.
    def offset_path(points,offset):
        p=np.asarray(points,float);delta=np.diff(p,axis=0)
        normals=np.stack([-delta[:,1],delta[:,0]],axis=1)/np.linalg.norm(delta,axis=1)[:,None]
        out=[p[0]+normals[0]*offset]
        for i in range(1,len(p)-1):
            a,b=normals[i-1],normals[i]; out.append(p[i]+(a+b)*offset/(1+np.dot(a,b)))
        out.append(p[-1]+normals[-1]*offset)
        return np.array(out)
    for e,members in edges.items():
        points=[xy(q) for q in paths[e]]
        for i,name in enumerate(members):
            off=(i-(len(members)-1)/2)*9
            pp=offset_path(points,off)
            line,=ax.plot(pp[:,0],pp[:,1],lw=2.15,color=colors[name],solid_capstyle='round',solid_joinstyle='round',zorder=2)
            line.set_path_effects([pe.Stroke(linewidth=2.9,foreground=bg),pe.Normal()])
    # Horizontal label names adjacent to station; no remote leader lines.
    # Capsule widths encode the exact actor-code list, not station importance.
    station_texts=[]
    for i,s in enumerate(stations):
        x,y=xy(pos[i]); ns=s['actors']
        wd=30*len(ns)+16
        shared_exit=any(v>1 and pos[i] in e for e,v in uses.items())
        hh=46 if shared_exit else 18
        wd=max(wd,100) if shared_exit else wd
        ax.add_patch(FancyBboxPatch((x-wd/2,y-hh),wd,2*hh,boxstyle='round,pad=0,rounding_size=16',
                                  facecolor='white',edgecolor=ink,linewidth=1.05,zorder=5))
        for j,name in enumerate(ns):
            label(x+(j-(len(ns)-1)/2)*30,y,codes[name],fontsize=5.35,weight='bold',ha='center',va='center',zorder=6)
        title='\n'.join(textwrap.wrap(s['film_title'],width=19,break_long_words=False,break_on_hyphens=False))
        # Label block is vacant by construction: no route traverses it.
        station_texts.append(label(x,y-hh-12,title+'\n'+str(s['release_year']),ha='center',va='bottom',
                                   fontsize=8.4,linespacing=1.03,zorder=7))
    # Key uses actor codes as well as distinct line colours.
    legend_y=H-192
    ax.plot([150,W-150],[legend_y-60,legend_y-60],lw=.75,color='#D3D8DD')
    for i,a in enumerate(actors):
        col,row=i%6,i//6;x=150+col*(W-300)/6;y=legend_y+row*52
        ax.plot([x,x+58],[y,y],lw=3.3,color=a['color'],solid_capstyle='round')
        label(x+76,y,f"{a['code']}  {a['name']}",fontsize=10.5,va='center')
    label(150,H-34,'Adam Green  /  coffeetableviz',fontsize=9.5,va='center')
    label(W-150,H-34,'Wikidata + corroborating cast listings  ·  selected cohort; schematic positions, not time or place',fontsize=8.5,ha='right',va='center',color=muted)

    fig.canvas.draw();renderer=fig.canvas.get_renderer()
    bboxes=[t.get_window_extent(renderer) for t in station_texts]
    for i,bb in enumerate(bboxes):
        assert bb.x0>0 and bb.x1<fig.bbox.width and bb.y0>0 and bb.y1<fig.bbox.height,(i,bb)
        assert not any(bb.overlaps(ob) for ob in bboxes[:i]),('label overlap',i)
    output=root/config['output_file'];output.parent.mkdir(parents=True,exist_ok=True)
    fig.savefig(output,dpi=config.get('dpi',240),facecolor=bg)
    with plt.rc_context({'pdf.fonttype':42}):
        fig.savefig(output.with_suffix('.pdf'),facecolor=bg,metadata={'Title':'The Bond Underground | Schematic gallery edition','Author':'Adam Green / coffeetableviz'})
    plt.close(fig)
    with Image.open(output) as im:
        for w in (1600,390,320):
            im.convert('RGB').resize((w,round(im.height*w/im.width)),Image.Resampling.LANCZOS).save(output.with_name(f'qa_{w}_{output.name}'))
    stats={'stations':len(stations),'actors':len(actors),'unique_edges':len(edges),'actor_edges':sum(map(len,edges.values())),'shared_grid_segments':sum(v>1 for v in uses.values())}
    print('Network QA',stats)
    output.with_name('network_schematic_qa.json').write_text(json.dumps(stats,indent=2))
    return output
