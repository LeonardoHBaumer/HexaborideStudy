# Scripts de desarrollo y barrido (copiados de ~/.claude-science-scratch el 2026-12-08)

Respaldo de los scripts usados entre 2026-12-01 y 2026-12-08 para parchear el codigo, lanzar los barridos, verificarlos, fusionarlos y analizarlos. Muchos son parches de un solo uso (patch_*.py). Los CSV de resultados NO estan aqui (ver los archivos del proyecto de Claude Science y el README de NeutronCapture).

Claves para reproducir el barrido vigente (v4 de los 6 materiales sin dopar + v5 de los 12 con Li):
- Macros y semillas: NeutronCapture/macros/generate_macros.sh (offset de semillas K = 5000).
- Lanzar: run_sweep_v4.sh (18 materiales, 1368 puntos), run_sweep_v5li.sh (12 materiales con Li, regla de densidad B).
- Verificar: verify_v4.py, verify_v5li.py (912 o 1368 puntos, 4 hilos por punto, 19 columnas).
- Fusionar con respaldo: apply_v4_data.sh, apply_v5li_data.sh.
- Analisis crudo y umbral del PIN: chain_v5.sh, raw_stats_v5.py, pin_threshold_sweep_v5.py (y sus versiones v4).
- Resumen: analysis/make_summary.py. Modelo y analisis en analysis/paper_v5/.
- Entornos: environments/geant4_environment.txt (Geant4 11.4.3), environments/hexanalysis_environment.txt, y los datos de Geant4 en environments/geant4_datasets.txt.
Los scripts de scratch esperan rutas de WSL (~/HexaborideStudy, ~/miniforge3).
