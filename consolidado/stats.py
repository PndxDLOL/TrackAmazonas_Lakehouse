"""Intervalo exploratorio del cociente de medianas conservando parejas y bloques."""
import statistics,math
import numpy as np

def describe(values):
    med=statistics.median(values)
    return dict(samples_ms=values,median_ms=med,min_ms=min(values),max_ms=max(values),
                mad_ms=statistics.median(abs(x-med) for x in values),
                iqr_ms=float(np.percentile(values,75)-np.percentile(values,25)))

def block_interval(before,after,rounds=4000,seed=42):
    if len(before)!=len(after) or len(before)<3:raise ValueError('Se requieren parejas de tiempo, n>=3')
    if not all(math.isfinite(x) and x>0 for x in [*before,*after]):raise ValueError('Tiempos positivos y finitos')
    n=len(before);size=min(5,max(1,n//5));rng=np.random.default_rng(seed)
    starts=rng.integers(0,n,size=(rounds,math.ceil(n/size)))
    indices=((starts[:,:,None]+np.arange(size)[None,None,:])%n).reshape(rounds,-1)[:,:n]
    ratios=np.median(np.asarray(before)[indices],axis=1)/np.median(np.asarray(after)[indices],axis=1)
    low,high=[float(x) for x in np.percentile(ratios,[2.5,97.5])]
    return dict(low=low,high=high,block_pairs=size,rounds=rounds,seed=seed,
        method='Bootstrap circular de bloques de parejas antes/después; cociente de medianas; percentiles 2.5 y 97.5.',
        verdict='mejora observada' if low>1 else 'regresión observada' if high<1 else 'sin diferencia concluyente',
        caveat='Exploratorio y condicionado a esta sesión. No elimina deriva, dependencia larga ni múltiples comparaciones; no es garantía productiva.')
