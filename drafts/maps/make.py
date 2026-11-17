from common import *
# MAP 1 overview
lenses=[('A','Люди',['История повседневности','Биографии людей и компаний']),
('B','Объекты',['«Биография» стройки','Передача технологий и знаний']),
('C','Место',['Региональная история','Карта проектов (ГИС)']),
('D','Идеи и память',['Историческая память','Язык официальных документов']),
('E','Мир',['Холодная война и Африканский Рог','Сравнение с другими странами','Взгляд эфиопской стороны']),
('F','Цифры',['Количественная история','История долга'])]
g=['graph G { layout=twopi; ranksep=1.45; overlap=false; splines=true; root=center;',
 'node [fontname="DejaVu Sans", fontsize=16, shape=box, style="rounded,filled", penwidth=1.4];',
 'center [label="%s", shape=ellipse, fillcolor="#FFFFFF", fontsize=16, penwidth=2.2];'%w('Китайское экономическое присутствие в Эфиопии 1970–2025',22)]
for k,name,apps in lenses:
    g.append(f'{k} [label="{name}", fillcolor="{EDGE[k]}", fontcolor="white", fontsize=15];')
    g.append(f'center -- {k} [color="{EDGE[k]}", penwidth=2.5];')
    for i,a in enumerate(apps):
        n=f'{k}{i}'
        g.append(f'{n} [label="{w(a,16)}", fillcolor="{COL[k]}", color="{EDGE[k]}"];')
        g.append(f'{k} -- {n} [color="{EDGE[k]}", penwidth=1.6];')
g.append('}')
render('map0_overview','\n'.join(g))

def detail(fname,k,title,items):
    g=['graph G { layout=twopi; ranksep=1.7; overlap=false; splines=true; root=t;',
       'node [fontname="DejaVu Sans", fontsize=12, shape=box, style="rounded,filled", penwidth=1.3];',
       f't [label="{w(title,18)}", shape=ellipse, fillcolor="{EDGE[k]}", fontcolor="white", fontsize=15];']
    for i,(head,subs) in enumerate(items):
        h=f'h{i}'
        g.append(f'{h} [label="{w(head,16)}", fillcolor="{COL[k]}", color="{EDGE[k]}", fontsize=13];')
        g.append(f't -- {h} [color="{EDGE[k]}", penwidth=2];')
        for j,sb in enumerate(subs):
            n=f's{i}_{j}'
            g.append(f'{n} [label="{w(sb,20)}", fillcolor="white", color="{EDGE[k]}", fontsize=11];')
            g.append(f'{h} -- {n} [color="{EDGE[k]}"];')
    g.append('}')
    render(fname,'\n'.join(g))

detail('map1_people','A','Люди',[
 ('История повседневности',['Как жили китайские бригады','Кого и как учили','Отношения на стройке','Источники: мемуары, интервью, Дриссен 2019']),
 ('Биографии людей и компаний',['Менгисту, Мелес, Абий','Послы и министры','CRBC, CCCC, ZTE, Huawei','Источники: справочники, пресса, сайты компаний'])])
detail('map2_objects','B','Объекты',[
 ('«Биография» стройки',['Идея → договор → стройка','Сдача и ремонт','Что стало с объектом','Пример: дорога Ворета – Велдия']),
 ('Передача технологий',['Обучение рабочих','Китайские стандарты','Кто эксплуатирует','Пример: ж/д Аддис-Абеба – Джибути'])])
detail('map3_place','C','Место',[
 ('Региональная история',['Волло и голод 1970-х','Тигре и война 2020–2022','Дукем и промзона','Что изменилось на месте']),
 ('Карта проектов (ГИС)',['Где строили в 1970-е','Где строят сейчас','Центр и окраины','Источник: координаты AidData'])])
detail('map4_memory','D','Идеи и память',[
 ('Историческая память',['Юбилей 2020','Речи лидеров','Здание Африканского союза','Кто что помнит и забывает']),
 ('Язык документов',['«Восемь принципов» 1964','«Всепогодное партнёрство» 2023','Слова и дела','Образ Китая в эфиопской прессе'])])
detail('map5_world','E','Мир',[
 ('Холодная война и Рог',['СССР, США, Китай','Эфиопия против Сомали','Эритрея','Источники: ЦРУ, архив Вильсон-центра']),
 ('Сравнение',['Эфиопия и Кения','ТАЗАРА в Танзании','Китай и СССР в Эфиопии']),
 ('Взгляд Эфиопии',['Эфиопские архивы','Пресса на амхарском','Планы развития','Кто выбирал объекты'])])
detail('map6_numbers','F','Цифры',[
 ('Количественная история',['Объёмы по годам','Группы займов','Сеть подрядчиков','Источник: AidData']),
 ('История долга',['Займ → долг → списание','Списания 2001 и 2007','Кризис после 2018','Реструктуризация 2025'])])

# MAP 7: how to combine in current article
g=['digraph G { rankdir=LR; nodesep=0.35; ranksep=0.6;',
 'node [fontname="DejaVu Sans", fontsize=12, shape=box, style="rounded,filled", penwidth=1.3];',
 'base [label="%s", fillcolor="#FFFFFF", penwidth=2];'%w('Основа статьи: этапы и 4 признака (кто кредитует, условия, отрасли, кто строит)',26)]
secs=[('s1','1970–1991',[('C','Голод в Волло (уже есть)'),('B','Судьба первых водопроводов'),('A','Врач Мэй Гэннянь')]),
('s2','1991–2005',[('E','Взгляд Эфиопии: кто выбирал'),('F','Списание долга 2001')]),
('s3','2006–2012',[('A','Компании: ZTE и Huawei'),('D','Здание Африканского союза')]),
('s4','2013–2017',[('B','«Биография» ж/д на Джибути'),('C','Промзона в Дукеме')]),
('s5','2018–2025',[('C','Тигре и стройки в войну'),('D','Юбилей 2020 без памяти'),('F','Реструктуризация')])]
for sid,name,adds in secs:
    g.append(f'{sid} [label="{name}", fillcolor="#DDE3EA", fontsize=13];')
    g.append(f'base -> {sid} [color="#6B7380"];')
    for i,(k,a) in enumerate(adds):
        n=f'{sid}_{i}'
        g.append(f'{n} [label="{w(a,22)}", fillcolor="{COL[k]}", color="{EDGE[k]}"];')
        g.append(f'{sid} -> {n} [color="{EDGE[k]}"];')
g.append('}')
render('map7_plan','\n'.join(g),'dot')
