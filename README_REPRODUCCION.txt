PAQUETE TEST 8 - PLANTILLA UNIDAD 1

Archivos:
- borrador_informe.tex: plantilla original adaptada en título y autor.
- main_sections.tex: contenido del informe.
- bibfile.bib: referencias bibliográficas.
- pipeline_corregido.py: procedimiento corregido y reproducible.
- datos_vigas_test08.csv: datos de entrada.
- salidas/: partición, parámetros del escalador, matrices transformadas,
  baseline Euler-Bernoulli y resumen de resultados.

Compilación (con pdflatex y biber instalados):
  pdflatex borrador_informe.tex
  biber borrador_informe
  pdflatex borrador_informe.tex
  pdflatex borrador_informe.tex

Ejecución del análisis:
  pip install pandas numpy scikit-learn
  python pipeline_corregido.py

Antes de entregar:
1. Verificar que el nombre consignado sea Florencia Vargas Garrido.
2. Verificar el PDF compilado y que ocupe 1-2 páginas.
3. Revisar personalmente el código y los resultados.
4. Renombrar PDF y ZIP según el formato T08_ApellidoNombre.
5. El cuestionario de Moodle se responde aparte.
