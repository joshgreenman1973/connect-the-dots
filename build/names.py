"""Corrections to what the detectors called things, made by looking at every box. 6_export.py applies them.
NAMES: {old word: {new word, or None to strike it: 'work ids'}}. A bare id covers every box of that word in the work.
id@left,top picks one box, by its corner in percent; a work with any @ entry loses its other boxes of that word unless they're listed too."""
NAMES={
'angel':{
 'putto':'4220 20239 28351 97442 107910 79947 80174 12073@7,21 12073@64,21 111671 151988 16485 16488 39479 101077@50,0 101077@64,2 101077@10,26 86274@37,16',
 'Cupid':'202430 215319 109055 6974 49664 110242@24,2 17988@63,44 111848@89,43 100356@55,0',
 'angel':'2484@3,11',
 None:'3678 138156 12879 84339 106553 46212 12977 93758 22118 31953 80479 149717 137060 148554 100094 22653 48532 80745 188965 109029 154054 51130 79813 84469 21465 111615 158198 44900 108978 12883 40 105466 3818 23366 15462 119372 122064 213732 79537 4395 5571'},
'Cupid':{None:'12977'},
'Jesus':{
 'baby Jesus':'23972 27310 16958 80530 59916 111250 16303 188974 111456 16188 109584 16295 16237 16494 109323 32091 16143 30427 25582 80537 111441 16205 21937 269805 12000 41208 82190',
 'Jesus on the cross':'52560 80084 27747 182379 22472 150768 56133 19520 4102 59837 53061 22527 242449 90071 16234 111622 16241 59856 32536 25469',
 'the dead Jesus':'16261 86323 106559 16137',
 'the suffering Jesus':'234781 16499 59912 59897 23354',
 'Jesus in glory':'31173 19336 28173 51514',
 'Jesus in life':'11392 106553 3827 16200 58052',
 None:'106568 4325 65509'},
'donkey':{None:'131520'},
'horse':{'donkey':'16134 16205 16497 38245 145832',None:'22646 111647 26617 890'},
'wreath':{'crown of thorns':'19520 147614'},
'cross':{None:'22866 94241 119385 47203 48215 234005'},
'crown':{None:'90168 111670 2292 12883 4395'},
'flute':{None:'88337 22118 21221 51535 88374'},
'spear':{'spear or staff':'*',None:'97916 3802 51514 69139 13120'},
'sword':{None:'21872'},
'skull':{None:'51002'},
}
FIGURE={'Cupid','baby Jesus','Jesus in life','the suffering Jesus','Jesus on the cross','the dead Jesus','Jesus in glory'}   # shown as written, without 'the '
def fix(x,w,h):
    """The right word for a box, or None to strike it."""
    T=NAMES.get(x['l'])
    if not T: return x['l']
    if x.get('ic') and x['l']!='Cupid': return x['l']   # placed by eye already
    at='%s@%d,%d'%(x['k'],round(100*x['b'][0]/w),round(100*x['b'][1]/h)); some=False; every=None
    for new,ids in T.items():
        for i in ids.split():
            if i==at: return new
            if i.startswith(x['k']+'@'): some=True
            if i==x['k']: return new
            if i=='*': every=new
    return None if some else every or x['l']
