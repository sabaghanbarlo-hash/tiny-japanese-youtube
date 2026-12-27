from common import *
BEATS=[
 intro([n('こんにちは！'),e('Today: three tiny words that do a lot of work. They mean of, also, and and.')],[[c('の','of / ’s','green',1,120),c('も','also','blue',1,120),c('と','and','orange',1,120)]]),
 B('class',[e('This one links two nouns. The owner, or the describing noun, comes first.'),n('わたしのかばん。'),e('My bag.'),n('ミカさんのほん。'),e('Mika’s book.'),n('にほんごのほん。'),e('A Japanese book.')],[[c('わたし の かばん','my bag','green',1,70)],[c('ミカさん の ほん','Mika’s book','blue',3,70)],[c('にほんご の ほん','a Japanese language book','orange',5,70)]],pose='point'),
 B('class',[e('If everyone knows the thing, you can drop it and keep the particle.'),n('それはアレックスさんのです。'),e('That is Alex’s.')],[[c('アレックスさん の かばん','Alex’s bag','white',0,66)],[c('アレックスさん の','Alex’s','green',1,80)]]),
 B('class',[e('To say also, use mo. It takes the place of wa. Never use both together.'),n('わたしもがくせいです。'),e('I am a student too.')],[[c('わたし は → わたし も','','yellow',0,70)],[c('わたし も がくせい です。','watashi mo gakusei desu · I am a student too.','blue',1,66)],[c('✗ わたし は も','','pink',1,60)]],expr='surprised'),
 B('class',[e('To join two nouns with and, use to.'),n('ほんとノート。'),e('A book and a notebook.'),e('It only joins nouns. It cannot join verbs or whole sentences.')],[[c('ほん','book','green',1,100),c('と','to · and','orange',1,100),c('ノート','notebook','green',1,100)],[c('nouns only!','','pink',3,64)]],pose='point'),
 *dialogue('no-mo-to'),
 quiz('How do you say: my phone? Phone is keitai.','my phone','わたしの けいたい','watashi no keitai'),
 quiz('How do you say: Alex is a student too?','Alex is a student too.','アレックスさんも がくせい です。','Arekkusu-san mo gakusei desu'),
 quiz('How do you say: a pen and a wallet?','a pen and a wallet','ペンと さいふ','pen to saifu'),
 outro('Great work! No for of, mo for also, to for and.'),
]
