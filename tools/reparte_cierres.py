"""Reparte los cierres con personalidad: cada video termina con sus propios personajes.
Uso: python3 tools/reparte_cierres.py arma SCRATCH     arma una carpeta por cierre (SCRATCH/rep/c/ESTILO_SET_PERSONAJES) y plan.json
SCRATCH/rep/s/SET trae arte, k_* y giro/; SCRATCH/rep/pj trae los personajes de tools/personajes_cierre.py."""
import json, os, shutil, sys
from pathlib import Path
E = '2027-01-enero/'
V = [      # video, cierre, cuadro, personajes
 ('2027-01-01_historia_feliz-ano-una-marca-con-cero-ventas', 'cigato', 'fam', 'gato'), ('2027-01-01_rapido_propositos-de-mi-perro', 'cisueno', 'perro', 'salchicha'),
 ('2027-01-02_historia_el-acusado-comienzo-b', 'cicine', 'perro', 'salchicha'), ('2027-01-02_rapido_mis-propositos-2027', 'cicaja', 'cumple', 'el'),
 ('2027-01-03_historia_mi-esposo-duerme-con-otra', 'cisueno', 'luna', 'luna el'), ('2027-01-03_rapido_propositos-de-mama', 'cicine', 'fam', 'mama'),
 ('2027-01-04_historia_mama-no-sale-en-ninguna-comienzo-a', 'cicaja', 'fam', 'mama'), ('2027-01-04_rapido_propositos-de-mi-gato', 'cigato', 'gatorey', 'gatorey'),
 ('2027-01-05_historia_colgue-a-mi-suegra', 'cicine', 'suegra', 'suegra el'), ('2027-01-05_rapido_tres-fotos-sueltas-un-solo-cuadro', 'cicaja', 'fam', 'el mama'),
 ('2027-01-06_historia_en-esta-casa-no-entra-un-perro-comienzo-b', 'cisueno', 'pp', 'cachorro papa'), ('2027-01-06_rapido_lo-que-dice-tu-pared-vacia', 'cicine', 'pared', 'pared'),
 ('2027-01-07_historia_se-me-olvido-el-aniversario', 'cicaja', 'picnic', 'el mama'), ('2027-01-07_rapido_daselo-a-tu-perro-que-si-te-escucha', 'cisueno', 'amigo', 'cachorro'),
 ('2027-01-08_historia_tu-gato-es-el-jefe-comienzo-b', 'cigato', 'gatorey', 'gato'), ('2027-01-08_rapido_regalos-que-nadie-recuerda', 'cicaja', 'tarta', 'mama'),
 ('2027-01-09_historia_los-abuelitos-del-cafe-comienzo-c', 'cicine', 'picnic', 'abuelo abuela'), ('2027-01-09_rapido_escoge-tu-escena', 'cisueno', 'globo', ''),
 ('2027-01-10_rapido_que-trae-la-caja', 'cicaja', 'picnic', ''), ('2027-01-12_historia_encontre-a-otra-en-su-celular', 'cicine', 'sombrilla', 'mama el'),
 ('2027-01-13_rapido_este-2027-daselo-a', 'cicaja', 'tarta', ''), ('2027-01-14_rapido_quincena-tu-plata-tiene-planes', 'cisueno', 'tarta', 'el'),
 ('2027-01-15_historia_vemos-peliculas-juntos-a-460-kilometros', 'cicine', 'sofa', 'lejos novia'), ('2027-01-16_historia_el-acusado-comienzo-c', 'cicaja', 'perro', 'salchicha'),
 ('2027-01-18_historia_mama-no-sale-en-ninguna-comienzo-b', 'cisueno', 'fam', 'mama'), ('2027-01-19_historia_me-case-con-el-enemigo', 'cigol', 'clasico', 'azul verde'),
 ('2027-01-20_historia_en-esta-casa-no-entra-un-perro-comienzo-a', 'cigato', 'pp', 'gatorey'), ('2027-01-21_rapido_propositos-de-un-hincha', 'cicaja', 'nacional', 'hincha'),
 ('2027-01-22_historia_el-es-juan', 'cigol', 'millos', 'juan'), ('2027-01-23_historia_los-abuelitos-del-cafe', 'cisueno', 'picnic', 'abuelo abuela'),
 ('2027-01-23_historia_mi-esposo-no-sabe-que-dia-nos-casamos', 'cicine', 'cafe', 'senora marido'), ('2027-01-24_historia_tu-gato-es-el-jefe-comienzo-a', 'cigato', 'gatorey', 'gato'),
 ('2027-01-30_historia_el-acusado-comienzo-d', 'cigato', 'perro', 'gatorey'), ('reserva_historia_el-acusado-comienzo-a', 'cisueno', 'perro', 'salchicha'),
 ('reserva_historia_mama-no-sale-en-ninguna-comienzo-c', 'cicine', 'fam', 'mama'), ('reserva_historia_los-abuelitos-del-cafe-comienzo-b', 'cicaja', 'picnic', 'abuelo abuela'),
 ('reserva_rapido_mis-propositos-ahora-si-en-serio', 'cicaja', 'abuela', 'lectora abuela'), ('reserva_rapido_foto-borrosa-contra-cuadro-terminado', 'cicine', 'perro', 'salchicha'),
 ('reserva_motion_la-pelicula-que-tiene-en-la-cabeza', 'cicine', 'salchi', 'beagle'), ('reserva_clip_la-rueda-de-prensa', 'cigol', 'beagle', 'beagle'),
 ('reserva_clip_reunion-con-el-jefe', 'cigato', 'jefe', 'FOTO'), ('reserva_clip_terapia-para-medias-perdidas', 'cicaja', 'salchi', 'media'),
 ('reserva_motion_en-este-pueblo', 'cisueno', 'corgi', 'corgi'), ('reserva_motion_cuantas-fotos-tienes-en-el-celular', 'cicaja', 'leyendo', 'salchi')]
def arma(S):
    S = Path(S); plan = []
    for v, es, st, pj in V:
        n = '_'.join([es, st] + pj.split()); d = S / 'rep/c' / n; plan.append([E + v + '.mp4', n, es])
        if d.exists(): continue
        d.mkdir(parents=True); s = S / 'rep/s' / st
        for f in s.iterdir(): os.symlink(f.resolve(), d / f.name)
        if not (d / 'giro').is_symlink(): os.symlink(s / 'giro', d / 'giro')
        for f in ('voz.json', 't.json'): shutil.copy(S / 'ce' / es / f, d / f)
        if pj == 'FOTO': shutil.copy(S / 'ce/cigato/gatox.webp', d)
        elif pj:
            for i, p in enumerate(pj.split()):
                for k in 'abc': q = S / f'rep/pj/p_{p}_{k}.webp'; q = q if q.exists() else S / f'rep/pj/p_{p}_a.webp'; os.symlink(q if q.exists() else S / f'rep/pj/p_{p}.webp', d / f'h{i}_{k}.webp')
            json.dump(dict(n=len(pj.split()), esc=.42 if p == 'pared' else 1, sube=95 if p == 'pared' else 0), open(d / 'host.json', 'w'))
    json.dump(plan, open(S / 'rep/plan.json', 'w'), ensure_ascii=False, indent=0); print(len(plan), 'videos,', len({p[1] for p in plan}), 'cierres')
if __name__ == '__main__': arma(sys.argv[2])
