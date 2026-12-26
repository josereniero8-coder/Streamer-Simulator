// ===== DATOS DEL JUEGO =====
// Cada categoría: g=grupo, n=nombre, t=niveles [nombre, precio, detalle], más estadísticas por nivel.
const C={
cpu:{g:'pc',n:'Procesador',t:[['Integra Duo usado',0,'2 núcleos cansados'],['Axion Zeron 5',130,'6 núcleos, gasta poco'],['Axion Zeron 7',360,'8 núcleos, gasta poco'],['Axion Zeron 9',850,'16 núcleos, gasta poco'],['Axion Zeron Max',2100,'32 núcleos']],perf:[20,45,80,130,200],w:[45,65,95,125,170],gen:[1,1,2,2,3]},
gpu:{g:'pc',n:'Gráfica',t:[['Gráfica integrada',0,'Hace lo que puede'],['Nexira NX 16',190,'4 GB, 1 ventilador'],['Nexira NX 36',480,'12 GB. Codifica el directo'],['Nexira NX 48',1150,'16 GB. Codifica el directo'],['Nexira NX 59',2900,'32 GB. Codifica el directo']],perf:[15,40,80,140,230],w:[40,115,180,285,420]},
ram:{g:'pc',n:'Memoria RAM',t:[['8 GB genérica',0,'1 módulo'],['Kingsley Blaze 16 GB',75,'2 módulos'],['Armada Vector 32 GB',210,'2 módulos con luz'],['Armada Regent 64 GB',520,'4 módulos con luz']],gb:[8,16,32,64],gen:[1,1,2,3]},
mobo:{g:'pc',n:'Placa base',t:[['Asterion Base A3',0,'Generación 1'],['Asterion Force B6',150,'Generación 2'],['Asterion Titan X8',430,'Generación 3']],gen:[1,2,3]},
ssd:{g:'pc',n:'Disco',t:[['HDD Seaport 500 GB',0,'Caben 2 juegos'],['SSD Solaris S8, 1 TB',80,'Caben 4 juegos'],['NVMe Westland 2 TB',190,'Caben 6 juegos'],['NVMe Solaris S9 Pro 4 TB',420,'Caben todos']],cap:[2,4,6,99]},
psu:{g:'pc',n:'Fuente',t:[['Fuente sin marca 300 W',0,'Sin certificar'],['Evora 500 W',70,'Certificación bronce'],['Armada PM 750 W',160,'Certificación oro'],['Sonata 1000 W',340,'Certificación platino']],w:[300,500,750,1000]},
cool:{g:'pc',n:'Refrigeración',t:[['Ventilador de fábrica',0,'Ruidoso'],['Cryomax 232',60,'Torre con 1 ventilador'],['Nordlys B17',150,'Doble torre, muy silencioso'],['Hydra 360',390,'Radiador triple y pantalla']],cap:[70,130,220,330]},
case:{g:'pc',n:'Gabinete',t:[['Gabinete beige',0,'Sin tapa lateral'],['Zentra E5',90,'Más flujo de aire'],['Armada Air Blanco',230,'3 ventiladores RGB'],['Linear O1',560,'Vidrio total y RGB']],air:[.9,1.1,1.25,1.4]},
mon:{g:'per',n:'Monitor',t:[['Monitor de tubo 19"',0,'60 Hz'],['Asterion View 24"',140,'100 Hz'],['Lumen Ultra 27"',380,'165 Hz'],['Solaris Orbit 34"',820,'Curvo, 175 Hz'],['Orbit 34" + vertical',1500,'Chat siempre a la vista']],fx:'Más hype en cada jugada'},
kb:{g:'per',n:'Teclado',t:[['Teclado de oficina',0,'Membrana'],['Drakon D51',70,'Mecánico compacto'],['Armada P77 RGB',170,'Mecánico completo'],['Keystone L1',390,'Aluminio, con perilla']],fx:'Jugadas más seguidas'},
mouse:{g:'per',n:'Mouse',t:[['Mouse de oficina',0,'800 DPI'],['Lumitech L20',45,'8000 DPI'],['Raptor Venom V3',110,'30 000 DPI'],['Lumitech Aero',260,'60 gramos, inalámbrico']],fx:'Zona de acierto más grande'},
head:{g:'per',n:'Audífonos',t:[['Audífonos sueltos',0,'Se oye regular'],['Hyperion Cirrus',60,'Los clásicos rojos'],['Raptor Neko',160,'Con orejas y luz'],['Beyhaus Studio 99',380,'Abiertos, de estudio']],fx:'Detecta trolls en el chat'},
mic:{g:'per',n:'Micrófono',t:[['Mic del audífono',0,'Suena a lata'],['Boreal Polar',85,'USB, el clásico de escritorio'],['Hyperion Quadra',240,'USB, con luz roja'],['Shaw SV7',620,'Dinámico, estándar en podcasts']],fx:'Calidad de audio'},
cam:{g:'per',n:'Cámara',t:[['Webcam 480p',0,'Muy pixelada'],['Lumitech C92',90,'Full HD'],['Elaris Face 4K',260,'4K, enfoque rápido'],['Sonex S7',980,'Sin espejo, fondo desenfocado']],fx:'Calidad de video'},
light:{g:'per',n:'Iluminación',t:[['Sin luz',0,'Solo la lámpara'],['Aro Newell 10"',55,'Clásico'],['Elaris Panel',190,'Panel de luz suave'],['Dos Elaris Panel',430,'Luz de estudio']],fx:'Calidad de video'},
deck:{g:'per',n:'Panel de atajos',t:[['Sin panel',0,'Usas el teclado'],['Elaris Deck Mini',95,'6 botones. Desbloquea sorteos'],['Elaris Deck',210,'15 botones. Sorteos más potentes']],fx:'Desbloquea la acción Sorteo'},
net:{g:'per',n:'Internet',t:[['Wifi del vecino',0,'5 Mbps de subida'],['TeraLink 100',60,'20 Mbps de subida'],['TeraLink Pro 500',180,'100 Mbps de subida'],['Asterion Storm 1000',400,'Sin cortes']],fx:'Menos cortes y mejor imagen'},
chair:{g:'room',n:'Silla',t:[['Silla de plástico',0,'Duele la espalda'],['Nordika Marcus',95,'De oficina, con ruedas'],['Vantage T1',260,'Gamer reclinable'],['Meyer Aero',750,'Malla y soporte lumbar']],fx:'Gastas menos energía'},
desk:{g:'room',n:'Escritorio',t:[['Mesa plegable',0,'Se tambalea'],['Nordika Pino',120,'Firme'],['Escritorio en L negro',330,'Con borde RGB'],['FlexLine Nogal',780,'Altura regulable']],fx:'Ambiente'},
led:{g:'room',n:'Tiras LED',t:[['Sin LED',0,''],['Tira LED',35,'Detrás del escritorio'],['LED en todo el cuarto',120,'Techo y escritorio']],fx:'Ambiente'},
neon:{g:'room',n:'Letrero',t:[['Pared vacía',0,''],['Rayo de neón',80,''],['Letrero LIVE',220,'']],fx:'Ambiente'},
wall:{g:'room',n:'Pared',t:[['Sin decorar',0,''],['Pósters',30,'3 pósters'],['Pósters y repisa',130,'Con figuras'],['Panel acústico',340,'Mejora el audio']],fx:'Ambiente y audio'},
rug:{g:'room',n:'Alfombra',t:[['Sin alfombra',0,''],['Alfombra redonda',40,''],['Alfombra felpuda',150,'']],fx:'Ambiente'},
plant:{g:'room',n:'Plantas',t:[['Sin plantas',0,''],['Suculenta y monstera',35,''],['Rincón verde',120,'']],fx:'Ambiente y ánimo'},
pet:{g:'room',n:'Mascota',t:[['Sin mascota',0,''],['Gato Píxel',180,'El chat pregunta por él'],['Gato y torre rascadora',420,'Vive como un rey']],fx:'Ánimo y visitas del chat'},
home:{g:'room',n:'Vivienda',t:[['Cuarto prestado',0,'Sin renta'],['Monoambiente',900,'$150 por semana'],['Departamento',6500,'$600 por semana'],['Loft en el centro',45000,'$2500 por semana'],['Mansión de creadores',900000,'$9000 por semana']],rent:[0,150,600,2500,9000],fx:'Más alcance del canal'}};
const GAMES=[
{id:'chat',n:'Solo charlando',p:0,c:1,g:1,r:4,d:'Tú, la cámara y el chat'},
{id:'bloque',n:'Bloquelandia',p:0,c:15,g:12,r:8,d:'Construcción'},
{id:'titan',n:'Liga de Titanes',p:0,c:22,g:18,r:8,d:'Estrategia 5 contra 5'},
{id:'kart',n:'Kart Caos',p:25,c:25,g:26,r:8,d:'Carreras'},
{id:'royal',n:'Última Isla',p:0,c:40,g:36,r:16,d:'Batalla de 100'},
{id:'atico',n:'El Ático',p:30,c:35,g:48,r:16,d:'Terror'},
{id:'ceniza',n:'Reino de Ceniza',p:60,c:65,g:78,r:16,d:'Rol muy difícil'},
{id:'neo',n:'Avenida 2099',p:70,c:105,g:135,r:32,d:'Mundo abierto exigente'}];
const GOALS=[['Llega a 100 seguidores',s=>s.fol,100,80],['Mejora 3 piezas de la PC',s=>PCS.filter(k=>s.T[k]).length,3,120],['Gana un torneo',s=>s.st.cups,1,200],['Llega a 1000 seguidores',s=>s.fol,1000,250],['Consigue 25 suscriptores',s=>s.subs,25,200],['Contrata a alguien para tu equipo',s=>Object.values(s.staff).some(v=>v)?1:0,1,300],['Múdate a un lugar propio',s=>s.T.home,1,400],['Llega a 10 000 seguidores',s=>s.fol,1e4,1200],['Juega Avenida 2099 a 60 FPS',s=>fps(GAMES[7])>=60&&s.st.neo?1:0,1,1500],['Lanza tu línea de ropa',s=>s.brand,2,2500],['Reúne 5000 espectadores',s=>s.st.best,5000,4000],['Llega a 100 000 seguidores',s=>s.fol,1e5,9000],['Gana el Mundial de Creadores',s=>s.tro.some(t=>t.n==='Mundial de Creadores')?1:0,1,30000],['Llega a un millón de seguidores',s=>s.fol,1e6,60000],['Abre tu estudio de videojuegos',s=>s.brand,5,250000],['Llega a 10 millones de seguidores',s=>s.fol,1e7,400000]];
const PCS=['cpu','gpu','ram','mobo','ssd','psu','cool','case'];
const GR={pc:'PC',per:'Periféricos',room:'Cuarto',games:'Juegos'};
const CH={
who:['luna_pix','elTioBeto','sr_tostada','nachoZ','marmota99','kiwi_ok','DonLag','vale.exe','panConQueso','ninjaDeSofá','ro_ro','Astro_Mel','pepeSinP','gatoGris','ZorroLento','mika.mp4','tamal_veloz','unaTalAna','bitBruno','capitanSiesta'],
ok:['JAJAJA','qué buena','hola a todos','vamos que se puede','primera vez aquí, me gusta','GG','eso estuvo cerca','saludos desde el bus','yo hubiera corrido','clip, clip, clip','qué cómodo este canal','subí el volumen','modo pro activado','se viene remontada','me quedo un rato','nooo jajaja','ese movimiento, uf'],
q:['¿qué PC usas?','¿cuánto llevas transmitiendo?','¿me saludas?','¿qué juego sigue mañana?','¿qué micrófono es ese?','¿algún consejo para empezar?','¿cuál es tu juego favorito?','¿a qué hora transmites?','¿jugamos juntos un día?'],
tr:['qué aburrido, me voy','apaga eso ya','SEGUIDORES GRATIS EN MI PERFIL','mi abuela juega mejor','spam spam spam spam','das pena jugando','este canal no sirve','VENDO CUENTAS BARATAS'],
rep:['¡Gracias por preguntar!','¡Un saludo enorme!','Te cuento…','¡Buena pregunta!'],
don:['para la pizza','sigue así','cómprate un mic','por esa jugada','te lo ganaste','para el gato']};
const LOOK={skin:['#f3c7a0','#d99b6c','#a86a42','#6d4128','#ffdcc4'],hair:['#2b1a14','#7a3f1d','#e0a83c','#e8392e','#1f8f94','#8b5cf6'],hood:['#e8392e','#0f6f73','#ffc53d','#24344d','#f2f0ea','#3f8f4e'],style:['Corto','Largo','Moño','Gorra','Rizado','Coleta','Rapado','Flequillo']};
// Marca rival en el mismo nivel: [nombre, precio, detalle]. En cpu y gpu cambian rendimiento (perf) y consumo (w).
const ALT={
cpu:{t:[0,['Integra C5',140,'10 núcleos. Más FPS, más calor'],['Integra C7',390,'16 núcleos. Más FPS, más calor'],['Integra C9',900,'24 núcleos. Más FPS, más calor']],perf:[0,49,87,142],w:[0,90,130,180]},
gpu:{t:[0,['Axion Vortex 65',165,'4 GB. Más barata'],['Axion Vortex 76',400,'8 GB. Más FPS por tu dinero'],['Axion Vortex 79',980,'20 GB. Codifica el directo'],['Axion Vortex 97',2350,'24 GB. Codifica el directo']],perf:[0,44,87,150,240],w:[0,125,205,320,440]},
kb:{t:[0,['Lumitech L21',65,'Silencioso, con luz'],['Raptor Onyx V4',180,'Teclas ruidosas, luz verde'],['Wolter 60 HE',370,'Teclas magnéticas']]},
mouse:{t:[0,['Drakon R9',40,'10 000 DPI'],['Lumitech L50',115,'11 botones y pesas'],['Raptor Swift V3',270,'54 gramos, inalámbrico']]},
head:{t:[0,['Lumitech L43',65,'Livianos y azules'],['SteelCore Nébula',175,'Inalámbricos'],['Audiotek T55',360,'Cerrados, de estudio']]},
mic:{t:[0,['Fiora K6',70,'USB, pequeño y rendidor'],['Ridge RD1',255,'Condensador con brazo'],['Electra RV2',640,'Dinámico, estándar en radio']]},
cam:{t:[0,['Raptor Halo',95,'Full HD con aro de luz'],['Obsera Mini',280,'4K, te sigue al moverte'],['Canter C5',1050,'Sin espejo, colores cálidos']]}};
// Ropa y accesorios: [nombre, precio]. Lo comprado queda en el armario.
const WEAR={top:{n:'Ropa',t:[['Sudadera',0],['Camiseta',25],['Chaqueta universitaria',140],['Camisa de cuadros',60],['Camiseta de equipo',180],['Traje',650]]},gl:{n:'Lentes',t:[['Sin lentes',0],['Redondos dorados',45],['De pasta negra',35],['De sol',90],['Visor de neón',420]]},ne:{n:'Cuello',t:[['Nada',0],['Cadena de oro',900],['Bufanda',30],['Pañuelo rojo',25]]},bd:{n:'Barba',t:[['Sin barba',0],['Barba corta',0],['Bigote',0]]}};
