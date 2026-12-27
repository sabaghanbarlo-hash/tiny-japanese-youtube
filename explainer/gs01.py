from common import *
BEATS=[
 intro([n('こんにちは！'),e('Today: the most useful pattern in Japanese. It lets you say what someone or something is.')],[[c('A は B です','A wa B desu · A is B','yellow',1,110)]]),
 B('class',[e('Start with the topic, the thing you want to talk about. Then mark it with this little word. Think of it as: as for.'),n('わたしは','わたしは'),e('As for me.')],[[c('わたし','watashi · I','blue',1),c('は','wa · as for','pink',1)]],pose='point'),
 B('class',[e('Then say what it is, and finish politely.'),n('がくせいです。'),e('All together: I am a student.'),n('わたしはがくせいです。')],[[c('わたし','I','blue',3),c('は','wa','pink',3),c('がくせい','gakusei · student','green',1),c('です','desu · am','orange',1)],[c('I am a student.','as for me, student am','white',3,56)]],pose='point'),
 B('class',[e('Careful. This character is usually read ha, but as a topic marker we say wa.'),n('わ','は (wa)')],[[c('は','written “ha”','white',0,170),c('wa','said as a particle','pink',0,150)]],expr='surprised'),
 B('class',[e('To ask a yes or no question, keep the same order and add one sound at the end.'),n('にほんじんですか。'),e('Are you Japanese? Answer yes, or no.'),n('はい。いいえ。')],[[c('にほんじん です か','nihonjin desu ka · Are you Japanese?','green',1,72)],[c('はい','hai · yes','blue',3),c('いいえ','iie · no','orange',3)]],pose='point'),
 B('class',[e('To say is not, swap the ending.'),n('がくせいじゃありません。'),e('I am not a student. In formal writing you will also see a longer form.'),n('ではありません。')],[[c('です','is','green',0,90),c('じゃ ありません','ja arimasen · is not','pink',1,80)],[c('では ありません','dewa arimasen · formal','white',3,56)]]),
 B('class',[e('Japanese leaves out what is already obvious, so you often drop the word for I.'),n('がくせいです。'),e('For you, use the person’s name plus san.'),n('アレックスさんはがくせいですか。'),e('But never add san to your own name.')],[[c('がくせい です','(I) am a student','green',1)],[c('アレックスさん は…','Arekkusu-san wa · Alex, are you…','blue',3,60)],[c('ミカ です  ✓','never ミカさん for yourself','yellow',4,60)]],friend=None),
 *dialogue('desu-and-wa'),
 quiz('How do you say: I am a teacher? Teacher is sensei.','I am a teacher.','わたしは せんせい です。','watashi wa sensei desu'),
 quiz('How do you ask: are you a student?','Are you a student?','がくせい ですか。','gakusei desu ka'),
 quiz('How do you say: I am not Japanese?','I am not Japanese.','にほんじん じゃ ありません。','nihonjin ja arimasen'),
 outro('Great work! Topic, then wa, then what it is, then desu.'),
]
