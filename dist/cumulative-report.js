import{surface,rect,text,lines,pageHeader,footer,track}from'./mobile-report.js';
import{activityRows}from'./event-report.js';
import{sortRows}from'./presentation.js';
const W=1080,H=1920,P=66,ink='#202b3a',muted='#71808b';
export function cumulativePages(r,{demo=false,details=false}={}){
 if(!r.count)throw Error('No hay partidos finalizados para este equipo y fecha.');
 const draw=[];
 draw.push(c=>{
  rect(c,0,0,W,H,'#202c3a');text(c,'TimeControl',P,154,94,'#9af2bf',true);text(c,'por rkoud',P,244,50,'#eef3f4');
  text(c,'INFORME ACUMULADO',P,760,40,'#9af2bf',true);lines(c,'Cada partido cuenta.',P,920,100,'#fff',W-2*P,126,3);
  lines(c,r.scope,P,1320,56,'#fff',W-2*P,70,2);text(c,'Hasta '+r.until,P,1530,42,'#9af2bf',true);
  text(c,r.count+' partidos finalizados · '+r.rows.length+' jugadores',P,1635,33,'#c7d2d8');
  text(c,demo?'DATOS FICTICIOS DE DEMOSTRACIÓN':'Historial de participación',P,1810,29,'#b9c9cf');
 });
 draw.push(c=>{
  text(c,'Todo lo jugado, de un vistazo',P,206,50,ink,true);text(c,'Minutos acumulados de los jugadores',P,340,34,muted);
  text(c,Math.round(r.total/60)+' min',P,488,124,ink,true);
  [[r.count,'Partidos finalizados'],[r.rows.length,'Jugadores convocados'],[r.teams,'Equipos incluidos']].forEach(([v,label],i)=>{const y=625+i*172;rect(c,P,y,W-2*P,143,'#fff',18);text(c,label,P+28,y+54,32,muted,false,690);text(c,v,P+28,y+112,52,ink,true);});
  text(c,'Desde '+r.from+' hasta '+r.until,P,1240,32,'#138257',true);
  lines(c,'Se suman los segundos reales antes de redondear. El descanso queda excluido.',P,1350,32,muted,W-2*P,47,3);
  lines(c,'El porcentaje usa los partidos en que cada jugador estuvo convocado.',P,1530,32,muted,W-2*P,47,3);
 });
 for(let start=0;start<r.rows.length;start+=5){const batch=r.rows.slice(start,start+5);draw.push(c=>{
  text(c,'Minutos por jugador',P,196,54,ink,true);text(c,r.scope+' · Hasta '+r.until,P,263,31,muted);
  batch.forEach((p,i)=>{const y=330+i*280;rect(c,P,y,W-2*P,255,'#fff',19);text(c,p.name,P+28,y+58,41,ink,true,650);text(c,Math.round(p.total/60)+' min',W-P-260,y+58,38,'#138257',true,235);text(c,p.teams,P+28,y+111,29,muted,false,W-2*P-56);text(c,p.appearances+' convocatorias · '+p.played+' con participación',P+28,y+167,29,muted);text(c,p.percent+'% del tiempo disponible',P+28,y+218,29,'#138257',true);});
 });}
 for(let start=0;start<r.entries.length;start+=5){const batch=r.entries.slice(start,start+5);draw.push(c=>{
  text(c,'Partidos incluidos',P,196,54,ink,true);text(c,'Liga y amistosos · Orden cronológico',P,263,31,muted);
  batch.forEach((e,i)=>{const y=330+i*280;rect(c,P,y,W-2*P,255,'#fff',19);text(c,e.match.date,P+28,y+46,29,'#138257',true);lines(c,e.label,P+28,y+101,36,ink,W-2*P-56,44,2);text(c,e.detail,P+28,y+195,27,muted);text(c,Math.round(e.result.duration/60)+' min de juego · Fútbol '+e.match.format,P+28,y+233,26,muted);});
 });}
 if(details)for(const e of r.entries){
  const rows=sortRows(e.result.rows,e.match.reportSort),activities=activityRows(e.match);
  for(let start=0;start<rows.length;start+=5){const batch=rows.slice(start,start+5);draw.push(c=>{
   lines(c,e.label,P,193,44,ink,W-2*P,52,2);text(c,e.match.date+' · '+e.detail,P,313,27,muted);
   batch.forEach((p,i)=>{const y=375+i*264;rect(c,P,y,W-2*P,242,'#fff',19);text(c,(p.number||'—')+'  '+p.name,P+28,y+57,40,ink,true,650);text(c,Math.round(p.total/60)+' min',W-P-260,y+57,37,'#138257',true,235);text(c,p.percent+'% del partido',P+28,y+109,29,muted);const gap=25,width=(W-2*P-56-gap*(e.match.periods.length-1))/e.match.periods.length;for(let pi=0;pi<e.match.periods.length;pi++)track(c,e.match,p,pi,P+28+pi*(width+gap),y+160,width);});
  });}
  for(let start=0;start<activities.length;start+=3){const batch=activities.slice(start,start+3);draw.push(c=>{
   lines(c,e.label,P,193,42,ink,W-2*P,51,2);text(c,e.match.date+' · Formaciones y eventos',P,313,29,muted);
   batch.forEach((event,i)=>{const y=375+i*450;rect(c,P,y,W-2*P,425,'#fff',19);lines(c,event.title,P+28,y+58,38,ink,W-2*P-56,48,2);text(c,event.time,P+28,y+151,28,'#138257',true);lines(c,event.text,P+28,y+214,30,muted,W-2*P-56,46,4);});
  });}
 }
 // Render one page at a time during download, so a season does not retain
 // hundreds of full-resolution canvases in memory.
 const total=draw.length,pages=draw.map((render,i)=>()=>{const {cv,c}=surface();if(i)pageHeader(c,'Informe acumulado',i+1,total);render(c);if(i)footer(c,r.scope+' · Hasta '+r.until+' · '+(i+1)+' / '+total,demo);return cv;});
 return{pages,title:r.title,base:r.base};
}
export async function cumulativeImage(report){
 const height=H*report.pages.length;
 if(height>30000)throw Error('El informe es demasiado largo para una sola imagen. Descarga el PDF móvil o las imágenes 9:16 en ZIP.');
 const cv=document.createElement('canvas');cv.width=W;cv.height=height;const c=cv.getContext('2d');if(!c)throw Error('No se pudo crear la imagen. Usa el PDF móvil.');
 for(let i=0;i<report.pages.length;i++){const page=report.pages[i]();c.drawImage(page,0,i*H);page.width=0;page.height=0;}
 const blob=await new Promise(resolve=>cv.toBlob(resolve,'image/png'));cv.width=0;cv.height=0;if(!blob)throw Error('No se pudo generar la imagen. Usa el PDF móvil.');
 return{blob,name:report.base+'.png'};
}
