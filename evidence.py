for k in range(2):
 run('repeat'+str(k),'go','test','./internal/scan','-count=100','-run','^TestEvidenceGroup$/^added$')
run('full','go','test','./...')
