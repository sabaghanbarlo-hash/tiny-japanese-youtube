from common import *
BEATS=[
 intro([n('こんにちは！'),e('Today: this, that, and where. Learn one pattern and you get a whole family of words.')],[[c('こ そ あ ど','ko · so · a · do','yellow',1,130)]]),
 B('class',[e('The first sound tells you where something is. Near me.'),n('こ。'),e('Near you.'),n('そ。'),e('Away from both of us.'),n('あ。'),e('And for questions.'),n('ど。')],[[c('こ','near me','green',1,110),c('そ','near you','blue',3,110)],[c('あ','far from both','orange',5,110),c('ど','which?','pink',7,110)]],pose='point'),
 B('class',[e('For things, add re.'),n('これ、それ、あれ、どれ。'),e('For places, the words are these. Notice the last pair changes a little.'),n('ここ、そこ、あそこ、どこ。')],[[c('これ','this','green',1),c('それ','that','blue',1),c('あれ','that over there','orange',1),c('どれ','which','pink',1)],[c('ここ','here','green',3),c('そこ','there','blue',3),c('あそこ','over there','orange',3),c('どこ','where','pink',3)]]),
 B('street',[e('Near and far depend on who is speaking. If Alex asks about something in his hand, he says this.'),('f','これはなんですか。'),e('I am across from him, so I answer with that.'),n('それはけしゴムです。')],[[c('これは なん ですか。','kore wa nan desu ka\nWhat is this?','blue',1,60)],[c('それは けしゴム です。','sore wa keshigomu desu\nThat is an eraser.','green',3,60)]],friend='Alex'),
 B('class',[e('These words stand alone. If a noun comes right after, change the ending to no.'),n('これはほんです。'),e('This is a book.'),n('このほんはわたしのです。'),e('This book is mine.')],[[c('これ は ほん です。','kore wa hon desu · This is a book.','green',1,66)],[c('この ほん は わたし の です。','kono hon wa watashi no desu · This book is mine.','blue',3,60)],[c('この・その・あの + noun','','yellow',4,56)]],pose='point'),
 B('class',[e('To ask where something is, name it, then ask where.'),n('トイレはどこですか。'),e('Where is the toilet? The answer:'),n('あそこです。')],[[c('トイレ は どこ ですか。','toire wa doko desu ka · Where is the toilet?','green',1,66)],[c('あそこ です。','asoko desu · It is over there.','orange',3)]],pose='point'),
 B('class',[e('To say next to something, put the thing first, then no, then the place word.'),n('ドアのよこ。')],[[c('ドア','door','blue',1,100),c('の','no','pink',1,100),c('よこ','yoko · side','green',1,100)],[c('next to the door','','white',1,60)]]),
 *dialogue('this-that-where'),
 quiz('Point to something near you and ask: what is this?','What is this?','これは なん ですか。','kore wa nan desu ka'),
 quiz('How do you ask: where is the toilet?','Where is the toilet?','トイレは どこ ですか。','toire wa doko desu ka'),
 quiz('How do you say: that book, the one near you?','that book (near you)','その ほん','sono hon'),
 outro('Great work! Ko is near me, so is near you, a is far, do asks.'),
]
