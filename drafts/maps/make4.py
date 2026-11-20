from common import *
L=[('B','Объекты',{'Что изучаю':['Историю одной стройки от договора до наших дней'],'Примеры':['Дорога Ворета – Велдия (1971–1983)','Ж/д Аддис-Абеба – Джибути (2010-е)'],'Источники':['Бартке, Ван Сяогуан','Пресса о сдаче объектов'],'Что видно':['Кто платил, кто строил, что получилось']}),
('C','Место',{'Что изучаю':['Что китайские стройки значили для района'],'Примеры':['Волло и голод 1972–1974','Тигре и ж/д на Мэкэле','Дукем и промзона'],'Источники':['Работы о голоде (Miller, Holt; Kidane)','Координаты проектов в AidData'],'Что видно':['Где строил Китай и как это менялось']}),
('A','Люди',{'Что изучаю':['Тех, кто строил и учился'],'Примеры':['Механики на дороге учили эфиопов','Врач Мэй Гэннянь (ум. 1975)'],'Источники':['Мемуары и пресса','Книга М. Дриссен (2019)'],'Что видно':['Как присутствие выглядело на месте']})]
for idx,(k,name,d) in enumerate(L):
    g=['graph G { layout=twopi; ranksep=1.45; overlap=false; root=t;','node [fontname="DejaVu Sans", fontsize=15, shape=box, style="rounded,filled", penwidth=1.3];',
       f't [label="{name}", shape=ellipse, fillcolor="{EDGE[k]}", fontcolor="white", fontsize=19];']
    for i,(h,v) in enumerate(d.items()):
        hn=f'h{i}'; g.append(f'{hn} [label="{h}", fillcolor="{COL[k]}", color="{EDGE[k]}", fontsize=16];'); g.append(f't -- {hn} [color="{EDGE[k]}", penwidth=2];')
        for j,s in enumerate(v):
            n=f's{i}{j}'; g.append(f'{n} [label="{w(s,22)}", fillcolor="white", color="{EDGE[k]}", fontsize=14];'); g.append(f'{hn} -- {n} [color="{EDGE[k]}"];')
    g.append('}'); render(f'm4_{idx}','\n'.join(g))
