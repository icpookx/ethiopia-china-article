const fs=require('fs');
const {Document,Packer,Paragraph,TextRun,ImageRun,HeadingLevel,AlignmentType,Table,TableRow,TableCell,WidthType,ShadingType,BorderStyle,LevelFormat,PageBreak}=require('docx');
const F="Times New Roman", SZ=28;
const P=(t,o={})=>new Paragraph({alignment:o.center?AlignmentType.CENTER:AlignmentType.JUSTIFIED,spacing:{line:360,after:o.after??120},indent:o.noindent?undefined:{firstLine:709},children:runs(t,o)});
function runs(t,o={}){ // **bold** support
  const out=[];t.split(/(\*\*[^*]+\*\*)/).forEach(seg=>{if(!seg)return;const b=seg.startsWith('**');out.push(new TextRun({text:b?seg.slice(2,-2):seg,bold:b||o.bold,italics:o.italic,font:F,size:o.size||SZ}));});return out;}
const H1=t=>new Paragraph({heading:HeadingLevel.HEADING_1,alignment:AlignmentType.CENTER,spacing:{before:240,after:160},keepNext:true,children:[new TextRun({text:t,bold:true,font:F,size:30})]});
const H2=t=>new Paragraph({heading:HeadingLevel.HEADING_2,spacing:{before:200,after:100},keepNext:true,children:[new TextRun({text:t,bold:true,font:F,size:28})]});
const B=(t)=>new Paragraph({numbering:{reference:'bul',level:0},alignment:AlignmentType.LEFT,spacing:{line:300,after:60},children:runs(t)});
function IMG(file,wpx){const {execSync}=require('child_process');const dim=execSync(`python3 -c "import struct;f=open('${file}','rb');f.read(16);w,h=struct.unpack('>II',f.read(8));print(w,h)"`).toString().trim().split(' ').map(Number);
  const w=wpx,h=Math.round(dim[1]*w/dim[0]);return new Paragraph({alignment:AlignmentType.CENTER,spacing:{after:80},children:[new ImageRun({type:'png',data:fs.readFileSync(file),transformation:{width:w,height:h}})]});}
const CAP=t=>new Paragraph({alignment:AlignmentType.CENTER,spacing:{after:200},children:[new TextRun({text:t,italics:true,font:F,size:24})]});
function approach(a){return [H2(a.name),
  B('**Суть.** '+a.what), B('**Главный вопрос.** '+a.q), B('**Источники.** '+a.src), B('**Как работать.** '+a.how), B('**Что даст статье.** '+a.gain), B('**Трудности.** '+a.hard)];}
const border={style:BorderStyle.SINGLE,size:4,color:'999999'};
function table(rows,widths){return new Table({width:{size:widths.reduce((a,b)=>a+b),type:WidthType.DXA},columnWidths:widths,rows:rows.map((r,i)=>new TableRow({tableHeader:i===0,children:r.map((c,j)=>new TableCell({width:{size:widths[j],type:WidthType.DXA},borders:{top:border,bottom:border,left:border,right:border},shading:i===0?{type:ShadingType.CLEAR,fill:'DDE3EA',color:'auto'}:undefined,margins:{top:60,bottom:60,left:80,right:80},children:[new Paragraph({children:[new TextRun({text:c,bold:i===0,font:F,size:22})]})]}))}))});}

const lenses=JSON.parse(fs.readFileSync('/home/claude/maps/content.json','utf8'));
const ch=[];
ch.push(new Paragraph({alignment:AlignmentType.CENTER,spacing:{after:120},children:[new TextRun({text:'КАК ЕЩЁ МОЖНО ИЗУЧИТЬ ТЕМУ',bold:true,font:F,size:32})]}));
ch.push(new Paragraph({alignment:AlignmentType.CENTER,spacing:{after:240},children:[new TextRun({text:'Альтернативные методологические подходы к теме «Эволюция китайского экономического присутствия в Эфиопии (1970–2025 гг.)»: интеллектуальные карты',italics:true,font:F,size:26})]}));
lenses.intro.forEach(t=>ch.push(P(t)));
ch.push(H1('1. Общая карта: шесть «линз»'));
lenses.overview.forEach(t=>ch.push(P(t)));
ch.push(IMG('/home/claude/maps/map0_overview.png',600));ch.push(CAP('Карта 1. Шесть линз, через которые можно посмотреть на тему'));
let n=2;
lenses.lenses.forEach((L,i)=>{ch.push(new Paragraph({children:[new PageBreak()]}));ch.push(H1(`${i+2}. Линза «${L.name}»`));ch.push(P(L.lead));ch.push(IMG(L.map,L.w||520));ch.push(CAP(`Карта ${i+2}. ${L.cap}`));L.approaches.forEach(a=>approach(a).forEach(x=>ch.push(x)));});
ch.push(new Paragraph({children:[new PageBreak()]}));
ch.push(H1('8. Сравнение подходов'));ch.push(P(lenses.tableLead));
ch.push(table(lenses.table,[2600,1400,1900,1500,2100]));
ch.push(P(lenses.tableNote,{after:200}));
ch.push(new Paragraph({children:[new PageBreak()]}));
ch.push(H1('9. Как встроить подходы в нынешнюю статью'));lenses.planLead.forEach(t=>ch.push(P(t)));
ch.push(IMG('/home/claude/maps/map7_plan.png',470));ch.push(CAP('Карта 8. Что можно добавить в каждый раздел статьи'));
lenses.planAfter.forEach(t=>ch.push(P(t)));
ch.push(H1('10. Три пути на будущее'));lenses.paths.forEach(p=>{ch.push(H2(p.h));ch.push(P(p.t));});
ch.push(H1('11. Работы-ориентиры'));ch.push(P(lenses.refsLead));
lenses.refs.forEach(r=>ch.push(new Paragraph({numbering:{reference:'num',level:0},alignment:AlignmentType.LEFT,spacing:{line:300,after:60},children:runs(r)})));
const doc=new Document({styles:{default:{document:{run:{font:F,size:SZ}}}},numbering:{config:[{reference:'bul',levels:[{level:0,format:LevelFormat.BULLET,text:'•',alignment:AlignmentType.LEFT,style:{paragraph:{indent:{left:540,hanging:300}}}}]},{reference:'num',levels:[{level:0,format:LevelFormat.DECIMAL,text:'%1.',alignment:AlignmentType.LEFT,style:{paragraph:{indent:{left:540,hanging:360}}}}]}]},
sections:[{properties:{page:{size:{width:11906,height:16838},margin:{top:1134,bottom:1134,left:1701,right:850}}},children:ch}]});
Packer.toBuffer(doc).then(b=>fs.writeFileSync(process.argv[2],b));
