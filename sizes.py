for l,mb in [('R',1024),('S',20480),('T',102400)]:
 disk(l,mb)
 trial(l,l+'small',12)
 print('post',l,read(setup(l)))
 time.sleep(2)
 print('later',l,read(setup(l)))
