"""Data-driven, octilinear relationship map (curated route membership)."""
from collections import defaultdict
from math import hypot, isclose
import re

def prepare_relationship_tube(rows, config):
    """Pure structural preflight. No drawing or chart generation."""
    station_layout = config["station_layout"]
    colors = config["route_colors"]
    if not rows or not station_layout or not colors:
        raise ValueError("Map data, station layout and route colors are required.")
    if any(not re.fullmatch(r"#[0-9A-Fa-f]{6}", c) for c in colors.values()):
        raise ValueError("Invalid route color.")
    if len({c.lower() for c in colors.values()}) != len(colors):
        raise ValueError("Colors must be unique by route.")
    routes = defaultdict(list)
    members = defaultdict(set)
    seen = set()
    for row in rows:
        name, band = row[config.get("route_field", "musician")], row[config.get("station_field", "band_id")]
        if not name or name not in colors or band not in station_layout:
            raise ValueError(f"Missing route or station: {name!r}, {band!r}")
        if not row["source_url"].startswith("https://"):
            raise ValueError("Every membership needs a traceable source URL.")
        if (name, band) in seen:
            raise ValueError(f"Repeated membership: {name}, {band}")
        seen.add((name,band))
        routes[name].append((int(row["sequence"]),band))
        members[band].add(name)
    if set(routes) != set(colors) or set(members) != set(station_layout):
        raise ValueError("Layout and route declarations must match the data exactly.")
    pts = {key: tuple(float(v) for v in val["xy"]) for key,val in station_layout.items()}
    if any(len(p)!=2 for p in pts.values()) or len(set(pts.values())) != len(pts):
        raise ValueError("Each station needs a unique 2D coordinate.")
    edges = defaultdict(list)
    for name, stops in routes.items():
        stops.sort()
        if len(stops)<2 or [seq for seq,_ in stops]!=list(range(1,len(stops)+1)):
            raise ValueError(f"Invalid route sequence: {name}")
        for (_,a),(_,b) in zip(stops,stops[1:]):
            x1,y1=pts[a]; x2,y2=pts[b]
            dx,dy=x2-x1,y2-y1
            if not (isclose(dx,0) or isclose(dy,0) or isclose(abs(dx),abs(dy))):
                raise ValueError(f"Non-octilinear segment: {a}->{b}")
            edges[tuple(sorted((a,b)))].append(name)

    # This first map has no grade-separated crossings. Reject incidental crossings
    # or collinear overlap so no unrelated paths imply a relationship.
    def orientation(a,b,c):
        return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
    def on_segment(a,b,p):
        return (isclose(orientation(a,b,p),0,abs_tol=1e-9) and
                min(a[0],b[0])-1e-9<=p[0]<=max(a[0],b[0])+1e-9 and
                min(a[1],b[1])-1e-9<=p[1]<=max(a[1],b[1])+1e-9)
    def intersects(a,b,c,d):
        o1,o2,o3,o4=orientation(a,b,c),orientation(a,b,d),orientation(c,d,a),orientation(c,d,b)
        return ((o1*o2<0 and o3*o4<0) or on_segment(a,b,c) or on_segment(a,b,d)
                or on_segment(c,d,a) or on_segment(c,d,b))
    edge_keys=list(edges)
    for u,(a,b) in enumerate(edge_keys):
        for other in edge_keys[u+1:]:
            c,d=other
            if set((a,b)) & set(other):
                # Shared endpoint is intentional; neither other end may lie
                # along the other edge beyond the common station.
                common=next(iter(set((a,b)) & set(other)))
                left=next(n for n in (a,b) if n!=common)
                right=next(n for n in other if n!=common)
                if on_segment(pts[common],pts[left],pts[right]) or on_segment(pts[common],pts[right],pts[left]):
                    raise ValueError("Distinct station edges overlap.")
            elif intersects(pts[a],pts[b],pts[c],pts[d]):
                raise ValueError("Unmarked crossing between unrelated routes.")
        for node,p in pts.items():
            if node not in (a,b) and on_segment(pts[a],pts[b],p):
                raise ValueError(f"Nonmember station lies on a route edge: {node}")
    return routes,members,pts,edges

def render_relationship_tube(repo_root,config,rows,add_header,add_footer,save):
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    from chart_style import BG, TEXT, MUTED

    if config.get("render_profile")!="social_square":
        raise ValueError("Relationship maps use the approved square profile.")
    routes,members,pts,edges=prepare_relationship_tube(rows,config)
    colors=config["route_colors"]
    fig=plt.figure(figsize=(8,8),facecolor=BG)
    top=add_header(fig,config["title"],config["subtitle"],config.get("explainer"),config=config)
    bottom=.30
    if top-bottom<.35:
        raise ValueError("Insufficient map space after header.")
    ax=fig.add_axes([.085,bottom,.83,top-bottom])
    ax.set_xlim(-.20,14.25)
    ax.set_ylim(.65,9.3)
    ax.set_aspect("equal",adjustable="box")
    ax.axis("off")

    # The same ordered color bundle is used in both directions of an edge.
    # Offset in the map's coordinate units, not in data or elapsed time.
    order={artist:i for i,artist in enumerate(colors)}
    for (a,b),names in sorted(edges.items()):
        x1,y1=pts[a]; x2,y2=pts[b]
        dx,dy=x2-x1,y2-y1
        norm=hypot(dx,dy)
        nx,ny=-dy/norm,dx/norm
        for j,name in enumerate(sorted(names,key=order.get)):
            shift=(j-(len(names)-1)/2)*.20
            ax.plot([x1+nx*shift,x2+nx*shift],[y1+ny*shift,y2+ny*shift],
                    color=colors[name],lw=3.6,solid_capstyle="round",zorder=2)
    for band,p in pts.items():
        x,y=p
        shared=len(members[band])>1
        # A shared station marker is deliberately categorical, not area-encoded.
        ax.scatter([x],[y],s=360 if shared else 135,
                   facecolor="white",edgecolor=TEXT,linewidth=1.8,zorder=4)
        label=config["station_layout"][band]
        ax.annotate(label["label"],(x,y),xytext=tuple(label["offset"]),
                    textcoords="offset points",ha=label.get("ha","center"),
                    va=label.get("va","center"),fontsize=13.5,
                    color=TEXT,fontweight="semibold" if shared else "normal",
                    linespacing=1.05,zorder=5)
    handles=[Line2D([0,1],[0,0],color=c,lw=4,solid_capstyle="round",label=n) for n,c in colors.items()]
    fig.legend(handles=handles,loc="lower center",bbox_to_anchor=(.5,.158),
               ncol=3,frameon=False,fontsize=12.5,handlelength=1.4,
               columnspacing=1.25,labelspacing=.65,handletextpad=.5,
               borderaxespad=0,labelcolor=TEXT)
    fig.text(.09,.135,config.get("interchange_caption", "Shared station = played in the same band, not necessarily together."),
             fontsize=10.6,color=MUTED,ha="left",va="bottom")
    add_footer(fig,config.get("footer_left","Adam Green | coffeetableviz"),
               config["source_text"],config=config)
    return save(fig,repo_root,config)
