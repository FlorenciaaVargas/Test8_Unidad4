# Test8_Unidad4
# PAQUETE TEST 8 - PLANTILLA UNIDAD 1

## Archivos incluidos

- `borrador_informe.tex`: plantilla original adaptada en título y autor.
- `main_sections.tex`: contenido del informe.
- `bibfile.bib`: referencias bibliográficas.
- `pipeline_corregido.py`: procedimiento corregido y reproducible.
- `datos_vigas_test08.csv`: datos de entrada.
- `salidas/`: carpeta que contiene:
  - Partición de los datos.
  - Parámetros del escalador.
  - Matrices transformadas.
  - Baseline Euler-Bernoulli.
  - Resumen de resultados.

## Compilación del informe LaTeX

Se requiere tener instalados `pdflatex` y `biber`.

Ejecutar los siguientes comandos en la terminal:

```bash
pdflatex borrador_informe.tex
biber borrador_informe
pdflatex borrador_informe.tex
pdflatex borrador_informe.tex
```

## Ejecución del análisis

Instalar las dependencias necesarias:

```bash
pip install pandas numpy scikit-learn
```

Ejecutar el código corregido:

```bash
python pipeline_corregido.py
```

## Antes de entregar

1. Verificar que el nombre consignado sea **Florencia Vargas Garrido**.
2. Verificar que el PDF compilado tenga una extensión de 1 a 2 páginas.
3. Revisar personalmente el código y los resultados.
4. Renombrar el PDF y el ZIP según el formato solicitado: `T08_ApellidoNombre`.
5. Recordar que el cuestionario de Moodle se responde por separado.

---

**Fin del documento.**
