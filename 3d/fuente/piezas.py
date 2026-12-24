"""Qué objeto del modelo pertenece a qué pieza del despiece: (id, ficha, patrón del nombre). Gana la primera que calce.
En las ruedas se agrega _del o _tras al id. Los textos y el movimiento de cada pieza están en ../despiece.js"""
import re
W=r'Wheel_'
T=[('cuadro','cuadro',r'^(Frame|deco_fr)'),('pernos_bidon','cuadro',r'^bb2?(_h)?$'),('horquilla','horquilla',r'^(Fork|deco_fk|steerer)'),
('eje','ejes',W+'ax'),('cubierta','cubierta',W+'(tyre|tyrein|label.*)$'),('camara','camara',W+'(tube|v1|v3|v4)$'),('fondo','llanta',W+'tape'),('llanta','llanta',W+'(rim|v2)'),('rayos','llanta',W+'(spoke|nip|head)'),
('maza','buje',W+'hub'),('rod_maza','buje',W+'bear'),('eje_maza','buje',W+'tubo'),('disco','rotor',W+'(rotor|rarm|rc)'),('anillo','rotor',W+'lock')]
T+=[('pinon%d'%n,'cassette',r'^cog(sp)?%d$'%n) for n in(11,12,13,14,15,17,19,21,24,27,30,34)]
T+=[('rod_nucleo','cassette','^freehubbear'),('nucleo','cassette','^freehub'),('tapa_cassette','cassette','^cass_lock'),
('biela_der','bielas','^(ArmR|spindle|deco_crankR)'),('biela_izq','bielas','^(ArmL|pinch|deco_crankL)'),('tapa_eje','bielas','^crcapL'),('biela_der','bielas','^crcap'),
('plato50','platos','^ring50'),('plato34','platos','^ring34'),('pernos_plato','platos','^rb2?$'),
('pedalier_izq','pedalier','^bbcup1'),('pedalier_der','pedalier','^bbcup-1'),('rod_ped_izq','pedalier','^bbbear1'),('rod_ped_der','pedalier','^bbbear-1'),
('udh_perno','fusible','^kit_udhp'),('udh','fusible','^kit_udh'),('fd_abrazadera','desviador','^kit_fdcl'),('fd_pernos','desviador','^kit_fdb'),('cuna','cuna','^kit_c7'),('cuna_tuerca','cuna','^kit_c6'),('cuna_perno','cuna','^kit_c5'),
('rd_pernos','cambio','^rdb(2|_c|2_c)?$'),('rd_jaula_int','cambio','^cageI'),('rd_jaula_ext','cambio','^cageO'),('rd_polea_g','cambio','^pulb?G'),('rd_polea_t','cambio','^pulb?T'),('rd_pernos_polea','cambio','^pulx'),('cable_rd','cables','^(rdwire|cable_rd)'),('cable_fd','cables','^cable_fd'),('rd_soporte','cambio','^rdbracket'),('rd_motor','cambio','^(RDmotor|rdmt)'),('rd_bieleta','cambio','^(RDlink|rdpin|rdresorte|deco_rd)'),('rd_nudo','cambio','^(RDnudo|rdnudo|rdtope)'),('rd_cuerpo','cambio','^(RD|rdlim)'),
('fd_jaula','desviador','^(fdcage|fdbr|deco_fd)'),('fd_bieletas','desviador','^(fdlk|fdeje|fdres)'),('fd_cuerpo','desviador','^(FD|fd|deco_fd)')]
for k,s in(('R','_tras'),('F','_del')): T+=[(i+s,'freno','^Cal'+k+p) for i,p in(('mitad_ext','e$'),('mitad_int','i$'),('pistones','_pist'),('pastillas','_(past|fin|f\\d)'),('pernos_pinza','_b-?1'),('conexion','_(banjo|bleed)'))]
T+=[('mang_tras','manguera','^(hose-1|hoseint_tras|hoseR)'),('mang_del','manguera','^(hose1|hoseint_del|hoseF)'),
('tapa_potencia','potencia','^Tapa'),('pernos_tapa','potencia','^stb'),('pernos_potencia','potencia','^stp'),('potencia','potencia','^(Stem|deco_stem)'),('tapa_dir','direccion','^topcap'),('perno_dir','direccion','^tcb'),('expansor','direccion','^expansor'),
('espaciador1','direccion','^spacer0'),('espaciador2','direccion','^spacer1'),('tapa_rod','direccion','^hs_top'),('cono','direccion','^hs_cono'),('rod_sup','direccion','^hsb_sup'),('rod_inf','direccion','^hsb_inf'),
('manubrio','manubrio','^bar')]
for k,s in(('1','_izq'),('-1','_der')): T+=[('cinta'+s,'cinta','^tapef?'+k+'$'),('tope'+s,'cinta','^plug'+k+'$'),('manilla'+s,'manillas','^(Hood|deco_hood)'+k+'$'),('palanca'+s,'manillas','^Lever'+k+'$'),('botones'+s,'manillas','^Btn'+k+'$')]
T+=[('tija_baja','tija','^postbajo'),('bateria','bateria','^bateria'),('mordaza','tija','^PostClamp'),('perno_tija','tija','^clb'),('tija','tija','^(post|PostHead)$'),('rieles','sillin','^rail'),('sillin','sillin','^(Saddle|deco_sad)')]
T=[(a,b,re.compile(c)) for a,b,c in T]
def pieza(n,g):
    n=re.sub(r'\.\d+$','',n); n=re.sub(r'_h$','',n) if not n.startswith('hoseint') else n
    for i,c,r in T:
        if r.search(n): return c,(i+('_del' if n.startswith('Front') else '_tras') if 'Wheel_' in r.pattern else i)
    raise SystemExit('pieza sin asignar: %s (%s)'%(n,g))
