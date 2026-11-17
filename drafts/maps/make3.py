from common import *
apps=[('B','«Биография» стройки',{'Вопрос':['Как живёт китайский объект после стройки?'],'Источники':['Бартке, Ван Сяогуан','Пресса о сдаче','Обследование 2008 г.'],'Как работать':['Идея → договор → стройка → сдача → судьба','Дорога Ворета – Велдия, ж/д на Джибути'],'Что даст':['Наглядно видно кредитора и подрядчика']}),
('C','Региональная история',{'Вопрос':['Что китайские стройки значили для региона?'],'Источники':['Доклады о голоде (HRW 1991)','Местная пресса','Работы о промзоне в Дукеме'],'Как работать':['Один регион на фоне местных событий','Волло, Тигре, Дукем'],'Что даст':['Прямо по профилю «Историческая регионалистика»']}),
('D','Историческая память',{'Вопрос':['Что стороны помнят, а что забыли?'],'Источники':['Юбилейные речи (2020)','Здание Африканского союза','История врача Мэй Гэнняня'],'Как работать':['Сравнить речи с реальной историей'],'Что даст':['Закрывает критерий о памяти (ПК-3)']})]
# overview
g=['graph G { layout=twopi; ranksep=1.6; overlap=false; root=c;','node [fontname="DejaVu Sans", fontsize=16, shape=box, style="rounded,filled", penwidth=1.4];',
 'c [label="%s", shape=ellipse, fillcolor="white", penwidth=2.2, fontsize=17];'%w('Китайское экономическое присутствие в Эфиопии 1970–2025',22)]
for k,name,d in apps:
    g.append(f'{k} [label="{w(name,16)}", fillcolor="{EDGE[k]}", fontcolor="white", fontsize=17];'); g.append(f'c -- {k} [color="{EDGE[k]}", penwidth=2.6];')
    for i,(h,v) in enumerate(d.items()):
        n=f'{k}{i}'; g.append(f'{n} [label="{w(v[0],20)}", fillcolor="{COL[k]}", color="{EDGE[k]}", fontsize=14];'); g.append(f'{k} -- {n} [color="{EDGE[k]}"];')
g.append('}'); render('m3_overview','\n'.join(g))
for idx,(k,name,d) in enumerate(apps):
    g=['graph G { layout=twopi; ranksep=1.5; overlap=false; root=t;','node [fontname="DejaVu Sans", fontsize=14, shape=box, style="rounded,filled", penwidth=1.3];',
       f't [label="{w(name,16)}", shape=ellipse, fillcolor="{EDGE[k]}", fontcolor="white", fontsize=17];']
    for i,(h,v) in enumerate(d.items()):
        hn=f'h{i}'; g.append(f'{hn} [label="{h}", fillcolor="{COL[k]}", color="{EDGE[k]}", fontsize=15];'); g.append(f't -- {hn} [color="{EDGE[k]}", penwidth=2];')
        for j,s in enumerate(v):
            n=f's{i}{j}'; g.append(f'{n} [label="{w(s,22)}", fillcolor="white", color="{EDGE[k]}", fontsize=13];'); g.append(f'{hn} -- {n} [color="{EDGE[k]}"];')
    g.append('}'); render(f'm3_{idx}','\n'.join(g))
