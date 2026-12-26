"""Chronological octilinear metro strip, with joined stations for co-credited actors."""
import json, textwrap
from pathlib import Path

def render_career_transfer_map(repo_root,config,rows):
    if config.get("layout_variant") == "gallery_composed":
        from editorial_career_gallery_compose import render_career_gallery_compose
        return render_career_gallery_compose(repo_root,config,rows)
    if config.get("layout_variant") == "gallery_schematic":
        from editorial_career_network import render_career_network
        return render_career_network(repo_root,config,rows)
    if config.get("layout_variant") == "gallery_landscape":
        from editorial_career_gallery import render_career_gallery
        return render_career_gallery(repo_root, config, rows)
    import matplotlib.pyplot as plt
    import matplotlib.patheffects as pe
    from matplotlib.patches import FancyBboxPatch
    from PIL import Image
    from chart_style import BG, TEXT, MUTED
    root=Path(repo_root)
    data=json.loads((root/config['layout_file']).read_text(encoding='utf8'))
    assert {r['film_id'] for r in rows}=={s['film_id'] for s in data['stations']}
    assert len(rows)==data['counts']['stations']
    width=1200; top=376; height=top+data['map_height']+100
    fig=plt.figure(figsize=(8,8*height/width),facecolor=BG)
    ax=fig.add_axes([0,0,1,1]);ax.set_xlim(0,width);ax.set_ylim(height,0);ax.set_aspect('equal');ax.axis('off')
    ax.text(48,50,config['title'],fontsize=26,fontweight='bold',color=TEXT,va='top')
    ax.text(48,110,config['subtitle'],fontsize=15,color=TEXT,va='top')
    ax.text(48,149,'Transfer at a white station. Each actor has a unique two-letter route code.',fontsize=11.7,color=MUTED,va='top')
    ax.text(48,180,'Crossings without a station are not connections. Film order, not elapsed time.',fontsize=10.7,color=MUTED,va='top')
    for i,a in enumerate(data['actors']):
        col=i//6; row=i%6;x=53+col*384;y=223+row*23
        ax.plot([x,x+30],[y,y],lw=3.7,color=a['color'],solid_capstyle='round')
        ax.text(x+39,y,a['code']+' · '+a['name'],fontsize=10.0,va='center',color=TEXT)
    for a in data['actors']:
        p=data['paths'][a['name']]
        line,=ax.plot([q[0] for q in p],[top+q[1] for q in p],lw=2.85,color=a['color'],solid_capstyle='round',solid_joinstyle='round',zorder=2)
        line.set_path_effects([pe.Stroke(linewidth=4.5,foreground=BG),pe.Normal()])
    actor_codes={a['name']:a['code'] for a in data['actors']}
    for s in data['stations']:
        y=top+s['y']; x0,x1=s['span']
        ax.plot([42,620],[y+22,y+22],lw=.35,color='#D4D7DA',zorder=0)
        ax.text(48,y,str(s['release_year']),va='center',fontsize=9.5,color=MUTED)
        title='\n'.join(textwrap.wrap(s['film_title'],43))
        ax.text(146,y,title,va='center',fontsize=11.1,fontweight='medium',color=TEXT,linespacing=1.04)
        patch=FancyBboxPatch((x0-13,y-12),x1-x0+26,24,boxstyle='round,pad=0,rounding_size=12',
                              facecolor='white',edgecolor=TEXT,linewidth=1.45,zorder=5)
        ax.add_patch(patch)
        # Distinct small ring on each true member; all participants adjacent in this row.
        for n in s['actors']:
            ax.text(s['positions'][n],y,actor_codes[n],fontsize=6.5,fontweight='bold',ha='center',va='center',color=TEXT,zorder=6)
    ax.text(48,height-48,'Adam Green | coffeetableviz',fontsize=11,color=MUTED)
    ax.text(width-48,height-48,'Wikidata + corroborating cast listings | 24 Dec 2026',fontsize=9.5,color=MUTED,ha='right')
    output=root/config['output_file']; output.parent.mkdir(parents=True,exist_ok=True)
    fig.savefig(output,dpi=config.get('dpi',200),facecolor=BG);plt.close(fig)
    # Exact native-phone width resizes for review. No redraw, no crop to change data.
    with Image.open(output) as im:
        for w in (390,320):
            im.convert('RGB').resize((w,round(im.height*w/im.width)),Image.Resampling.LANCZOS).save(output.with_name(f'qa_{w}_{output.name}'))
    print('Saved full network and exact phone-width outputs:',output)
    return output
