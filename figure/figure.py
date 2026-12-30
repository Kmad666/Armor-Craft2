"""Heroic male figure, step 1: shape. Combines the CC0 MakeHuman base mesh with weighted
shape targets and returns plain numpy arrays (metres, Y up, facing +Z, feet at Y=0)."""
import numpy as np, os, json, gzip
DATA=os.environ.get('MH_DATA','makehuman/makehuman/data')
def load_base():
    v=[];faces={};g=None
    for l in open(DATA+'/3dobjs/base.obj'):
        if l.startswith('v '): v.append([float(t) for t in l.split()[1:4]])
        elif l.startswith('g '): g=l.split()[1]
        elif l.startswith('f '): faces.setdefault(g,[]).append([int(t.split('/')[0])-1 for t in l.split()[1:]])
    return np.array(v),faces
def add(v,path,w):
    if not w: return
    p=DATA+'/targets/'+path+'.target'
    a=np.loadtxt(p,comments='#',ndmin=2)
    if a.size: v[a[:,0].astype(int)]+=w*a[:,1:4]
def shape(recipe):
    v,f=load_base()
    for path,w in recipe.items():
        if path.startswith('LR/'):
            d,n=path[3:].split('/'); add(v,f'{d}/l-{n}',w); add(v,f'{d}/r-{n}',w)
        else: add(v,path,w)
    return v,f
