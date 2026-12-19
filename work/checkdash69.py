"""Contrôle du rig en coordonnées monde avant rastérisation."""
from impulse import frame
import numpy as np
for style in ['V68','A','B','C','F']:
    for ground in (True,False):
        track=[]
        poses=[frame(i,ground,style,track) for i in range(76)]
        points=np.array(track)
        delta=np.linalg.norm(np.diff(points,axis=0),axis=2)
        silhouette=np.array([np.ptp(np.where(im)[0]) for im in poses])
        print(style,'sol' if ground else 'air','pas max bassin / chevilles / genoux / cou',delta.max(axis=0).round(2),'hauteur',silhouette.min(),silhouette.max())
        assert all(not im[:,[0,-1]].any() and not im[[0,-1]].any() for im in poses)
        if ground:
            f=np.arange(76)
            for sign in (-1,1):
                for fury in (0,20):
                    for span,foot,x in [(slice(0,18),1,.7*f+.175*np.maximum(f-14,0)**2),
                                        (slice(56,76),2,143.8+fury-12*((76-f)/20)**2)]:
                        fixed=sign*(points[span,foot,0]+x[span])
                        assert np.ptp(fixed)<.011
                        assert np.ptp(points[span,foot,1])<=1
        if style=='F':
            assert delta[:,1:3].max()<3 and delta[:,5].max()<1
