const fs=require('fs');
const {Document,Packer,Paragraph,TextRun,ImageRun,AlignmentType}=require('docx');
const F="Times New Roman",SZ=28;
const P=(t,k)=>new Paragraph({alignment:AlignmentType.JUSTIFIED,keepNext:!!k,spacing:{line:360,after:120},indent:{firstLine:709},children:[new TextRun({text:t,font:F,size:SZ})]});
const H=t=>new Paragraph({alignment:AlignmentType.CENTER,keepNext:true,spacing:{before:240,after:120},children:[new TextRun({text:t,bold:true,font:F,size:SZ})]});
function IMG(f,w){const b=fs.readFileSync(f);const W=b.readUInt32BE(16),Hh=b.readUInt32BE(20);return new Paragraph({alignment:AlignmentType.CENTER,keepNext:true,children:[new ImageRun({type:'png',data:b,transformation:{width:w,height:Math.round(Hh*w/W)}})]});}
const CAP=t=>new Paragraph({alignment:AlignmentType.CENTER,spacing:{after:160},children:[new TextRun({text:t,italics:true,font:F,size:24})]});
const c=[H('Альтернативные подходы к изучению темы')];
const L=[
['Объекты','m4_0.png',[
'Можно изучать не займы в целом, а историю одного-двух конкретных объектов – от договора до сегодняшнего дня. Например, дорога Ворета – Велдия: кредит на неё выделили в 1971 г., строить начали в 1975 г., а эфиопской стороне дорогу передали в 1983 г. Дальше можно выяснить, что с ней стало потом. Второй пример – железная дорога Аддис-Абеба – Джибути, построенная в 2010-е гг. на кредит Эксимбанка.',
'Источники для этого у меня частично есть: справочник В. Бартке, диссертация Ван Сяогуана, сообщения прессы о сдаче объектов. На одном объекте хорошо видно, кто давал деньги, кто строил и что в итоге получилось.']],
['Место','m4_1.png',[
'Можно посмотреть, где именно в Эфиопии строил Китай и что это значило для конкретного района. Первые объекты 1970-х гг. оказались в Волло – провинции, где в 1972–1974 гг. был голод. Позже китайские стройки появились в Тигре (железная дорога Велдия – Мэкэле, остановленная в 2020 г. из-за войны) и в Дукеме, где работает Восточная промышленная зона.',
'Источниками могут быть работы о голоде (Miller, Holt 1975; Kidane 1990), местная пресса и работы о промзоне. По координатам проектов из AidData можно сделать карту и проверить, смещались ли китайские стройки из провинции к столице и коридору на Джибути. Этот подход ближе всего к моему направлению – исторической регионалистике.']],
['Люди','m4_2.png',[
'Можно сделать главными героями тех, кто строил и учился: китайских рабочих и врачей, эфиопских рабочих и учеников. Например, в 1970-е гг. на дороге Ворета – Велдия каждый китайский механик обучал одного-двух эфиопских рабочих, а первую китайскую медицинскую бригаду возглавлял врач Мэй Гэннянь, погибший в Эфиопии в 1975 г.',
'Источники здесь – мемуары, пресса и книга М. Дриссен о китайских дорожниках в Эфиопии (2019). Сложность в том, что воспоминаний о 1970-х гг. мало, а для современных строек нужны интервью.']]];
L.forEach(([n,img,ps],i)=>{c.push(H(`Линза «${n}»`));c.push(IMG(img,390));c.push(CAP(`Рис. ${i+1}. Линза «${n}»`));ps.forEach(t=>c.push(P(t)));});
const doc=new Document({styles:{default:{document:{run:{font:F,size:SZ}}}},sections:[{properties:{page:{size:{width:11906,height:16838},margin:{top:1134,bottom:1134,left:1701,right:850}}},children:c}]});
Packer.toBuffer(doc).then(b=>fs.writeFileSync(process.argv[2],b));
