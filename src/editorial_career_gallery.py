"""Print edition of the verified career-transfer map, with direct film labels."""
import json
import textwrap
from pathlib import Path


def render_career_gallery(repo_root, config, rows):
    import matplotlib.pyplot as plt
    import matplotlib.patheffects as pe
    from matplotlib.patches import FancyBboxPatch
    from PIL import Image

    root = Path(repo_root)
    data = json.loads((root / config['layout_file']).read_text(encoding='utf8'))
    assert {r['film_id'] for r in rows} == {s['film_id'] for s in data['stations']}
    assert len(rows) == len(data['stations']) == data['counts']['stations']
    assert len(set(a['color'] for a in data['actors'])) == len(data['actors'])

    # Same octilinear routes, rigid 90-degree change of orientation, not a redraw
    # of the relationship data. The full-size print has room for all film titles.
    W, H = 4400, 2500
    bg, ink, muted = '#F3F4F6', '#171B20', '#53606B'
    xoff, yoff = 245, 1020
    def tx(p): return [xoff + p[1], yoff + p[0] - 660]
    fig = plt.figure(figsize=(20, 20*H/W), facecolor=bg)
    ax = fig.add_axes([0,0,1,1])
    ax.set(xlim=(0,W), ylim=(H,0), aspect='equal')
    ax.axis('off')

    def label(x,y,s,**kwargs):
        return ax.text(x,y,s,color=kwargs.pop('color',ink),**kwargs)
    label(145,113,'THE BOND UNDERGROUND',fontsize=44,weight='bold',va='top')
    label(145,292,'Eighteen Bond cast members. Fifty-four shared films. One interconnected career map.',
          fontsize=15.1,va='top')
    label(W-145,124,'1948–2021',fontsize=28,weight='bold',ha='right',va='top')
    label(W-145,245,'FILM CONNECTIONS  /  GALLERY EDITION',fontsize=11.4,color=muted,ha='right',va='top')
    label(145,374,'Follow a coloured actor route. Change lines at a white film station; crossings without a station are not connections.',
          fontsize=11.7,color=muted,va='top')

    codes={a['name']:a['code'] for a in data['actors']}
    labels=[]
    for i,s in enumerate(data['stations']):
        x,y0=tx([s['span'][0],s['y']]); _,y1=tx([s['span'][1],s['y']])
        upper=i%2==0
        anchor=955 if upper else 1545
        # Fine neutral leader behind every actor line. Leaders are references,
        # not routes; the only transfer symbol is the outlined capsule.
        ax.plot([x,x],[y0-15 if upper else y1+15,anchor+9 if upper else anchor-9],
                lw=.48,color='#B2BAC1',zorder=0)
        title=textwrap.wrap(s['film_title'],width=29,break_long_words=False,break_on_hyphens=False)
        title[-1]+='  ·  '+str(s['release_year'])
        labels.append(label(x,anchor,'\n'.join(title),fontsize=9.9,
                             rotation=65,rotation_mode='anchor',ha='left' if upper else 'right',
                             va='center',linespacing=1.03,zorder=8))

    for a in data['actors']:
        points=[tx(p) for p in data['paths'][a['name']]]
        line,=ax.plot([p[0] for p in points],[p[1] for p in points],lw=3.25,color=a['color'],
                      solid_capstyle='round',solid_joinstyle='round',zorder=2)
        line.set_path_effects([pe.Stroke(linewidth=4.75,foreground=bg),pe.Normal()])
    for s in data['stations']:
        x,y0=tx([s['span'][0],s['y']]); _,y1=tx([s['span'][1],s['y']])
        ax.add_patch(FancyBboxPatch((x-17,y0-13),34,y1-y0+26,
                                   boxstyle='round,pad=0,rounding_size=13',
                                   facecolor='white',edgecolor=ink,linewidth=1.15,zorder=5))
        for name in s['actors']:
            _,y=tx([s['positions'][name],s['y']])
            label(x,y,codes[name],fontsize=6.1,weight='bold',ha='center',va='center',zorder=7)

    # Six columns, three rows of direct colour and code keys.
    ax.plot([145,W-145],[2110,2110],color='#D3D8DD',lw=.8)
    for i,a in enumerate(data['actors']):
        c,r=i%6,i//6
        x=145+c*690; y=2170+r*67
        ax.plot([x,x+76],[y,y],color=a['color'],lw=4.2,solid_capstyle='round')
        label(x+94,y,f"{a['code']}  {a['name']}",fontsize=11.2,va='center')
    label(145,2418,'Adam Green  /  coffeetableviz',fontsize=11.2,weight='medium',va='center')
    label(W-145,2380,'Wikidata + corroborating cast listings  ·  24 December 2026',fontsize=10.0,color=muted,ha='right',va='center')
    label(W-145,2425,'Selected cohort and source coverage; shared film credit, not necessarily a shared scene. Chronological order; spacing is schematic.',
          fontsize=9.1,color=muted,ha='right',va='center')

    # Validate actual label bounds with the same backend used for the render.
    fig.canvas.draw()
    renderer=fig.canvas.get_renderer()
    inv=ax.transData.inverted()
    for i,t in enumerate(labels):
        bb=t.get_window_extent(renderer=renderer)
        x0,y1=inv.transform((bb.x0,bb.y0)); x1,y0=inv.transform((bb.x1,bb.y1))
        assert x0>=75 and x1<=W-75, (i,t.get_text(),x0,x1)
        assert y0>=420 and y1<=2100,(i,t.get_text(),y0,y1)
    output=root/config['output_file']
    output.parent.mkdir(parents=True,exist_ok=True)
    fig.savefig(output,dpi=config.get('dpi',240),facecolor=bg)
    # Vector print edition generated in the same CI renderer. Embedded fonts.
    with plt.rc_context({'pdf.fonttype':42}):
        fig.savefig(output.with_suffix('.pdf'),facecolor=bg,
                    metadata={'Title':'The Bond Underground — Gallery edition','Author':'Adam Green / coffeetableviz'})
    plt.close(fig)
    with Image.open(output) as im:
        for w in (1600,390,320):
            im.convert('RGB').resize((w,round(im.height*w/im.width)),Image.Resampling.LANCZOS).save(
                output.with_name(f'qa_{w}_{output.name}'))
    print('Saved gallery PNG, vector PDF and screen QA:',output)
    return output
