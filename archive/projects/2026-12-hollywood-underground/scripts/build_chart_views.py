"""Validate data and compute deterministic transfer-map geometry for the static gallery release."""
import csv, json, argparse
from pathlib import Path
P=Path(__file__).resolve().parents[1]
def read(name):
    with (P/'data'/name).open(encoding='utf8',newline='') as f:return list(csv.DictReader(f))
def prepare():
    actors=read('actor_cohort.csv');credits=read('career_credit_candidates.csv');stations=read('shared_film_stations.csv')
    names=[a['name'] for a in actors]
    assert len(names)==len(set(names))==18
    assert len({a['color'].casefold() for a in actors})==18
    assert len({a['code'] for a in actors})==18 and all(len(a['code'])==2 for a in actors)
    cmap={(c['film_id'],c['actor']):c for c in credits}
    assert len(cmap)==len(credits)==1111
    assert len(stations)==len({s['film_id'] for s in stations})==54
    stations=sorted(stations,key=lambda s:(int(s['release_year']),s['film_title'].casefold(),s['film_id']))
    for s in stations:
        s['actors']=s['actors'].split('|');s['release_year']=int(s['release_year'])
        assert len(set(s['actors']))==len(s['actors'])>=2
        assert all(cmap[(s['film_id'],n)]['status']=='corroborated_cast' for n in s['actors'])
        assert s['cast_audit_url'].startswith('https://')
    assert sum(len(s['actors']) for s in stations)==147
    # Every route must have a corroborated, released, official Eon Bond-film credit.
    station_by_id={s['film_id']:s for s in stations}
    assert all(a['name'] in station_by_id[a['bond_film_id']]['actors'] and a['bond_source_url'].startswith('https://') for a in actors)
    assert set(c['actor'] for c in credits)==set(names)
    assert not {'Michael Caine','Robert Pattinson'}.intersection(names)
    # Connected actor graph, including one-station George Lazenby.
    seen={names[0]}
    while True:
        prior=seen.copy()
        for s in stations:
            if seen.intersection(s['actors']):seen.update(s['actors'])
        if seen==prior:break
    assert seen==set(names)
    # At a film, gather all transferred lines into one contiguous block, preserving
    # order within participants and within the other routes. Minimise total lane movement.
    lane=names.copy(); layout=[]; y=0; gap=26
    for s in stations:
        members=set(s['actors']); group=[n for n in lane if n in members]; other=[n for n in lane if n not in members]
        old={n:i for i,n in enumerate(lane)}
        def cost(candidate):
            return (sum(abs(i-old[n]) for i,n in enumerate(candidate)),max(abs(i-old[n]) for i,n in enumerate(candidate)))
        choices=[other[:i]+group+other[i:] for i in range(len(other)+1)]
        new=min(choices,key=cost)
        delta=max(abs(i-old[n]) for i,n in enumerate(new))
        step=max(54,delta*gap+24)
        y+=step
        positions={n:660+i*gap for i,n in enumerate(new)}
        group_pos=sorted(positions[n] for n in members)
        assert group_pos==list(range(group_pos[0],group_pos[-1]+1,gap))
        assert not any(group_pos[0]<=x<=group_pos[-1] for n,x in positions.items() if n not in members)
        layout.append({**s,'y':y,'positions':positions,'span':[group_pos[0],group_pos[-1]],'max_shift':delta});lane=new
    # Each actor is active from first to last shared station. Segments with straight
    # vertical / 45-degree / vertical geometry are emitted between successive rows.
    paths={}
    for n in names:
        hits=[i for i,s in enumerate(layout) if n in s['actors']]
        first,last=min(hits),max(hits);steps=layout[first:last+1]
        pts=[[steps[0]['positions'][n],steps[0]['y']-14],[steps[0]['positions'][n],steps[0]['y']]]
        for s,t in zip(steps,steps[1:]):
            x0,x1=s['positions'][n],t['positions'][n];dy=abs(x1-x0);m=(s['y']+t['y'])/2
            assert t['y']-s['y']>=dy+24
            pts.extend([[x0,m-dy/2],[x1,m+dy/2],[x1,t['y']]])
        pts.append([steps[-1]['positions'][n],steps[-1]['y']+14]);paths[n]=pts
    # Source-listed candidate careers may include imprecise classification/coverage. Do
    # not mark these as corroborated or invent additional transfers.
    career={n:[] for n in names}
    for c in sorted(credits,key=lambda r:(r['release_year'],r['film_title'].casefold(),r['film_id'])):
        if c['status'] in ('corroborated_cast','source_listed','unresolved_credit'):
            career[c['actor']].append({k:c[k] for k in ('film_id','film_title','release_year','status','source_url')})
    return dict(actors=actors,stations=layout,paths=paths,career=career,map_height=y+38,
                counts=dict(actors=len(actors),stations=len(stations),credits=sum(len(s['actors']) for s in stations),candidate_credits=sum(map(len,career.values())),all_source_records=len(credits)))
if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--check-only',action='store_true');args=parser.parse_args()
    data=prepare();print(json.dumps(data['counts']), 'map_height',data['map_height'])
    if not args.check_only:
        (P/'data'/'network_layout.json').write_text(json.dumps(data,ensure_ascii=False,separators=(',',':')),encoding='utf8')
        # The interactive prototype remains at its earlier draft commit; the\n        # static release neither builds nor ships a runnable explorer.\n
# Temporary draft-only transfer of Adam's approved large media file; do not merge.
    if not args.check_only:
        import hashlib
        part_dir=P/'transfer'
        destination=P/'output'/'walkthrough-60fps.mp4'
        destination.parent.mkdir(exist_ok=True)
        data=(part_dir/'video-part-1.bin').read_bytes()+(part_dir/'video-part-2.bin').read_bytes()
        assert len(data)==17060729 and hashlib.sha256(data).hexdigest()=='bc936d03a6c2f2b9c7ffaa7d6ee5ee19af5690145286fc68dc617ab7ec26c63e'
        destination.write_bytes(data)
        print('Verified exact approved gallery video SHA256')
