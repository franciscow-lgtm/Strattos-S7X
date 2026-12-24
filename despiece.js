// Despiece: nombre de cada pieza y cuánto se aleja de su lugar al desarmar.
// Desplazamientos en mm: [adelante, izquierda, arriba]. La transmisión está al lado derecho (izquierda negativa).
const rad=a=>a*Math.PI/180, por=(v,k)=>v.map(x=>x*k), mas=(...v)=>v.reduce((a,b)=>a.map((x,i)=>x+b[i]));
const DIR=[-Math.cos(rad(71.5)),0,Math.sin(rad(71.5))], TIJA=[-.2133,0,.977], POT=[Math.cos(rad(11)),0,Math.sin(rad(11))];

// Conjuntos que giran: se mueven enteros y sus piezas solo se separan a lo largo del eje
export const GRUPOS={FrontWheel:[430,0,0],RearWheel:[-470,0,0],Cassette:[0,0,0],Crank:[0,0,0],Chain:[40,-170,-330],PulleyG:[-338,-300,-268],PulleyT:[-338,-300,-268],Steer:[0,0,0]};
const RD=[-340,-300,-210], FD=[-150,-190,70], CT=[30,0,250], CD=[-150,0,-150], STEM=por(DIR,225), BAR=mas(STEM,por(POT,150));

export const PIEZAS={
cuadro:['Cuadro de carbono',[0,0,0]], pernos_bidon:['Pernos del portabidón',[45,0,38],4],
horquilla:['Horquilla y tubo de dirección',por(DIR,-190)],
// rueda delantera: de afuera hacia el disco
cubierta_del:['Cubierta',[0,-430,0]], camara_del:['Cámara con válvula',[0,-345,0]], fondo_del:['Cinta de fondo',[0,-265,0]], llanta_del:['Llanta',[0,-190,0]], rayos_del:['Rayos',[0,-85,0],24], maza_del:['Maza',[0,0,0]], rod_maza_del:['Rodamientos de la maza',[0,58,0],2], eje_maza_del:['Eje de la maza',[0,150,0]], disco_del:['Disco de freno 160 mm',[0,235,0]], anillo_del:['Anillo del disco',[0,280,0]], eje_del:['Eje pasante 12 × 100',[430,430,0]],
cubierta_tras:['Cubierta',[0,560,0]], camara_tras:['Cámara con válvula',[0,480,0]], fondo_tras:['Cinta de fondo',[0,405,0]], llanta_tras:['Llanta',[0,335,0]], rayos_tras:['Rayos',[0,215,0],24], maza_tras:['Maza',[0,100,0]], rod_maza_tras:['Rodamientos de la maza',[0,165,0],2], eje_maza_tras:['Eje de la maza',[0,265,0]], disco_tras:['Disco de freno 160 mm',[0,370,0]], anillo_tras:['Anillo del disco',[0,415,0]], eje_tras:['Eje pasante 12 × 142',[-470,640,0]],
nucleo:['Núcleo',[0,20,0]], rod_nucleo:['Rodamientos del núcleo',[0,60,0],2], tapa_cassette:['Anillo de cierre',[0,-395,0]],
biela_der:['Biela derecha y eje',[0,-420,0]], plato50:['Plato de 50',[0,-300,0]], plato34:['Plato de 34',[0,-235,0]], pernos_plato:['Pernos de los platos',[0,-185,0],4], pedalier_der:['Cazoleta derecha',[0,-110,0]], rod_ped_der:['Rodamiento derecho',[0,-65,0]], rod_ped_izq:['Rodamiento izquierdo',[0,65,0]], pedalier_izq:['Cazoleta izquierda',[0,110,0]], biela_izq:['Biela izquierda',[0,190,0]], tapa_eje:['Tapa del eje',[0,260,0]],
udh:['Fusible (UDH)',[-215,-205,-95]], udh_perno:['Perno del fusible',[-215,-262,-95]],
cuna:['Bloque de la cuña',[42,0,132]], cuna_tuerca:['Cilindro de la cuña',[42,0,104]], cuna_perno:['Perno de la cuña',[42,0,80]],
rd_pernos:['Pernos de montaje',mas(RD,[-34,-110,112]),2], rd_soporte:['Pieza de anclaje al cuadro',mas(RD,[0,-45,60])], rd_cuerpo:['Cuerpo de aluminio',mas(RD,[-30,-70,14])], rd_motor:['Motor',mas(RD,[-128,20,-14])], rd_bieleta:['Bieletas del paralelogramo',mas(RD,[12,-100,38])], rd_nudo:['Nudillo de la jaula',mas(RD,[62,-60,22])], rd_jaula_ext:['Jaula exterior',mas(RD,[34,-60,-62])], rd_polea_g:['Roldana guía',[0,0,0]], rd_polea_t:['Roldana tensora',[0,0,0]], rd_jaula_int:['Jaula interior',mas(RD,[-46,45,-58])], rd_pernos_polea:['Pernos de las roldanas',mas(RD,[84,-85,-56]),2],
fd_cuerpo:['Cuerpo del desviador',FD], fd_abrazadera:['Abrazadera al cuadro',[-52,-95,38]], fd_pernos:['Pernos de la abrazadera',[-40,-150,38],2], fd_bieletas:['Bieletas y resortes',mas(FD,[0,-20,-26])], fd_jaula:['Jaula del desviador',mas(FD,[0,-70,-52])],
cable_rd:['Cable Di2 al cambio',[0,300,0]], cable_fd:['Cable Di2 al desviador',[0,240,0]],
mitad_ext_tras:['Mitad exterior',mas(CT,[0,75,0])], mitad_int_tras:['Mitad interior',mas(CT,[0,-75,0])], pistones_tras:['Pistones',CT,2], pastillas_tras:['Pastillas',mas(CT,[0,0,55]),2], pernos_pinza_tras:['Pernos de la pinza',mas(CT,[10,20,-60]),2], conexion_tras:['Conexión y purga',mas(CT,[40,60,40])],
mitad_ext_del:['Mitad exterior',mas(CD,[0,75,0])], mitad_int_del:['Mitad interior',mas(CD,[0,-75,0])], pistones_del:['Pistones',CD,2], pastillas_del:['Pastillas',mas(CD,[-55,0,0]),2], pernos_pinza_del:['Pernos de la pinza',mas(CD,[65,20,0]),2], conexion_del:['Conexión y purga',mas(CD,[0,60,60])],
mang_tras:['Manguera trasera',[0,360,0]], mang_del:['Manguera delantera',[60,330,20]],
rod_inf:['Rodamiento inferior',por(DIR,-75)], rod_sup:['Rodamiento superior',por(DIR,45)], cono:['Anillo de compresión',por(DIR,70)], tapa_rod:['Tapa del rodamiento',por(DIR,92)], espaciador1:['Espaciador',por(DIR,115)], espaciador2:['Espaciador',por(DIR,138)], potencia:['Potencia de 100 mm',STEM], pernos_potencia:['Pernos de la potencia',mas(STEM,[-10,-70,0]),2], expansor:['Expansor',por(DIR,285)], tapa_dir:['Tapa superior',por(DIR,325)], perno_dir:['Perno de la tapa',por(DIR,365)],
manubrio:['Manubrio de 380 mm',BAR], tapa_potencia:['Tapa de la potencia',mas(STEM,por(POT,235))], pernos_tapa:['Pernos de la tapa',mas(STEM,por(POT,285)),4],
cinta_izq:['Cinta',mas(BAR,[-20,150,0])], cinta_der:['Cinta',mas(BAR,[-20,-150,0])], tope_izq:['Tope',mas(BAR,[-110,150,-10])], tope_der:['Tope',mas(BAR,[-110,-150,-10])],
manilla_izq:['Manilla izquierda',mas(BAR,[120,70,40])], manilla_der:['Manilla derecha',mas(BAR,[120,-70,40])], palanca_izq:['Palanca de freno',mas(BAR,[230,70,-10])], palanca_der:['Palanca de freno',mas(BAR,[230,-70,-10])], botones_izq:['Botones Di2',mas(BAR,[170,130,-60])], botones_der:['Botones Di2',mas(BAR,[170,-130,-60])],
bateria:['Batería Di2',por(TIJA,88)], tija_baja:['Tija, tramo inferior',por(TIJA,225)], tija:['Tija 27,2 mm',por(TIJA,300)], perno_tija:['Pernos de la abrazadera',mas(por(TIJA,335),[0,-75,0]),2], mordaza:['Abrazadera de los rieles',por(TIJA,385)], rieles:['Rieles',por(TIJA,435)], sillin:['Sillín',por(TIJA,505)]};
[34,30,27,24,21,19,17,15,14,13,12,11].forEach((n,i)=>PIEZAS['pinon'+n]=[n+' dientes',[0,-55-27*i,0]]);
PIEZAS.cadena=['Cadena',[0,0,0],112];

const de=s=>Object.keys(PIEZAS).filter(k=>s.test(k));
// Capítulos: desde dónde se mira y qué piezas quedan a la vista. `rot` = solo esos rótulos (en la vista completa, con el nombre del conjunto)
export const CAPITULOS=[
{t:'Desármala',x:'Desliza hacia abajo, usa la rueda del mouse o mueve la barra.',d:[.42,.12,1]},
{t:'Pieza por pieza',x:'Todo lo que lleva tu Strattos, separado en el orden en que se arma.',d:[.62,.26,1],
 rot:{cubierta_del:'Rueda delantera',horquilla:'Horquilla',potencia:'Potencia',manubrio:'Manubrio',manilla_der:'Manillas Di2',cuadro:'Cuadro',sillin:'Sillín',bateria:'Batería',tija:'Tija',mitad_int_tras:'Freno trasero',cubierta_tras:'Rueda trasera',pinon17:'Cassette',rd_cuerpo:'Cambio trasero',fd_cuerpo:'Desviador',cadena:'Cadena',biela_der:'Bielas',plato50:'Platos',mitad_int_del:'Freno delantero'}},
{t:'Rueda delantera',x:'La maza gira sobre dos rodamientos. El disco va fijo a la maza, por eso frena toda la rueda.',d:[.75,.28,-.85],p:de(/_del$/).filter(k=>!/mitad|piston|pastilla|pinza|conex|mang/.test(k))},
{t:'Rueda trasera',x:'Igual que la delantera, más un núcleo: engancha cuando pedaleas y gira libre cuando dejas de hacerlo.',d:[-.8,.28,-.8],p:[...de(/_tras$/).filter(k=>!/mitad|piston|pastilla|pinza|conex|mang/.test(k)),'nucleo','rod_nucleo']},
{t:'Cassette',x:'Doce piñones, de 34 a 11 dientes. El grande es para subir y el chico para ir rápido.',d:[-.95,.3,.62],p:[...de(/^pinon/),'nucleo','rod_nucleo','tapa_cassette']},
{t:'Bielas, platos y pedalier',x:'El eje va pegado a la biela derecha y cruza el cuadro. Los rodamientos entran a presión.',d:[.8,.3,.75],p:de(/^(biela|plato|pernos_plato|pedalier|rod_ped|tapa_eje)/)},
{t:'Cambio trasero Di2',x:'Un motor dentro del cuerpo mueve la jaula de un piñón a otro. La cadena pasa en S por las dos roldanas.',d:[.2,.16,1],p:de(/^(rd_|udh)/)},
{t:'Desviador y cadena',x:'El desviador tiene su propio motor y pasa la cadena de un plato al otro.',d:[.45,.2,1],p:[...de(/^fd_/),'cadena']},
{t:'Frenos hidráulicos',x:'Al apretar la palanca, el aceite empuja los pistones y estos aprietan las pastillas contra el disco.',d:[.75,.4,.9],p:de(/^(mitad|pistones|pastillas|pernos_pinza|conexion).*_del$/)},
{t:'Dirección y potencia',x:'Dos rodamientos dentro del cuadro. La tapa de arriba ajusta el juego antes de apretar la potencia.',d:[.55,.2,1],p:[...de(/^(rod_inf|rod_sup|cono|tapa_rod|espaciador|expansor|tapa_dir|perno_dir)/),'potencia','pernos_potencia','horquilla'],f:/^(?!horquilla)/},
{t:'Manubrio y manillas',x:'Cada manilla tiene una palanca para frenar y dos botones para cambiar.',d:[1,.42,.55],p:de(/^(manubrio|tapa_potencia|pernos_tapa|cinta|tope|manilla|palanca|botones)/)},
{t:'Sillín, tija y batería',x:'La batería del Di2 va escondida dentro de la tija.',d:[.75,.22,1],p:de(/^(sillin|rieles|mordaza|perno_tija|tija|bateria|cuna)/)},
{t:'Cuadro y cableado',x:'Las mangueras de freno y los cables del Di2 corren por dentro del carbono.',d:[.3,.2,1],p:['cuadro','pernos_bidon','mang_tras','mang_del','cable_rd','cable_fd','horquilla']},
{t:'Y vuelve a armarse',x:'Las mismas piezas, otra vez en su lugar.',d:[.42,.12,1]}];
