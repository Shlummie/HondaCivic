from pathlib import Path
code=Path(r'work/civic_v6_finish_body.py').read_text()
code=code.replace('civic-v6-upperbody-checkpoint.blend','civic-v6-before-lower-rear.blend')
code=code.replace('X0=1.47;X1=1.84;Z0=.600;Y0=.800','X0=1.565;X1=1.84;Z0=.191;Y0=.720')
code=code.replace('if -2.19<p.x<-1.46 and .36<abs(p.y)<.82 and .59<p.z<.85:','if False:')
exec(code,globals())
